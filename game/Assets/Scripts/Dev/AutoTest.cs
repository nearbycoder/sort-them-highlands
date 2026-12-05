using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using Unity.Profiling;
using UnityEngine;
using UnityEngine.UIElements;

namespace Highlands
{
    /// <summary>
    /// Development harness, idle in a normal launch.
    ///   -shots DIR        renders a tour of views and menus into DIR
    ///   -bot SECONDS      a bot plays with the real controls and logs how it got on
    ///   -finish N         sorts everything but N coos instantly (to test the ending)
    ///   -bench PRESET|all  stands at fixed views and logs frame times, draw calls and triangles per graphics preset
    ///   -touchbot SECONDS  the same with fingers on the touch controls (see TouchTest)
    ///   -out DIR          where screenshots go
    /// </summary>
    [DefaultExecutionOrder(200)]
    public class AutoTest : MonoBehaviour
    {
        string outDir;
        RenderTexture rt, ui;
        /// <summary>The command line, plus HIGHLANDS_ARGS from the environment: an iPhone app is started with no command line,
        /// but the Simulator passes environment variables on (SIMCTL_CHILD_HIGHLANDS_ARGS="-touchbot 90" xcrun simctl launch ...).</summary>
        static string[] Args => Environment.GetCommandLineArgs()
            .Concat((Environment.GetEnvironmentVariable("HIGHLANDS_ARGS") ?? "").Split(' ', StringSplitOptions.RemoveEmptyEntries)).ToArray();
        static string Arg(string n)
        {
            var a = Args;
            int i = Array.IndexOf(a, n);
            return i >= 0 && i + 1 < a.Length ? a[i + 1] : null;
        }
        static bool Flag(string n) => Array.IndexOf(Args, n) >= 0;

        void Awake()
        {
            if (Arg("-shots") != null || Arg("-bot") != null || Arg("-finish") != null || Arg("-bench") != null || Flag("-pad") || Arg("-film") != null || Arg("-touchbot") != null)
            {
                Game.Testing = true;
                Flow.SkipTitle = !Flag("-title");
                Flow.Fresh = !Flag("-keep");
            }
        }
        IEnumerator Start()
        {
            string shots = Arg("-shots"), bot = Arg("-bot"), finish = Arg("-finish"), bench = Arg("-bench"), film = Arg("-film"), touch = Arg("-touchbot");
            bool pad = Flag("-pad");
            if (shots == null && bot == null && finish == null && bench == null && !pad && film == null && touch == null) yield break;
            outDir = Arg("-out") ?? shots ?? ".";
            Directory.CreateDirectory(outDir);
            In.Bot = new In.BotInput();
            Application.targetFrameRate = -1;
            QualitySettings.vSyncCount = 0;
            Settings.Master = 0;
            Settings.Bob = false;
            if (Application.isBatchMode)
            {
                rt = new RenderTexture(1600, 900, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB);
                ui = new RenderTexture(rt.descriptor);
                Camera.main.targetTexture = rt;
                foreach (var d in FindObjectsByType<UIDocument>(FindObjectsSortMode.None))
                {
                    d.panelSettings.targetTexture = ui;
                    d.panelSettings.clearColor = true;
                    d.panelSettings.colorClearValue = Color.clear;
                }
            }
            float t0 = Time.realtimeSinceStartup;
            while (!Herd.I || !Herd.I.Ready || Flow.SkipTitle && !Flow.I.Playing) yield return null;
            Debug.Log($"HIGHLANDS ready in {Time.realtimeSinceStartup - t0:0.0}s: {Herd.I.Loose.Count} loose coos, {Slot.All.Count} slots, {Catalogue.Types.Length} types");
            yield return new WaitForSeconds(1);
            if (shots != null) yield return Shots();
            if (bot != null) yield return Bot(float.Parse(bot));
            if (finish != null) yield return Finish(int.Parse(finish));
            if (bench != null) yield return Bench(bench);
            if (pad) yield return PadTest();
            if (film != null) yield return gameObject.AddComponent<Film>().Script(film, outDir);
            if (touch != null) yield return gameObject.AddComponent<TouchTest>().Run(float.Parse(touch, System.Globalization.CultureInfo.InvariantCulture), this);
            Debug.Log("HIGHLANDS test done");
            Application.Quit();
        }

