using System.Collections;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.LowLevel;
using UnityEngine.UIElements;
using TouchPhase = UnityEngine.InputSystem.TouchPhase;

namespace Highlands
{
    /// <summary>
    /// "-touchbot SECONDS": plays the game with fingers only, through a pretend touch screen, so the on-screen controls are
    /// tested the way a phone uses them. One thumb walks on the stick, one drags to look, and coos and shelves are tapped
    /// where they appear. Along the way it taps the hotbar, throw, jump, pause, upgrades and the buttons in those menus.
    /// </summary>
    public class TouchTest : MonoBehaviour
    {
        Touchscreen ts;
        readonly Dictionary<int, Vector2> down = new Dictionary<int, Vector2>();
        const int LookId = 1, StickId = 2, TapId = 3;
        Vector2 stickAt, lookFrom;
        float px;   // screen pixels per panel unit
        public int taps, picks, shelved, buttons, menuTaps, failures;

        void Send(int id, TouchPhase ph, Vector2 p)
        {
            InputSystem.QueueStateEvent(ts, new TouchState { touchId = id, phase = ph, position = p, pressure = 1 });
            if (ph == TouchPhase.Ended || ph == TouchPhase.Canceled) down.Remove(id);
            else down[id] = p;
        }
        void Lift(int id)
        {
            if (down.TryGetValue(id, out var p)) Send(id, TouchPhase.Ended, p);
        }
        /// <summary>A quick tap: down, then up two frames later.</summary>
        IEnumerator Tap(Vector2 p, int id = TapId)
        {
            Send(id, TouchPhase.Began, p);
            yield return null;
            yield return null;
            Send(id, TouchPhase.Ended, p);
            yield return null;
        }
        /// <summary>The middle of an element on screen, in screen pixels (origin bottom left).</summary>
        Vector2 On(VisualElement e)
        {
            var c = e.worldBound.center;
            return new Vector2(c.x * px, Screen.height - c.y * px);
        }
        VisualElement Find(string text) =>
            Hud.I.Root.Query<Label>().Where(l => l.text == text && l.resolvedStyle.display != DisplayStyle.None).ToList().FirstOrDefault();
        void Fail(string what)
        {
            failures++;
            Debug.Log("HIGHLANDS touch FAIL " + what);
        }

