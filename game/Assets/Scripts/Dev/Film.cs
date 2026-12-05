using System;
using System.Collections;
using System.Collections.Generic;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.Linq;
using UnityEngine;
using UnityEngine.UIElements;
using Debug = UnityEngine.Debug;

namespace Highlands
{
    /// <summary>
    /// Records trailer footage from the game itself, at any size and with real motion blur: time is slowed down so
    /// several moments are drawn and averaged into every frame. Run with  -film script.txt -out DIR [-draft].
    /// A script is a list of commands, run in order, and clips:
    ///
    ///   film name seconds
    ///     key  time  x y z  x y z  [fov] [roll]   free camera: where it is and what it looks at
    ///     pov  time  x z yaw pitch               or through the player's eyes, walking between these
    ///     at   time  command                     any command below, at that moment of the clip
    ///     hand amount                            handheld wobble
    ///     hud                                    show the HUD (hidden otherwise)
    ///   end
    ///
    /// Commands: wait s · money n · give Upgrade level · pick n · shelve · shelveall gap · throw · drop · ability i ·
    /// fill x y z n gap · fillnear n gap · progress fraction · spin symbol · pipes · bell · say text · menu upgrades|close ·
    /// buy Upgrade · ending · click · stand x z yaw pitch · clear · tut on|off
    /// Each clip writes name.mp4 and name.wav (what the game sounded like) into DIR.
    /// </summary>
    [DefaultExecutionOrder(300)]
    public class Film : MonoBehaviour
    {
        class Key
        {
            public float t, fov, roll;
            public Vector3 p, at;
        }
        class Pov
        {
            public float t, yaw, pitch;
            public Vector3 p;
        }

        const int Fps = 30;
        int W = 2560, H = 1440, sub = 6, open = 4;
        float clock, secs, hand;
        bool on, hud;
        int tick;
        readonly List<Key> keys = new List<Key>();
        readonly List<Pov> povs = new List<Pov>();
        readonly List<(float t, string[] cmd)> acts = new List<(float, string[])>();
        RenderTexture rt, ui, sum, fin;
        Material mat;
        Texture2D back;
        Process ff;
        Camera cam;
        UIDocument doc;
        Vector3 look;
        string dir;
        List<float> wav;

        static float F(string s) => float.Parse(s, CultureInfo.InvariantCulture);
        static Vector3 V(string[] a, int i) => new Vector3(F(a[i]), F(a[i + 1]), F(a[i + 2]));

        public IEnumerator Script(string file, string outDir)
        {
            dir = outDir;
            Directory.CreateDirectory(dir);
            if (Environment.GetCommandLineArgs().Contains("-draft")) (W, H, sub, open) = (960, 540, 2, 1);
            cam = Camera.main;
            doc = Hud.I.GetComponent<UIDocument>();
            Settings.Bob = false;
            Settings.ShowFps = false;
            Settings.Tutorial = false;
            Game.I.S.tut = 99;
            Sfx.MusicOn = false;   // the trailer has its own music
            var lines = File.ReadAllLines(file).Select(l => l.Split('#')[0].Trim()).Where(l => l.Length > 0).ToList();
            for (int i = 0; i < lines.Count; i++)
            {
                var a = Split(lines[i]);
                if (a[0] == "film")
                {
                    var body = new List<string[]>();
                    while (++i < lines.Count && lines[i] != "end") body.Add(Split(lines[i]));
                    yield return Clip(a, body);
                }
                else yield return Do(a);
            }
        }
        static string[] Split(string l) => l.Split((char[])null, StringSplitOptions.RemoveEmptyEntries);