        Texture2D Read(RenderTexture r)
        {
            var t = new Texture2D(r.width, r.height, TextureFormat.RGBA32, false);
            var o = RenderTexture.active;
            RenderTexture.active = r;
            t.ReadPixels(new Rect(0, 0, r.width, r.height), 0, 0);
            RenderTexture.active = o;
            return t;
        }
        public void Snap(string name)
        {
            string path = Path.Combine(outDir, name + ".png");
            if (!Application.isBatchMode)
            {
                // a phone puts screenshots in the app's own folder, and wants only the file name
                ScreenCapture.CaptureScreenshot(Application.isMobilePlatform ? name + ".png" : path);
                Debug.Log("HIGHLANDS shot " + name);
                return;
            }
            var cam = Camera.main;
            if (cam && cam.targetTexture == rt) cam.Render();
            var a = Read(rt);
            var b = Read(ui);
            var p = a.GetPixels32();
            var q = b.GetPixels32();
            for (int i = 0; i < p.Length; i++)
            {
                int k = 255 - q[i].a;
                p[i] = new Color32((byte)Mathf.Min(255, q[i].r + p[i].r * k / 255), (byte)Mathf.Min(255, q[i].g + p[i].g * k / 255),
                                   (byte)Mathf.Min(255, q[i].b + p[i].b * k / 255), 255);
            }
            a.SetPixels32(p);
            File.WriteAllBytes(path, a.EncodeToPNG());
            Destroy(a);
            Destroy(b);
            Debug.Log("HIGHLANDS shot " + path);
        }

        void Stand(Vector3 p, Vector3 look)
        {
            var pl = Player.I;
            pl.Teleport(p, 0);
            pl.Face(look, 1);
        }
        IEnumerator Frames(int n)
        {
            for (int i = 0; i < n; i++) yield return new WaitForEndOfFrame();
        }