        public IEnumerator Run(float seconds, AutoTest at)
        {
            In.Bot = null;
            ts = InputSystem.AddDevice<Touchscreen>("BotTouch");
            In.Touch = true;
            yield return null;
            px = Screen.width / Hud.I.Root.layout.width;
            Debug.Log($"HIGHLANDS touch screen {Screen.width}x{Screen.height} dpi {Screen.dpi} panel {Hud.I.Root.layout.width:0}x{Hud.I.Root.layout.height:0} " +
                      $"boost {Screens.Boost:0.00} phone {Screens.Phone} safe {Screen.safeArea}");
            stickAt = new Vector2(Screen.width * .16f, Screen.height * .26f);
            lookFrom = new Vector2(Screen.width * .62f, Screen.height * .55f);
            yield return new WaitForSeconds(1);
            at.Snap("touch_00_start");

            // the pause menu by touch, and back
            yield return Button("pause");
            yield return new WaitForSecondsRealtime(.6f);
            if (!Menus.I.Open) Fail("pause button didn't open the menu");
            at.Snap("touch_01_pause");
            yield return Press("Resume");
            if (Menus.I.Open) Fail("Resume didn't close the pause menu");

            // a jump
            float y0 = Player.I.transform.position.y;
            yield return Button("jump", 6);
            float top = y0;
            for (int i = 0; i < 20; i++)
            {
                top = Mathf.Max(top, Player.I.transform.position.y);
                yield return null;
            }
            if (top < y0 + .2f) Fail("jump didn't jump");

            // a controller takes over: the touch controls get out of the way, and come back at the next touch
            yield return PadTurn();
            yield return TestOatcake(at);

            // enough money for the first upgrade, so the shop's buttons get tapped too
            Game.I.S.money += Upgrade.Arms.cost[0] + 6;
            Hud.I.Dirty();

            var pl = Player.I;
            var h = Hands.I;
            float end = Time.time + seconds, lastLog = 0, sameT = 0, tapT = 0, snapT = Time.time + 20;
            bool delivering = false, triedSlots = false, triedUpgrades = false, triedThrow = false;
            Coo target = null;
            Object lastGoal = null;
            var skip = new HashSet<Object>();
            int shots = 2;
            while (Time.time < end)
            {
                if (Menus.I.Open)
                {
                    // something opened a menu (an achievement, the tutorial): close it with a finger
                    yield return Press("Resume", "Back to sorting", "Keep sorting", "Done");
                    continue;
                }
                if (h.Count >= Game.I.Carry) delivering = true;
                if (h.Count == 0) delivering = false;
                Vector3 aim, goal;
                Slot slot = null;
                if (delivering)
                {
                    var g = h.Groups.FirstOrDefault(x => x.Type != null && Slot.ByType.TryGetValue(x.Type, out var s) && !s.Full && !skip.Contains(s));
                    if (g == null)
                    {
                        yield return Button("drop");
                        continue;
                    }
                    if (!triedSlots && h.Groups.Count > 1)
                    {
                        // tap a different coo in the hotbar
                        triedSlots = true;
                        int want = (h.Selected + 1) % h.Groups.Count;
                        yield return null;   // the hotbar is redrawn when the arms change; let it be laid out
                        yield return null;
                        if (Hud.I.Slot(want) is VisualElement sl && !float.IsNaN(sl.worldBound.x))
                        {
                            yield return Tap(On(sl));
                            buttons++;
                            if (h.Selected != want) Fail($"hotbar tap selected {h.Selected}, not {want}: slot {sl.worldBound}, finger {TouchPad.LastBegin}");
                        }
                    }
                    slot = Slot.ByType[g.Type];
                    aim = slot.Centre;
                    var f = slot.ring ? (aim - slot.transform.position).normalized : slot.transform.forward;
                    f.y = 0;
                    goal = aim + f.normalized * 1.4f;
                }
                else
                {
                    if (!target || target.state != Coo.St.Loose)
                    {
                        var me = pl.transform.position;
                        target = Herd.I.Loose.Where(c => c && !c.Special && c.type != null && !skip.Contains(c))
                            .OrderBy(c => (c.transform.position - me).sqrMagnitude * (h.Groups.Any(x => x.Type == c.type) ? .3f : 1)).FirstOrDefault();
                        if (!target) break;
                    }
                    aim = target.transform.position + Vector3.up * .08f;
                    var d = aim - pl.transform.position;
                    d.y = 0;
                    goal = aim - d.normalized * 1.2f;
                }

                // look: drag the right thumb toward the aim
                var cam = pl.cam.transform;
                var to = aim - cam.position;
                float wantYaw = Mathf.Atan2(to.x, to.z) * Mathf.Rad2Deg;
                float wantPitch = -Mathf.Atan2(to.y, new Vector2(to.x, to.z).magnitude) * Mathf.Rad2Deg;
                var look = new Vector2(Mathf.Clamp(Mathf.DeltaAngle(pl.yaw, wantYaw) * .35f, -12, 12), Mathf.Clamp(-(wantPitch - pl.pitch) * .35f, -10, 10));
                float perDeg = Mathf.Min(Screen.width, Screen.height) / 150f / Mathf.Max(Settings.Sens, .1f);
                if (look.magnitude > .3f)
                {
                    if (!down.ContainsKey(LookId)) Send(LookId, TouchPhase.Began, lookFrom);
                    else
                    {
                        var p = down[LookId] + look * perDeg;
                        if (p.x < Screen.width * .45f || p.x > Screen.width * .95f || p.y < Screen.height * .1f || p.y > Screen.height * .9f) Lift(LookId);
                        else Send(LookId, TouchPhase.Moved, p);
                    }
                }
                else Lift(LookId);

                // walk: push the left thumb on the stick
                var gd = goal - pl.transform.position;
                gd.y = 0;
                if (gd.magnitude > .35f)
                {
                    var local = Quaternion.Euler(0, -pl.yaw, 0) * gd.normalized;
                    float r = 170 * .4f * px;
                    bool run = gd.magnitude > 4 && Game.I.Has(Upgrade.Sprint);
                    var p = stickAt + new Vector2(local.x, local.z) * r * (run ? 1.5f : .95f);
                    if (!down.ContainsKey(StickId)) Send(StickId, TouchPhase.Began, stickAt);
                    else Send(StickId, TouchPhase.Moved, p);
                }
                else Lift(StickId);

                // tap the coo or the shelf where it shows on screen, once it's in reach
                float dist = Vector3.Distance(cam.position, aim);
                var sp = pl.cam.WorldToScreenPoint(aim);
                bool onScreen = sp.z > 0 && sp.x > Screen.width * .05f && sp.x < Screen.width * .7f && sp.y > Screen.height * .2f && sp.y < Screen.height * .85f;
                if (dist < h.Reach - .15f && onScreen && Time.time > tapT)
                {
                    tapT = Time.time + .25f;
                    int had = h.Count, sorted = Game.I.SortedTotal;
                    yield return Tap(sp);
                    taps++;
                    if (h.Count > had) picks++;
                    if (Game.I.SortedTotal > sorted) shelved++;
                    if (!slot && h.Count > had) target = null;
                    if (!triedThrow && h.Count > 1 && !delivering)
                    {
                        // throw one away with the button, then carry on
                        triedThrow = true;
                        int n = h.Count;
                        yield return Button("throw");
                        yield return new WaitForSeconds(.3f);
                        if (h.Count != n - 1) Fail($"throw left {h.Count} of {n}");
                    }
                    continue;
                }

                UnityEngine.Object g0 = slot ? (UnityEngine.Object)slot : target;
                sameT = g0 == lastGoal ? sameT + Time.deltaTime : 0;
                lastGoal = g0;
                if (sameT > 8)
                {
                    Debug.Log($"HIGHLANDS touch stuck on {(slot ? "slot " + slot.type.name : "coo")} dist {dist:0.0} onScreen {onScreen} warn '{h.Warn}'");
                    skip.Add(g0);
                    sameT = 0;
                    if (slot) delivering = false;
                    pl.Teleport(goal + Vector3.up * .1f, pl.yaw);
                }

                // the first time an upgrade is affordable, buy it through the upgrades button
                if (!triedUpgrades && Game.I.S.money >= Upgrade.Arms.cost[0] + 5)
                {
                    triedUpgrades = true;
                    Lift(LookId);
                    Lift(StickId);
                    yield return Button("upgrades");
                    yield return new WaitForSecondsRealtime(.6f);
                    if (!Menus.I.Open) Fail("upgrades button didn't open the machine");
                    at.Snap("touch_02_upgrades");
                    int lvl = Game.I.Level(Upgrade.Arms);
                    var card = Hud.I.Root.Query(className: "upcard").ToList().FirstOrDefault(c => c.Q<Label>(className: "name")?.text == Upgrade.Arms.name);
                    if (card != null)
                    {
                        yield return Tap(On(card));
                        yield return new WaitForSecondsRealtime(.4f);
                        var buy = Hud.I.Root.Q(className: "detail")?.Q<Label>(className: "btn");
                        if (buy != null) yield return Tap(On(buy));
                        yield return new WaitForSecondsRealtime(.5f);
                        menuTaps += 2;
                    }
                    if (Game.I.Level(Upgrade.Arms) <= lvl) Fail("couldn't buy Bigger Arms by touch");
                    at.Snap("touch_03_bought");
                    yield return Press("Back to sorting");
                }
                else if (triedUpgrades)
                    foreach (var u in new[] { Upgrade.Reach, Upgrade.Sprint, Upgrade.Arms, Upgrade.Crouch, Upgrade.Find })
                        if (Game.I.Level(u) < u.Max && Game.I.S.money >= u.cost[Game.I.Level(u)] + 20)
                        {
                            Game.I.Buy(u);
                            break;
                        }

                if (Time.time > snapT && shots < 9)
                {
                    snapT = Time.time + 25;
                    at.Snap($"touch_{++shots:00}_play");
                }
                if (Time.time - lastLog > 10)
                {
                    lastLog = Time.time;
                    Debug.Log($"HIGHLANDS touch t={Time.time:0} sorted {Game.I.SortedTotal} money {Game.I.S.money} carry {h.Count}/{Game.I.Carry} " +
                              $"taps {taps} picks {picks} shelved {shelved} fps {1 / Time.smoothDeltaTime:0}");
                }
                yield return null;
            }
            Lift(LookId);
            Lift(StickId);
            yield return null;
            at.Snap("touch_end");
            Debug.Log($"HIGHLANDS touch done: sorted {Game.I.SortedTotal} in {seconds}s, taps {taps} (picked {picks}, shelved {shelved}), " +
                      $"buttons {buttons}, menu taps {menuTaps}, failures {failures}");
            InputSystem.RemoveDevice(ts);
        }

