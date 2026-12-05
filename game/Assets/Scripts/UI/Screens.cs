using UnityEngine;
using UnityEngine.UIElements;

namespace Highlands
{
    /// <summary>
    /// Fits the interface to the screen it's on. A phone held sideways is only a couple of inches tall, so everything is
    /// drawn bigger there and the HUD switches to a compact layout ("phone"); the notch, the rounded corners and the home bar
    /// are kept clear; and a menu too tall for the screen is shrunk to fit. Runs again whenever the screen changes, as it
    /// does when a foldable phone is opened or closed, or an iPad app is resized.
    /// </summary>
    public class Screens : MonoBehaviour
    {
        /// <summary>How much bigger than on a monitor the interface is drawn here.</summary>
        public static float Boost { get; private set; } = 1;
        /// <summary>The panel is short enough that the HUD uses its compact layout.</summary>
        public static bool Phone { get; private set; }
        static Vector2Int size;
        /// <summary>How far in from each edge the safe area starts, in panel units: left, top, right, bottom.</summary>
        public static Vector4 Inset { get; private set; }
        /// <summary>A screen that fits in a pocket: a phone, not a tablet. Known before anything is laid out.</summary>
        public static bool Pocket => Small && Mathf.Min(Screen.width, Screen.height) / (Screen.dpi > 0 ? Screen.dpi : 326) < 4.2f;
        static Rect safe;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Boot()
        {
            var go = new GameObject("Screens");
            DontDestroyOnLoad(go);
            go.AddComponent<Screens>();
        }

        static bool Small => Application.isMobilePlatform || System.Array.IndexOf(System.Environment.GetCommandLineArgs(), "-phone") >= 0;

        /// <summary>
        /// The panel is laid out for 1920x1080. On a touch screen, scale it so the short side comes out at roughly 5.2 inches
        /// of layout: about 560 units tall on a phone held sideways (text the size of an app's), a touch over the monitor size on an iPad.
        /// </summary>
        static float Measure()
        {
            if (!Small) return 1;
            float dpi = Screen.dpi > 0 ? Screen.dpi : 326;
            float shortIn = Mathf.Min(Screen.width, Screen.height) / dpi;
            return Mathf.Clamp(5.2f / Mathf.Max(shortIn, .5f), 1.05f, 1.85f);
        }

        void Update()
        {
            var now = new Vector2Int(Screen.width, Screen.height);
            if (now != size || Screen.safeArea != safe)
            {
                size = now;
                safe = Screen.safeArea;
                Boost = Measure();
                foreach (var doc in FindObjectsByType<UIDocument>(FindObjectsSortMode.None))
                    if (doc.panelSettings) doc.panelSettings.scale = Settings.UiScale;
                laid = false;
            }
            if (!laid) Lay();
        }
        bool laid;

        /// <summary>Once the panel has its new size: the compact class, and the safe area as padding around the HUD and menus.</summary>
        void Lay()
        {
            var hud = Hud.I;
            if (!hud || hud.Root == null || hud.Root.panel == null) return;
            var root = hud.Root;
            float w = root.layout.width, h = root.layout.height;
            if (float.IsNaN(w) || w <= 0 || h <= 0) return;
            laid = true;
            Phone = h < 760;
            root.EnableInClassList("phone", Phone);
            root.EnableInClassList("touchscreen", Small);
            // screen pixels to panel units
            float k = w / Mathf.Max(1, Screen.width);
            var s = Screen.safeArea;
            float l = s.xMin * k, r = (Screen.width - s.xMax) * k, t = (Screen.height - s.yMax) * k, b = s.yMin * k;
            // rounded corners want a little room even where the system asks for none
            if (Small)
            {
                l = Mathf.Max(l, 8);
                r = Mathf.Max(r, 8);
                b = Mathf.Max(b * .6f, 6);   // the home bar's area may be drawn over, just not touched hard
                t = Mathf.Max(t, 6);
            }
            // an iPhone Duo's camera takes a corner of the screen that the safe area doesn't mention: keep that side clear
            if (HighlandsRegion(0, part))
            {
                if (part[0] < .5f) l = Mathf.Max(l, (part[0] + part[2]) * w + 6);
                else r = Mathf.Max(r, (1 - part[0]) * w + 6);
            }
            Inset = new Vector4(l, t, r, b);
            // the HUD moves in; the menus' backdrop still covers the whole screen, with the panels kept inside
            var layer = hud.Layer;
            layer.style.left = l;
            layer.style.right = r;
            layer.style.top = t;
            layer.style.bottom = b;
            if (root.Q("menu") is VisualElement menu)
            {
                menu.style.paddingLeft = l;
                menu.style.paddingRight = r;
                menu.style.paddingTop = t;
                menu.style.paddingBottom = b;
            }
        }

#if UNITY_IOS && !UNITY_EDITOR
        [System.Runtime.InteropServices.DllImport("__Internal")]
        static extern bool HighlandsRegion(int kind, float[] share);
#else
        static bool HighlandsRegion(int kind, float[] share) => false;
#endif
        readonly float[] part = new float[4];
        float lookT;
        void LateUpdate()
        {
            // the Duo's regions can change as it folds without the screen size changing
            if ((lookT -= Time.unscaledDeltaTime) < 0)
            {
                lookT = 1;
                if (Application.platform == RuntimePlatform.IPhonePlayer) laid = false;
            }
        }

        /// <summary>Shrinks a menu panel that would run off the screen, keeping its middle (or for the title, its corner) in place.</summary>
        public static void Fit(VisualElement panel, bool corner = false)
        {
            panel.style.flexShrink = 0;   // keep its own size, so we can see how much too big it is
            void Again(GeometryChangedEvent _)
            {
                var box = panel.parent;
                if (box == null) return;
                float pw = panel.layout.width, ph = panel.layout.height;
                // the ribbon pokes out of the top of a panel, so leave it room
                var ins = Inset;
                float aw = box.layout.width - ins.x - ins.z - 24, ah = box.layout.height - ins.y - ins.w - (corner ? 12 : 64);
                if (corner)
                {
                    pw += panel.layout.x;
                    ph += panel.layout.y;
                }
                if (float.IsNaN(pw + ph + aw + ah) || pw <= 0 || ph <= 0) return;
                float f = Mathf.Min(1, aw / pw, ah / ph);
                panel.style.transformOrigin = corner ? new TransformOrigin(0, 0) : new TransformOrigin(Length.Percent(50), Length.Percent(50));
                panel.style.scale = f < .999f ? new Scale(new Vector3(f, f, 1)) : new StyleScale(StyleKeyword.Null);
                // centred panels keep a little nudge down for the ribbon
                // centred panels keep a little nudge down for the ribbon; the title sits in from the notch
                panel.style.translate = corner ? new Translate(ins.x, ins.y) : f < .999f ? new Translate(0, 12) : new StyleTranslate(StyleKeyword.Null);
            }
            panel.RegisterCallback<GeometryChangedEvent>(Again);
            panel.parent?.RegisterCallback<GeometryChangedEvent>(Again);
        }
    }
}