        IEnumerator Shots()
        {
            var pl = Player.I;
            Stand(Shop.I.spawn.position, Shop.I.spawn.position + new Vector3(0, 1.3f, 8));
            yield return new WaitForSeconds(.5f);
            Snap("01_spawn");
            // the tutorial: empty hands at the heap, then a coo in hand with the beam showing the way, then at its shelf
            yield return new WaitForSeconds(1.2f);
            Hud.I.HideSpeech();
            Stand(new Vector3(-2, 0, -3), Herd.I.pileCentre + Vector3.up * .3f);
            yield return new WaitForSeconds(1);
            Snap("00a_tut_pick");
            yield return Frames(2);   // a windowed capture lands at the end of the frame
            var tc = Herd.I.Loose.FirstOrDefault(x => !x.Special && x.type != null && Slot.ByType.TryGetValue(x.type, out var y) && !y.ring);
            if (tc)
            {
                var ts = Slot.ByType[tc.type];
                Hands.I.Pick(tc, true);
                var away = ts.transform.parent.forward;
                away.y = 0;
                Stand(new Vector3(ts.Centre.x, 0, ts.Centre.z) + away.normalized * 7 + Vector3.Cross(Vector3.up, away).normalized * 2, ts.Centre + Vector3.up * .8f);
                yield return new WaitForSeconds(1);
                Snap("00b_tut_find");
            yield return Frames(2);   // a windowed capture lands at the end of the frame
                Stand(new Vector3(ts.Centre.x, 0, ts.Centre.z) + away.normalized * 1.5f, ts.Centre);
                yield return new WaitForSeconds(.6f);
                Snap("00c_tut_shelve");
            yield return Frames(2);   // a windowed capture lands at the end of the frame
                if (Hands.I.Count > 0) ts.Take(Hands.I.Take(Hands.I.Groups[0]));
            }
            Stand(new Vector3(-2, 0, -3), Herd.I.pileCentre + Vector3.up * .3f);
            yield return Frames(4);
            Snap("02_heap");
            // close to a shelf, with a coo in hand
            var s = Slot.All.FirstOrDefault(x => !x.ring);
            if (s)
            {
                var f = s.transform.parent.forward;
                Stand(s.transform.position + f * 1.6f - Vector3.up * s.transform.position.y, s.Centre);
                var c = Herd.I.Loose.First(x => x.type == s.type);
                Hands.I.Pick(c, true);
                yield return Frames(4);
                Snap("03_shelf");
                for (int i = 0; i < 4 && Hands.I.Count > 0; i++) s.Take(Hands.I.Take(Hands.I.Groups[0]));
                foreach (var o in Herd.I.Loose.Where(x => x.type == s.type).Take(s.type.count).ToList())
                    if (!s.Full) s.Take(o);
                yield return new WaitForSeconds(1.2f);
                Snap("04_shelf_done");
            }
            Stand(new Vector3(0, 0, -2), new Vector3(7, 1.8f, 1));
            yield return Frames(4);
            Snap("05_tower");
            Stand(new Vector3(-12, 0, 6), new Vector3(-12, 1.6f, 12));
            yield return Frames(4);
            Snap("06_north_wall");
            Stand(new Vector3(-15.9f, 0, -1.3f), new Vector3(-17.4f, .7f, -.3f));
            yield return Frames(4);
            Snap("06b_barrel");
            Stand(new Vector3(19, 0, 1.5f), new Vector3(23, 1.3f, 4.2f));
            yield return Frames(4);
            Snap("07_bothy");
            Stand(new Vector3(23.6f, 0, .2f), new Vector3(25.7f, .45f, .2f));
            yield return new WaitForSeconds(1.2f);
            Snap("07b_fire");
            Stand(new Vector3(22.6f, 0, 5.4f), new Vector3(22.6f, 1.0f, 8));
            yield return Frames(4);
            Snap("08_hall_of_hooves");
            Stand(new Vector3(0, 0, -9.5f), new Vector3(0, 1.4f, -6.4f));
            Game.I.Earn(400);
            yield return Frames(4);
            Snap("09_machines");
            Hud.I.HideSpeech();
            Menus.I.Upgrades();
            yield return new WaitForSecondsRealtime(.7f);
            Snap("10_upgrades");
            Menus.I.Close();
            Menus.I.PauseMenu();
            yield return new WaitForSecondsRealtime(.7f);
            Snap("11_pause");
            Menus.I.Book(Menus.I.PauseMenu);
            yield return new WaitForSecondsRealtime(.7f);
            Snap("11b_achievements");
            Menus.I.SettingsPanel(Menus.I.PauseMenu);
            yield return new WaitForSecondsRealtime(.7f);
            Snap("11c_settings");
            Menus.I.SettingsPanel(Menus.I.PauseMenu, 2);
            yield return new WaitForSecondsRealtime(.7f);
            Snap("11e_graphics");
            Menus.I.SettingsPanel(Menus.I.PauseMenu, 3);
            yield return new WaitForSecondsRealtime(.7f);
            Snap("11f_display");
            Menus.I.Title();
            yield return new WaitForSecondsRealtime(1.2f);
            Snap("11d_title");
            Menus.I.Close();
            Hud.I.Hints("[LMB] Pick up | [LMB] Shelve | [RMB] Throw | [TAB] Upgrades", 30);
            // a few coos in hand for the inventory list
            foreach (var c in Herd.I.Loose.Take(6).ToList()) Hands.I.Pick(c, true);
            Stand(new Vector3(-6, 0, -4), Herd.I.pileCentre);
            yield return Frames(4);
            Snap("12_carrying");
            Stand(new Vector3(-12, 3.5f, -9), new Vector3(4, 0, 4));
            pl.Frozen = true;
            yield return Frames(4);
            Snap("13_overview");
            pl.Frozen = false;
        }