        IEnumerator Clip(string[] head, List<string[]> body)
        {
            string name = head[1];
            secs = F(head[2]);
            keys.Clear();
            povs.Clear();
            acts.Clear();
            hand = 0;
            hud = false;
            float pre = .3f;
            foreach (var a in body)
                switch (a[0])
                {
                case "key":
                    keys.Add(new Key { t = F(a[1]), p = V(a, 2), at = V(a, 5), fov = a.Length > 8 ? F(a[8]) : 50, roll = a.Length > 9 ? F(a[9]) : 0 });
                    break;
                case "pov":
                    povs.Add(new Pov { t = F(a[1]), p = new Vector3(F(a[2]), 0, F(a[3])), yaw = F(a[4]), pitch = F(a[5]) });
                    break;
                case "at":
                    acts.Add((F(a[1]), a.Skip(2).ToArray()));
                    break;
                case "hand":
                    hand = F(a[1]);
                    break;
                case "hud":
                    hud = true;
                    break;
                case "pre":
                    pre = F(a[1]);
                    break;
                }
            acts.Sort((x, y) => x.t.CompareTo(y.t));
            Stage();
            ff = Process.Start(new ProcessStartInfo("/opt/homebrew/bin/ffmpeg",
                                                    $"-v error -y -f rawvideo -pix_fmt rgba -s {W}x{H} -r {Fps} -i - -vf vflip,format=yuv420p " +
                                                    $"-c:v libx264 -preset veryfast -crf {(W < 1000 ? 24 : 12)} \"{Path.Combine(dir, name + ".mp4")}\"") {
                UseShellExecute = false, RedirectStandardInput = true
            });
            wav = new List<float>();
            AudioRenderer.Start();
            Settings.Master = .9f;
            AudioListener.volume = .9f;
            UnityEngine.Random.InitState(7);
            Time.captureDeltaTime = 1f / (Fps * sub);
            clock = -pre;
            tick = 0;
            if (keys.Count > 0 || povs.Count > 0) Pose();
            on = true;
            while (clock < secs) yield return null;
            on = false;
            ff.StandardInput.Close();
            ff.WaitForExit();
            Time.captureDeltaTime = 0;
            AudioRenderer.Stop();
            Wav(Path.Combine(dir, name + ".wav"));
            Settings.Master = 0;
            AudioListener.volume = 0;
            cam.targetTexture = null;
            doc.panelSettings.targetTexture = null;
            Player.I.Frozen = false;
            Debug.Log($"HIGHLANDS filmed {name} {secs}s");
        }

        void Stage()
        {
            if (!rt)
            {
                rt = new RenderTexture(W, H, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 4 };
                ui = new RenderTexture(W, H, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB);
                fin = new RenderTexture(W, H, 0, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB);
                sum = new RenderTexture(W, H, 0, RenderTextureFormat.ARGBHalf, RenderTextureReadWrite.Linear);
                back = new Texture2D(W, H, TextureFormat.RGBA32, false);
                mat = new Material(Resources.Load<Shader>("Film"));
            }
            cam.targetTexture = rt;
            doc.panelSettings.targetTexture = hud ? ui : null;
            doc.panelSettings.clearColor = true;
            doc.panelSettings.colorClearValue = Color.clear;
            doc.rootVisualElement.style.display = hud ? DisplayStyle.Flex : DisplayStyle.None;
            QualitySettings.lodBias = 4;
            Player.I.Frozen = keys.Count > 0 || povs.Count > 0;
        }

        // ---- every moment ---------------------------------------------------------------------------------------
        void Update()
        {
            if (!on) return;
            clock += Time.captureDeltaTime;
            while (acts.Count > 0 && clock >= acts[0].t)
            {
                var c = acts[0].cmd;
                acts.RemoveAt(0);
                StartCoroutine(Do(c));
            }
            if (keys.Count > 0 || povs.Count > 0) Pose();
        }

        static T CR<T>(T p0, T p1, T p2, T p3, float u, Func<T, float, T> mul, Func<T, T, T> add)
        {
            // Catmull-Rom through p1..p2
            T a = mul(p1, 2), b = add(p2, mul(p0, -1)), c = add(add(mul(p0, 2), mul(p1, -5)), add(mul(p2, 4), mul(p3, -1)));
            T d = add(add(mul(p1, 3), mul(p0, -1)), add(mul(p2, -3), p3));
            return mul(add(add(a, mul(b, u)), add(mul(c, u * u), mul(d, u * u * u))), .5f);
        }
        static Vector3 C(Vector3 p0, Vector3 p1, Vector3 p2, Vector3 p3, float u) => CR(p0, p1, p2, p3, u, (v, k) => v * k, (x, y) => x + y);
        static float C(float p0, float p1, float p2, float p3, float u) => CR(p0, p1, p2, p3, u, (v, k) => v * k, (x, y) => x + y);