        IEnumerator PadTurn()
        {
            var pad = InputSystem.AddDevice<Gamepad>("BotPad");
            var touch = Hud.I.Root.Q("touch");
            var from = Player.I.transform.position;
            for (int i = 0; i < 40; i++)
            {
                InputSystem.QueueStateEvent(pad, new GamepadState { leftStick = new Vector2(0, 1) });
                yield return null;
            }
            InputSystem.QueueStateEvent(pad, new GamepadState());
            yield return null;
            yield return null;
            float moved = Vector3.Distance(from, Player.I.transform.position);
            bool hidden = touch == null || touch.ClassListContains("hide");
            Debug.Log($"HIGHLANDS touch pad: walked {moved:0.00}m, touch controls {(hidden ? "hidden" : "still showing")}, prompts for {(In.Pad ? "the pad" : "touch")}");
            if (moved < .5f) Fail("the controller's stick didn't walk");
            if (!hidden || !In.Pad) Fail("the touch controls stayed up with a controller in use");
            yield return Tap(new Vector2(Screen.width * .6f, Screen.height * .8f));
            yield return null;
            if (touch != null && touch.ClassListContains("hide") || !In.Touch) Fail("the touch controls didn't come back after a touch");
            InputSystem.RemoveDevice(pad);
        }