        // ---- the benchmark ------------------------------------------------------------------------------
        IEnumerator Bench(string which)
        {
            var presets = which == "all" ? new[] { 0, 1, 2, 3 } : new[] { int.Parse(which) };
            var views = new (string name, Vector3 at, Vector3 look)[]
            {
                ("hall", Shop.I.spawn.position, Shop.I.spawn.position + new Vector3(0, 1.3f, 8)),
                ("heap", new Vector3(-2, 0, -3), Herd.I.pileCentre + Vector3.up * .3f),
                ("over", new Vector3(-12, 3.5f, -9), new Vector3(4, 0, 4)),
                ("bothy", new Vector3(19.4f, 0, -2.6f), new Vector3(23.5f, 1.2f, 4)),
            };
            var pl = Player.I;
            pl.Frozen = true;
            using var batches = ProfilerRecorder.StartNew(ProfilerCategory.Render, "Batches Count");
            using var setpass = ProfilerRecorder.StartNew(ProfilerCategory.Render, "SetPass Calls Count");
            using var tris = ProfilerRecorder.StartNew(ProfilerCategory.Render, "Triangles Count");
            using var shadow = ProfilerRecorder.StartNew(ProfilerCategory.Render, "Shadow Casters Count");
            // where the main thread's time goes (most of these markers only exist in a development build, such as the Simulator's)
            var parts = new (string name, ProfilerRecorder r)[]
            {
                ("physics", ProfilerRecorder.StartNew(ProfilerCategory.Physics, "FixedUpdate.PhysicsFixedUpdate")),
                ("scripts", ProfilerRecorder.StartNew(ProfilerCategory.Scripts, "Update.ScriptRunBehaviourUpdate")),
                ("late", ProfilerRecorder.StartNew(ProfilerCategory.Scripts, "PreLateUpdate.ScriptRunBehaviourLateUpdate")),
                ("render", ProfilerRecorder.StartNew(ProfilerCategory.Render, "PostLateUpdate.FinishFrameRendering")),
                ("ui", ProfilerRecorder.StartNew(ProfilerCategory.Gui, "UIElementsUpdatePanels")),
                ("anim", ProfilerRecorder.StartNew(ProfilerCategory.Animation, "PreLateUpdate.DirectorUpdateAnimationBegin")),
                ("audio", ProfilerRecorder.StartNew(ProfilerCategory.Audio, "PostLateUpdate.UpdateAudio")),
            };
            using var bodies = ProfilerRecorder.StartNew(ProfilerCategory.Physics, "Active Dynamic Bodies");
            using var gcAlloc = ProfilerRecorder.StartNew(ProfilerCategory.Memory, "GC Allocated In Frame");
            var timing = new FrameTiming[1];
            Debug.Log($"HIGHLANDS bench {Screen.width}x{Screen.height} on {SystemInfo.graphicsDeviceName} ({SystemInfo.graphicsMemorySize} MB), detect={Settings.Presets[Settings.Detect()]}");
            foreach (int q in presets)
            {
                Settings.Preset(q);
                Settings.AutoRes = false;
                Settings.Graphics();
                QualitySettings.vSyncCount = 0;
                Application.targetFrameRate = -1;
                foreach (var v in views)
                {
                    Stand(v.at, v.look);
                    yield return new WaitForSecondsRealtime(.6f);
                    var dts = new List<float>();
                    float cpu = 0, gpu = 0;
                    long b = 0, sp = 0, tr = 0, sh = 0, bod = 0, gc = 0;
                    var part = new double[parts.Length];
                    int n = 0;
                    for (float t = 0; t < 2.5f; t += Time.unscaledDeltaTime)
                    {
                        yield return null;
                        dts.Add(Time.unscaledDeltaTime * 1000);
                        FrameTimingManager.CaptureFrameTimings();
                        if (FrameTimingManager.GetLatestTimings(1, timing) > 0)
                        {
                            cpu += (float)timing[0].cpuFrameTime;
                            gpu += (float)timing[0].gpuFrameTime;
                        }
                        b += batches.LastValue;
                        sp += setpass.LastValue;
                        tr += tris.LastValue;
                        sh += shadow.LastValue;
                        bod += bodies.LastValue;
                        gc += gcAlloc.LastValue;
                        for (int i = 0; i < parts.Length; i++) part[i] += parts[i].r.Valid ? parts[i].r.LastValue / 1e6 : 0;
                        n++;
                    }
                    dts.Sort();
                    float avg = dts.Average(), p99 = dts[Mathf.Min(dts.Count - 1, (int)(dts.Count * .99f))];
                    Debug.Log($"HIGHLANDS bench {Settings.Presets[q],-6} {v.name,-6} {1000 / avg,6:0} fps  avg {avg,5:0.0} ms  p99 {p99,5:0.0} ms  cpu {cpu / n,5:0.0}  gpu {gpu / n,5:0.0}  batches {b / n,5}  setpass {sp / n,4}  tris {tr / n / 1e6f,5:0.00}M  shadowcasters {sh / n}");
                    Debug.Log($"HIGHLANDS bench   main thread ms: " + string.Join("  ", parts.Select((x, i) => $"{x.name} {(x.r.Valid ? (part[i] / n).ToString("0.00") : "-")}")) +
                              $"  awake bodies {bod / n}  gc {gc / n / 1024f:0.0} KB/frame");
                    if (v.name == "over" || v.name == "heap")
                    {
                        Snap($"bench_{q}_{v.name}");
                        yield return null;
                        yield return null;
                    }
                }
            }
            foreach (var x in parts) x.r.Dispose();
            pl.Frozen = false;
        }

