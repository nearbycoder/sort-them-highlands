using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem.EnhancedTouch;
using UnityEngine.UIElements;
using Finger = UnityEngine.InputSystem.EnhancedTouch.Touch;
using TouchPhase = UnityEngine.InputSystem.TouchPhase;

namespace Highlands
{
    /// <summary>
    /// On-screen controls for a phone or tablet. A stick appears under the left thumb to walk, dragging anywhere else
    /// looks around, and a quick tap on a coo, a shelf or anything in the shop uses it. The buttons sit under the
    /// right thumb: hold the hand to scoop up whatever is in the middle of the screen, throw, drop, jump and crouch.
    /// The coos in your arms and the abilities are tapped where the HUD draws them.
    /// </summary>
    [DefaultExecutionOrder(-60)]
    public class TouchPad : MonoBehaviour
    {
        public static Vector2 Move, Look;
        public static bool Run, Crouched;
        /// <summary>Where a quick tap landed on the shop this frame, in screen pixels.</summary>
        public static Vector2? TapAt;
        /// <summary>A finger is on one of the controls.</summary>
        public static bool Any => I != null && I.fingers.Count > 0;
        static readonly HashSet<string> held = new HashSet<string>(), down = new HashSet<string>();
        public static bool Held(string b) => held.Contains(b);
        public static bool Down(string b) => down.Contains(b);
        static TouchPad I;
        /// <summary>What the last finger down landed on, and where on the panel: for the touch test's reports.</summary>
        public static string LastBegin;

        /// <summary>A tap is a touch that lifts within this long and barely moves.</summary>
        const float TapTime = .3f, TapSlop = 16;

        class Touch
        {
            public string on;
            public Vector2 from, last;
            public float t;
            public bool moved;
        }
        readonly Dictionary<int, Touch> fingers = new Dictionary<int, Touch>();
        readonly Dictionary<string, VisualElement> buttons = new Dictionary<string, VisualElement>();
        VisualElement pad, stick, knob;
        bool shown;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Boot()
        {
            var go = new GameObject("TouchPad");
            DontDestroyOnLoad(go);
            go.AddComponent<TouchPad>();
        }
        void Awake()
        {
            I = this;
            EnhancedTouchSupport.Enable();
        }

        void Build()
        {
            pad = Hud.I.Layer.El("fill", "touch");
            stick = pad.El("stick");
            knob = stick.El("knob");
            void B(string id, string glyph)
            {
                var b = pad.El("tbtn", "t-" + id);
                b.style.backgroundImage = Ui.Key(glyph);
                buttons[id] = b;
            }
            B("grab", "t_grab");
            B("throw", "t_throw");
            B("drop", "t_drop");
            B("jump", "t_jump");
            B("crouch", "t_crouch");
            B("use", "t_tap");
            B("upgrades", "t_upgrade");
            B("pause", "t_pause");
            shown = true;
            Reset();
        }
        void Reset()
        {
            fingers.Clear();
            held.Clear();
            Move = Vector2.zero;
            Run = false;
            foreach (var b in buttons.Values) b.RemoveFromClassList("on");
            Rest();
        }
        /// <summary>With no thumb on it the stick waits, faintly, where a thumb would go.</summary>
        void Rest()
        {
            if (stick == null) return;
            stick.RemoveFromClassList("held");
            stick.style.left = stick.style.top = StyleKeyword.Null;
            knob.style.translate = new Translate(0, 0);
        }

        void Update()
        {
            In.Track();
            down.Clear();
            Look = Vector2.zero;
            TapAt = null;
            var hud = Hud.I;
            var h = Hands.I;
            bool on = In.Touch && hud && hud.Layer != null && Game.I && h && Flow.I && Flow.I.Playing && !Game.InMenu && !Game.Paused &&
                      !(Menus.I && Menus.I.Open) && !(Ending.Running && Player.I && Player.I.Frozen);
            if (on && (pad == null || pad.panel == null)) Build();
            if (pad != null && on != shown)
            {
                shown = on;
                pad.Show(on);
                if (!on) Reset();
            }
            if (!on)
            {
                Crouched &= Game.I && Game.I.Has(Upgrade.Crouch);
                return;
            }

            bool holding = h.Count > 0 || h.HeldPipes;
            buttons["throw"].Show(holding);
            buttons["drop"].Show(h.Count > 0);
            buttons["use"].Show(h.AimThing && !string.IsNullOrEmpty(h.AimThing.Prompt));
            bool canCrouch = Game.I.Has(Upgrade.Crouch);
            buttons["crouch"].Show(canCrouch);
            Crouched &= canCrouch;
            buttons["crouch"].EnableInClassList("on", Crouched);
            buttons["upgrades"].EnableInClassList("ready", Upgrade.Cheapest(Game.I) is int c && c > 0 && Game.I.S.money >= c);

            foreach (var t in Finger.activeTouches)
            {
                int id = t.touchId;
                var p = t.screenPosition;
                if (float.IsNaN(p.x) || float.IsNaN(p.y)) continue;
                switch (t.phase)
                {
                    case TouchPhase.Began:
                        Begin(id, p);
                        break;
                    case TouchPhase.Moved:
                    case TouchPhase.Stationary:
                        Drag(id, p);
                        break;
                    case TouchPhase.Ended:
                    case TouchPhase.Canceled:
                        Drag(id, p);
                        End(id, t.phase == TouchPhase.Canceled);
                        break;
                }
            }
        }