        IEnumerator TestOatcake(AutoTest at)
        {
            var counter = FindFirstObjectByType<TreatCounter>();
            if (!counter)
            {
                Fail("missing treat counter");
                yield break;
            }
            var player = Player.I;
            var start = player.transform.position;
            float yaw = player.yaw, pitch = player.pitch;
            player.Teleport(counter.transform.position + 2.1f * counter.transform.forward + Vector3.up * .12f, 0);
            player.pitch = 4;
            yield return new WaitForSeconds(.6f);

            IEnumerator Browse()
            {
                yield return Tap(player.cam.WorldToScreenPoint(counter.transform.position + Vector3.up * 1.45f));
                yield return new WaitForSecondsRealtime(.6f);
            }

            var game = Game.I;
            int money = game.S.money, carry = game.Carry, spent = game.S.spent;
            string buy = $"Buy for {TreatCounter.Price} coins";
            at.Snap("oatcake_01_counter");
            yield return Browse();
            if (Find(TreatCounter.Item) == null || Find(buy) != null || game.S.money != money)
                Fail("browsing without enough coins");
            yield return Press("Back to sorting");
            game.Earn(TreatCounter.Price);
            yield return Browse();
            if (Find(buy) == null || game.S.money != money + TreatCounter.Price) Fail("missing fixed-price offer");
            at.Snap("oatcake_02_offer");
            yield return Press(buy);
            if (!game.HasOatcake || game.Carry != carry + TreatCounter.ExtraCarry || game.S.money != money ||
                game.S.spent != spent + TreatCounter.Price) Fail("incorrect oatcake charge or capacity");
            at.Snap("oatcake_03_owned");
            yield return Press("Back to sorting");
            yield return Browse();
            if (Find(TreatCounter.Item) == null || Find(buy) != null) Fail("could buy a second oatcake");
            yield return Press("Back to sorting");
            var saved = JsonUtility.FromJson<SaveData>(System.IO.File.ReadAllText(Game.SavePath));
            if (!saved.ach.Contains("oatcake") || saved.carryBonus != game.S.carryBonus || saved.money != money)
                Fail("oatcake purchase did not persist");
            Debug.Log($"HIGHLANDS oatcake QA carry {carry} to {game.Carry}, spent {game.S.spent - spent}, failures {failures}");
            player.Teleport(start, yaw);
            player.pitch = pitch;
        }

        /// <summary>Taps one of the on-screen buttons, holding it for a few frames.</summary>
        IEnumerator Button(string id, int frames = 2)
        {
            var b = Hud.I.Root.Q("t-" + id);
            if (b == null || b.resolvedStyle.display == DisplayStyle.None)
            {
                Fail($"no {id} button to press");
                yield break;
            }
            var p = On(b);
            Send(TapId, TouchPhase.Began, p);
            for (int i = 0; i < frames; i++) yield return null;
            Send(TapId, TouchPhase.Ended, p);
            yield return null;
            buttons++;
        }
        /// <summary>Taps the first menu button showing one of these words.</summary>
        IEnumerator Press(params string[] words)
        {
            yield return new WaitForSecondsRealtime(.4f);
            foreach (var w in words)
                if (Find(w) is VisualElement e)
                {
                    yield return Tap(On(e));
                    menuTaps++;
                    yield return new WaitForSecondsRealtime(.5f);
                    yield break;
                }
            Fail("no menu button " + string.Join("/", words));
            Menus.I.Close();
        }
    }
}