        // ---- the controller test: a virtual gamepad walks every menu --------------------------------
        static string Name(VisualElement e)
        {
            if (e == null) return "(nothing)";
            if (e is Label l && !string.IsNullOrEmpty(l.text)) return l.text;
            var t = e.Query<Label>().ToList().FirstOrDefault(x => !string.IsNullOrEmpty(x.text));
            return t != null ? t.text : e.name ?? e.GetType().Name;
        }
        IEnumerator PadTest()
        {
            In.Bot = null;
            var pad = UnityEngine.InputSystem.InputSystem.AddDevice<UnityEngine.InputSystem.Gamepad>();
            var hud = Hud.I.Root;
            IEnumerator Press(UnityEngine.InputSystem.LowLevel.GamepadButton b)
            {
                UnityEngine.InputSystem.InputSystem.QueueStateEvent(pad, new UnityEngine.InputSystem.LowLevel.GamepadState().WithButton(b));
                yield return null;
                yield return null;
                UnityEngine.InputSystem.InputSystem.QueueStateEvent(pad, new UnityEngine.InputSystem.LowLevel.GamepadState());
                yield return new WaitForSecondsRealtime(.45f);
            }
            string Focused() => Name(Menus.I.Current);
            IEnumerator Walk(string menu, UnityEngine.InputSystem.LowLevel.GamepadButton b, int n)
            {
                yield return new WaitForSecondsRealtime(.6f);
                var seen = new List<string> { Focused() };
                for (int i = 0; i < n; i++)
                {
                    yield return Press(b);
                    seen.Add(Focused());
                }
                Debug.Log($"HIGHLANDS pad {menu} {b}: " + string.Join(" > ", seen));
            }
            var D = UnityEngine.InputSystem.LowLevel.GamepadButton.DpadDown;
            var R = UnityEngine.InputSystem.LowLevel.GamepadButton.DpadRight;
            var U = UnityEngine.InputSystem.LowLevel.GamepadButton.DpadUp;
            Menus.I.Title();
            yield return Walk("title", D, 6);
            Menus.I.PauseMenu();
            yield return Walk("pause", D, 7);
            yield return Walk("pause", U, 3);
            for (int tab = 0; tab < 4; tab++)
            {
                Menus.I.SettingsPanel(Menus.I.PauseMenu, tab);
                yield return Walk("settings" + tab, D, 9);
            }
            Menus.I.SettingsPanel(Menus.I.PauseMenu, 0);
            yield return Walk("settings tabs", R, 4);
            yield return Press(UnityEngine.InputSystem.LowLevel.GamepadButton.RightShoulder);
            yield return Walk("settings after RB", D, 2);
            Menus.I.SettingsPanel(Menus.I.PauseMenu, 3);
            yield return new WaitForSecondsRealtime(.6f);
            yield return Press(D);
            yield return Press(D);
            string before = Focused();
            float fc = Settings.Cap;
            yield return Press(R);
            Debug.Log($"HIGHLANDS pad adjust on '{before}': cap {fc} -> {Settings.Cap}");
            Menus.I.Upgrades();
            yield return Walk("upgrades", R, 4);
            yield return Walk("upgrades", D, 4);
            Menus.I.Book(Menus.I.PauseMenu);
            yield return Walk("book", D, 3);
            Menus.I.Close();
            UnityEngine.InputSystem.InputSystem.RemoveDevice(pad);
        }