        static float Span<TK>(List<TK> l, Func<TK, float> t, float clock, out int i)
        {
            i = 0;
            while (i < l.Count - 2 && clock > t(l[i + 1])) i++;
            if (l.Count < 2) return 0;
            float a = t(l[i]), b = t(l[i + 1]);
            float u = b > a ? Mathf.Clamp01((clock - a) / (b - a)) : 0;
            if (l.Count == 2) u = Mathf.Lerp(u, Mathf.SmoothStep(0, 1, u), .6f);   // a single move eases in and out
            return u;
        }
        void Pose()
        {
            float tt = Mathf.Max(0, clock) * 1.1f;
            Vector3 N(float s, float f) => new Vector3(Mathf.PerlinNoise(tt * f, s) - .5f, Mathf.PerlinNoise(s, tt * f) - .5f, Mathf.PerlinNoise(tt * f, s + 9) - .5f);
            if (keys.Count > 0)
            {
                float u = Span(keys, k => k.t, clock, out int i);
                Key K(int k) => keys[Mathf.Clamp(k, 0, keys.Count - 1)];
                Key z = K(i - 1), a = K(i), b = K(i + 1), y = K(i + 2);
                var p = C(z.p, a.p, b.p, y.p, u) + N(3, .7f) * hand * .12f;
                look = C(z.at, a.at, b.at, y.at, u);
                var e = N(1, .9f) * hand * 2.2f;
                cam.transform.SetPositionAndRotation(p, Quaternion.LookRotation(look - p) * Quaternion.Euler(e.x, e.y, Mathf.Lerp(a.roll, b.roll, u) + e.z * .5f));
                cam.fieldOfView = Mathf.Lerp(a.fov, b.fov, u);
                // keeps the player out of the picture, but near enough that nothing nearby goes to sleep
                var pl = Player.I.transform;
                pl.position = new Vector3(p.x, -30, p.z);
            }
            else
            {
                float u = Span(povs, k => k.t, clock, out int i);
                Pov K(int k) => povs[Mathf.Clamp(k, 0, povs.Count - 1)];
                Pov z = K(i - 1), a = K(i), b = K(i + 1), y = K(i + 2);
                var pl = Player.I;
                var p = C(z.p, a.p, b.p, y.p, u);
                float yaw = a.yaw + Mathf.DeltaAngle(a.yaw, b.yaw) * Mathf.SmoothStep(0, 1, u);
                float pitch = Mathf.Lerp(a.pitch, b.pitch, Mathf.SmoothStep(0, 1, u));
                var e = N(1, .9f) * hand * 2;
                pl.transform.position = p;
                pl.yaw = yaw + e.y;
                pl.pitch = pitch + e.x;
                pl.transform.rotation = Quaternion.Euler(0, pl.yaw, 0);
                pl.cam.transform.localRotation = Quaternion.Euler(pl.pitch, 0, 0);
            }
        }

        void LateUpdate()
        {
            if (!on) return;
            var b = new Unity.Collections.NativeArray<float>(AudioRenderer.GetSampleCountForCaptureFrame() * 2, Unity.Collections.Allocator.Temp);
            AudioRenderer.Render(b);
            if (clock >= 0) wav.AddRange(b);
            b.Dispose();
            if (clock < 0) return;
            int k = tick++ % sub;
            if (k >= open) return;
            cam.Render();
            mat.SetFloat("_K", 1f / open);
            mat.SetFloat("_Dst", k == 0 ? 0 : 1);
            Graphics.Blit(rt, sum, mat, 0);
            if (k < open - 1) return;
            mat.SetFloat("_K", 1);
            mat.SetFloat("_Dst", 0);
            Graphics.Blit(sum, fin, mat, 0);
            if (hud) Graphics.Blit(ui, fin, mat, 1);
            var o = RenderTexture.active;
            RenderTexture.active = fin;
            back.ReadPixels(new Rect(0, 0, W, H), 0, 0);
            RenderTexture.active = o;
            var d = back.GetRawTextureData();
            ff.StandardInput.BaseStream.Write(d, 0, d.Length);
        }