        Vector2 ToPanel(Vector2 p) => RuntimePanelUtils.ScreenToPanel(pad.panel, new Vector2(p.x, Screen.height - p.y));
        static Rect Grow(Rect r, float m) => new Rect(r.x - m, r.y - m, r.width + m * 2, r.height + m * 2);
        static bool Visible(VisualElement e)
        {
            for (var x = e; x != null; x = x.parent)
                if (x.resolvedStyle.display == DisplayStyle.None || x.resolvedStyle.opacity < .05f) return false;
            return true;
        }

        void Begin(int id, Vector2 p)
        {
            if (fingers.ContainsKey(id)) return;
            var f = fingers[id] = new Touch { from = p, last = p, t = Time.unscaledTime };
            var q = ToPanel(p);
            try { Pick(f, p, q); }
            finally { LastBegin = $"{f.on} at {q.x:0},{q.y:0}"; }
        }
        void Pick(Touch f, Vector2 p, Vector2 q)
        {
            foreach (var b in buttons)
                if (Visible(b.Value) && Grow(b.Value.worldBound, 10).Contains(q))
                {
                    f.on = b.Key;
                    held.Add(b.Key);
                    down.Add(b.Key);
                    b.Value.AddToClassList("on");
                    if (b.Key == "crouch") Crouched = !Crouched;
                    return;
                }
            var hud = Hud.I;
            var h = Hands.I;
            for (int i = 0; i < h.Groups.Count; i++)
                if (hud.Slot(i) is VisualElement s && Grow(s.worldBound, 4).Contains(q))
                {
                    f.on = "slot";
                    if (h.Selected != i)
                    {
                        h.Selected = i;
                        Sfx.Play("tick", .35f);
                        hud.Dirty();
                    }
                    return;
                }
            for (int i = 0; i < 3; i++)
                if (hud.Ability(i) is VisualElement a && Visible(a) && Grow(a.worldBound, 6).Contains(q))
                {
                    f.on = "ability";
                    down.Add("ab" + i);
                    return;
                }
            if (p.x < Screen.width * .4f)
            {
                f.on = "stick";
                stick.AddToClassList("held");
                var pb = pad.worldBound;
                float r = stick.resolvedStyle.width / 2;
                stick.style.left = q.x - pb.x - r;
                stick.style.top = q.y - pb.y - r;
                knob.style.translate = new Translate(0, 0);
            }
            else
                f.on = "look";
        }

        void Drag(int id, Vector2 p)
        {
            if (!fingers.TryGetValue(id, out var f)) return;
            if (!f.moved && (ToPanel(p) - ToPanel(f.from)).magnitude > TapSlop) f.moved = true;
            if (f.on == "stick")
            {
                float r = stick.resolvedStyle.width * .4f;
                var d = ToPanel(p) - ToPanel(f.from);
                var k = Vector2.ClampMagnitude(d, r);
                knob.style.translate = new Translate(k.x, k.y);
                // a small dead zone so a resting thumb doesn't creep
                var m = new Vector2(k.x, -k.y) / Mathf.Max(r, 1);
                Move = m.magnitude < .12f ? Vector2.zero : m;
                Run = d.magnitude > r * 1.3f;
            }
            else if (f.on == "look" || f.on == "grab")   // the thumb on the hand can keep aiming while it scoops
            {
                // a finger that hasn't left its spot yet may be a tap, so it doesn't turn the view
                if (f.moved || f.on == "grab")
                    Look += (p - f.last) * (150f / Mathf.Max(Mathf.Min(Screen.width, Screen.height), 1));
            }
            f.last = p;
        }

        void End(int id, bool cancelled)
        {
            if (!fingers.TryGetValue(id, out var f)) return;
            fingers.Remove(id);
            // a quick touch that stayed put is a tap on the shop, whichever side of the screen it landed
            if (!cancelled && !f.moved && (f.on == "look" || f.on == "stick") && Time.unscaledTime - f.t < TapTime)
                TapAt = f.from;
            if (f.on == "stick")
            {
                Move = Vector2.zero;
                Run = false;
                Rest();
            }
            else if (f.on != null && buttons.TryGetValue(f.on, out var b))
            {
                held.Remove(f.on);
                b.RemoveFromClassList("on");
            }
        }
    }
}