        // ---- the bot ---------------------------------------------------------------------------------
        IEnumerator Bot(float seconds)
        {
            var b = In.Bot;
            var pl = Player.I;
            var h = Hands.I;
            float end = Time.time + seconds;
            bool delivering = false;
            var skip = new HashSet<UnityEngine.Object>();
            Vector3 lastPos = pl.transform.position;
            float lastLog = 0;
            Coo target = null;
            int picks = 0, shelves = 0, tps = 0;
            float stuckT = 0, sameT = 0;
            UnityEngine.Object lastGoal = null;
            Application.targetFrameRate = Application.isBatchMode ? 60 : 300;
            QualitySettings.vSyncCount = 0;
            while (Time.time < end)
            {
                b.fireDown = b.fire = false;
                b.look = Vector2.zero;
                b.move = Vector2.zero;
                Vector3 goal;
                Vector3 aim;
                Slot slot = null;
                // fill the arms, then deliver the lot, like a person would
                if (h.Count >= Game.I.Carry) delivering = true;
                if (h.Count == 0) delivering = false;
                if (delivering)
                {
                    // take what we carry to its shelf
                    var g = h.Groups.FirstOrDefault(x => x.Type != null && Slot.ByType.ContainsKey(x.Type) && !Slot.ByType[x.Type].Full && !skip.Contains(Slot.ByType[x.Type]));
                    if (g == null)
                    {
                        b.drop = true;
                        yield return null;
                        b.drop = false;
                        continue;
                    }
                    h.Selected = h.Groups.IndexOf(g);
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
                        // the nearest loose coo whose shelf still has room, preferring kinds we already hold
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
                // steer: look at the aim point, walk to the goal
                var cam = pl.cam.transform;
                var to = aim - cam.position;
                float wantYaw = Mathf.Atan2(to.x, to.z) * Mathf.Rad2Deg;
                float wantPitch = -Mathf.Atan2(to.y, new Vector2(to.x, to.z).magnitude) * Mathf.Rad2Deg;
                b.look = new Vector2(Mathf.Clamp(Mathf.DeltaAngle(pl.yaw, wantYaw) * .5f, -25, 25), Mathf.Clamp(-(wantPitch - pl.pitch) * .5f, -20, 20));
                var gd = goal - pl.transform.position;
                gd.y = 0;
                if (gd.magnitude > .35f)
                {
                    var local = Quaternion.Euler(0, -pl.yaw, 0) * gd.normalized;
                    b.move = new Vector2(local.x, local.z);
                    b.sprint = gd.magnitude > 4;
                }
                bool aimed = slot ? h.AimSlot == slot : h.AimCoo && h.AimCoo.state == Coo.St.Loose && !h.AimCoo.Special;
                if (aimed)
                {
                    b.fire = true;
                    b.fireDown = true;
                    if (slot) shelves++;
                    else picks++;
                    if (!slot) target = null;
                }
                if ((pl.transform.position - lastPos).magnitude < .002f && b.move != Vector2.zero) stuckT += Time.deltaTime;
                else stuckT = 0;
                lastPos = pl.transform.position;
                UnityEngine.Object g0 = slot ? (UnityEngine.Object)slot : target;
                if (g0 == lastGoal) sameT += Time.deltaTime;
                else sameT = 0;
                lastGoal = g0;
                if (sameT > 6)
                {
                    var ray = new Ray(cam.position, cam.forward);
                    var hits = Physics.RaycastAll(ray, 4, Layers.AimMask, QueryTriggerInteraction.Collide).OrderBy(x => x.distance)
                        .Select(x => $"{x.collider.name}[{LayerMask.LayerToName(x.collider.gameObject.layer)}]@{x.distance:0.00}");
                    Debug.Log($"HIGHLANDS bot stuck on {(slot ? "slot " + slot.type.name : "coo " + (target ? target.name : "-"))} aimSlot={(h.AimSlot ? h.AimSlot.type.name : "-")} " +
                              $"aimCoo={(h.AimCoo ? h.AimCoo.name : "-")} reach {h.Reach:0.0} hits: {string.Join(", ", hits)} warn '{h.Warn}'");
                    sameT = 0;
                    stuckT = 99;
                    if (g0) skip.Add(g0);
                    if (slot) delivering = false;
                }
                if (stuckT > 1.5f)
                {
                    pl.Teleport(goal + Vector3.up * .1f, pl.yaw);
                    stuckT = 0;
                    tps++;
                    target = null;
                }
                // spend money on upgrades now and then, like a player would
                foreach (var u in new[] { Upgrade.Arms, Upgrade.Reach, Upgrade.Sprint, Upgrade.Arms, Upgrade.Find, Upgrade.Sense, Upgrade.Gather })
                    if (Game.I.Level(u) < u.Max && Game.I.S.money >= u.cost[Game.I.Level(u)] + 20)
                    {
                        Game.I.Buy(u);
                        break;
                    }
                if (Time.time - lastLog > 10)
                {
                    lastLog = Time.time;
                    Debug.Log($"HIGHLANDS bot t={Time.time:0} sorted {Game.I.SortedTotal} money {Game.I.S.money} carry {h.Count}/{Game.I.Carry} " +
                              $"clicks {picks}/{shelves} teleports {tps} fps {1 / Time.smoothDeltaTime:0}");
                }
                yield return null;
            }
            b.move = Vector2.zero;
            Snap("bot_end");
            Debug.Log($"HIGHLANDS bot done: sorted {Game.I.SortedTotal} in {seconds}s, {Game.I.TypesDone} shelves full, money {Game.I.S.money}");
        }

        // ---- the ending --------------------------------------------------------------------------------
        IEnumerator Finish(int leave)
        {
            var all = Herd.I.Loose.Where(c => c && !c.Special).ToList();
            int n = Mathf.Max(0, all.Count - leave);
            for (int i = 0; i < n; i++)
            {
                var c = all[i];
                if (Slot.ByType.TryGetValue(c.type, out var s) && !s.Full) s.Take(c);
                if (i % 200 == 0) yield return null;
            }
            yield return new WaitForSeconds(3);
            Debug.Log($"HIGHLANDS finish: sorted {Game.I.SortedTotal}/{Game.I.ShelfTotal}, everything={Game.I.Everything}");
            Stand(new Vector3(-6, 0, -6), new Vector3(-12, 1.5f, 12));
            yield return Frames(4);
            Snap("20_sorted_shop");
            if (leave == 0)
            {
                Stand(new Vector3(20.5f, 0, 4.2f), new Vector3(22.75f, 1.3f, 4.2f));
                yield return Frames(3);
                Ending.I.Begin();
                for (int i = 0; i < 16; i++)
                {
                    yield return new WaitForSeconds(2.5f);
                    In.Bot.fireDown = true;
                    yield return null;
                    In.Bot.fireDown = false;
                    Snap($"21_ending_{i:00}");
                }
            }
        }
    }
}