        void Wav(string f)
        {
            using var w = new BinaryWriter(File.Create(f));
            int rate = AudioSettings.outputSampleRate, n = wav.Count * 2;
            w.Write("RIFF".ToCharArray());
            w.Write(36 + n);
            w.Write("WAVEfmt ".ToCharArray());
            w.Write(16);
            w.Write((short)1);
            w.Write((short)2);
            w.Write(rate);
            w.Write(rate * 4);
            w.Write((short)4);
            w.Write((short)16);
            w.Write("data".ToCharArray());
            w.Write(n);
            foreach (float v in wav) w.Write((short)(Mathf.Clamp(v, -1, 1) * 32767));
        }

        // ---- commands -------------------------------------------------------------------------------------------
        static Upgrade Up(string n) => (Upgrade)typeof(Upgrade).GetField(n).GetValue(null);
        static T Nearest<T>(Vector3 p) where T : Component =>
            FindObjectsByType<T>(FindObjectsSortMode.None).OrderBy(x => (x.transform.position - p).sqrMagnitude).FirstOrDefault();
        Vector3 Here => keys.Count > 0 && on ? look : Player.I.transform.position;

        IEnumerator Do(string[] a)
        {
            var g = Game.I;
            var h = Hands.I;
            switch (a[0])
            {
            case "wait":
                yield return new WaitForSeconds(F(a[1]));
                break;
            case "money":
                g.S.money = int.Parse(a[1]);
                g.Poke();
                break;
            case "give":
                g.S.up[Array.IndexOf(Upgrade.All, Up(a[1]))] = int.Parse(a[2]);
                g.Poke();
                break;
            case "buy":
                if (Game.InMenu) Menus.I.TryBuy(Up(a[1]));
                else g.Buy(Up(a[1]));
                break;
            case "stand":
                Player.I.Teleport(new Vector3(F(a[1]), 0, F(a[2])), F(a[3]));
                Player.I.pitch = F(a[4]);
                Player.I.cam.transform.localRotation = Quaternion.Euler(Player.I.pitch, 0, 0);
                break;
            case "pick":
            {
                var me = Player.I.transform.position;
                var near = Herd.I.Loose.Where(c => c && !c.Special && c.type != null && Slot.ByType.TryGetValue(c.type, out var s) && !s.Full)
                    .OrderBy(c => (c.transform.position - me).sqrMagnitude).Take(int.Parse(a[1])).ToList();
                for (int i = 0; i < near.Count; i++) h.Pick(near[i], i > 0);
                break;
            }
            case "pickt":
            {
                // a coo of this kind, by name, from the heap
                string want = string.Join(" ", a.Skip(1));
                var c = Herd.I.Loose.FirstOrDefault(x => x && !x.Special && x.type != null && x.type.name == want);
                if (c) h.Pick(c);
                else Debug.Log("HIGHLANDS film: no loose " + want);
                break;
            }
            case "empty":
                // whatever's in your arms goes back on the heap
                while (h.Groups.Count > 0)
                {
                    var c = h.Take(h.Groups[0]);
                    c.gameObject.SetActive(true);
                    Herd.I.Free(c, Herd.I.PileDrop(), UnityEngine.Random.rotation, Vector3.zero);
                }
                break;
            case "shelve":
                Shelve();
                break;
            case "shelveall":
                while (h.Count > 0)
                {
                    Shelve();
                    yield return new WaitForSeconds(F(a[1]));
                }
                break;
            case "throw":
                h.Throw(false);
                break;
            case "drop":
                h.Throw(true);
                break;
            case "ability":
            {
                int i = int.Parse(a[1]);
                g.S.up[Array.IndexOf(Upgrade.All, Upgrade.Abilities[i])] = Mathf.Max(1, g.Level(Upgrade.Abilities[i]));
                h.Ability(i);
                break;
            }
            case "fill":
            case "fillnear":
            {
                var at = a[0] == "fill" ? V(a, 1) : Here;
                int k = a[0] == "fill" ? 4 : 1;
                int n = int.Parse(a[k]);
                float gap = F(a[k + 1]);
                var slot = Slot.All.Where(s => !s.Full && Herd.I.Loose.Count(c => c && c.type == s.type && !c.Special) >= Mathf.Min(n, s.type.count - s.Filled))
                    .OrderBy(s => (s.Centre - at).sqrMagnitude).FirstOrDefault();
                if (!slot) break;
                var coos = Herd.I.Loose.Where(c => c && c.type == slot.type && !c.Special).Take(n).ToList();
                foreach (var c in coos)
                {
                    if (slot.Full) break;
                    slot.Take(c);
                    yield return new WaitForSeconds(gap);
                }
                break;
            }
            case "progress":
            {
                // sort this much of everything, in no time and without a fuss
                float f = F(a[1]);
                var all = Herd.I.Loose.Where(c => c && !c.Special).OrderBy(c => c.type.index).ToList();
                int n = Mathf.RoundToInt(all.Count * f);
                for (int i = 0; i < n; i++)
                {
                    var c = all[i];
                    if (Slot.ByType.TryGetValue(c.type, out var s) && !s.Full) s.Take(c);
                    if (i % 300 == 0) yield return null;
                }
                yield return new WaitForSeconds(2);
                Hud.I.ClearToasts();
                break;
            }
            case "spin":
            {
                HaggisPot.Force = Array.IndexOf(HaggisPot.Symbols, a[1]);
                g.S.money = Mathf.Max(g.S.money, 200);
                Nearest<HaggisPot>(Here).Use();
                break;
            }
            case "pipes":
                Nearest<Bagpipes>(Here)?.Light();
                break;
            case "bell":
                Nearest<GoldenBell>(Here)?.Use();
                break;
            case "say":
                Hud.I.Speech("Hamish", string.Join(" ", a.Skip(1)));
                FindFirstObjectByType<Hamish>()?.Talk(4);
                break;
            case "menu":
                if (a[1] == "upgrades") Menus.I.Upgrades();
                else Menus.I.Close();
                break;
            case "ending":
                Ending.I.Begin();
                break;
            case "click":
                In.Bot.fireDown = true;
                yield return null;
                In.Bot.fireDown = false;
                break;
            case "nod":
                FindFirstObjectByType<Hamish>()?.Talk(F(a[1]));
                break;
            case "where":
                foreach (var t in FindObjectsByType<Thing>(FindObjectsSortMode.None))
                    Debug.Log($"HIGHLANDS where {t.GetType().Name} {t.name} {t.transform.position}");
                foreach (var t in FindObjectsByType<Bagpipes>(FindObjectsSortMode.None)) Debug.Log($"HIGHLANDS where Bagpipes {t.transform.position}");
                Debug.Log($"HIGHLANDS where lorry {Shop.I.lorryDoor?.position} spawn {Shop.I.spawn?.position} tower {(Shop.I.towerTop ? Shop.I.towerTop.position : Vector3.zero)}");
                foreach (var s in Slot.All.Where((s, i) => i % 12 == 0 || s.type.Tower))
                    Debug.Log($"HIGHLANDS where slot {s.type.name} {s.Centre} tower={s.type.Tower} n={s.type.count}");
                break;
            case "clear":
                Hud.I.ClearToasts();
                Hud.I.HideSpeech();
                break;
            case "tut":
                Settings.Tutorial = a[1] == "on";
                g.S.tut = a[1] == "on" ? 0 : 99;
                if (a[1] == "on") Tutorial.I?.Begin();
                break;
            default:
                Debug.Log("HIGHLANDS film: no such command " + a[0]);
                break;
            }
        }
        static void Shelve()
        {
            var h = Hands.I;
            var gr = h.Current ?? h.Groups.FirstOrDefault();
            if (gr != null && gr.First && Slot.ByType.TryGetValue(gr.First.type, out var s) && !s.Full) h.Shelve(s);
        }
    }
}
