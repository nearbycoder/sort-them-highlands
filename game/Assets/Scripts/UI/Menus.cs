using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace Highlands
{
    /// <summary>The title screen, pause menu, settings, the MOO-VE UP machine and the achievements book.</summary>
    [DefaultExecutionOrder(60)]
    public class Menus : MonoBehaviour
    {
        public static Menus I;
        VisualElement layer, panel;
        public bool OnTitle { get; private set; }
        public bool Open => layer != null && !layer.ClassListContains("hide");
        Action back;
        readonly List<VisualElement> navs = new List<VisualElement>();
        int focus;

        void Start()
        {
            I = this;
            var root = Hud.I.Root;
            layer = root.El("fill hide", "menu");
            layer.pickingMode = PickingMode.Position;
            // We move focus ourselves (spatially, below). UI Toolkit's own pad/arrow navigation would move it a second
            // time on the same press and skip every other item, so swallow its navigation events.
            layer.RegisterCallback<NavigationMoveEvent>(e =>
                                                        {
                                                            e.StopImmediatePropagation();
                                                            layer.focusController?.IgnoreEvent(e);
                                                        }, TrickleDown.TrickleDown);
            layer.RegisterCallback<NavigationSubmitEvent>(e =>
                                                          {
                                                              e.StopImmediatePropagation();
                                                              layer.focusController?.IgnoreEvent(e);
                                                          }, TrickleDown.TrickleDown);
        }
        void Awake() => I = this;

        VisualElement Panel(string cls, string title)
        {
            layer.Clear();
            layer.Show(true);
            Game.InMenu = true;
            tabStep = null;
            Current = null;
            onPoint.Clear();
            panel = layer.El("panel " + cls);
            Screens.Fit(panel, cls.Contains("title"));
            var pp = panel;
            pp.schedule.Execute(() => pp.AddToClassList("in")).StartingIn(16);
            if (title != null) panel.El("ribbon").Text(title, "rt");
            UnityEngine.Cursor.lockState = CursorLockMode.None;
            UnityEngine.Cursor.visible = true;
            hadLock = false;
            return panel;
        }
        void Pause(bool on)
        {
            Game.Paused = on;
            Time.timeScale = on ? 0 : 1;
            AudioListener.pause = false;
        }
        public void Close()
        {
            layer.Clear();
            layer.Show(false);
            Game.InMenu = false;
            OnTitle = false;
            Pause(false);
            back = null;
            In.Hush();
            hadLock = false;   // a browser may only hand the mouse back on the next click
            if (Flow.I && Flow.I.Playing)
            {
                UnityEngine.Cursor.lockState = CursorLockMode.Locked;
                UnityEngine.Cursor.visible = false;
            }
        }

        // ---- title ---------------------------------------------------------------------
        public void Title()
        {
            OnTitle = true;
            var p = Panel("title", null);
            layer.AddToClassList("clear");
            p.Icon("logo", "logo");
            p.Text("A cosy sorting game", "tag");
            var col = p.El("buttons");
            if (Game.I.S.started)
                col.Button("Continue", "big", Begin);
            col.Button(Game.I.S.started ? "New Game" : "Start Sorting",
                       Game.I.S.started ? "" : "big", () =>
                       {
                           if (!Game.I.S.started)
                           {
                               Begin();
                               return;
                           }
                           Confirm("Start again? Your shop will be emptied.", Flow.I.NewGame, Title);
                       });
            col.Button("Settings", "", () => SettingsPanel(Title));
            col.Button("Achievements", "", () => Book(Title));
            if (!Application.isMobilePlatform && Application.platform != RuntimePlatform.WebGLPlayer)
                col.Button("Quit", "", Application.Quit);
            p.Text("v" + Application.version, "foot");
            Nav();
        }
        void Begin()
        {
            layer.RemoveFromClassList("clear");
            Flow.I.ToPlayerView();
            Flow.I.Play();
        }

        // ---- pause --------------------------------------------------------------------------
        public void PauseMenu()
        {
            Pause(true);
            if (Game.Web) Game.I.SaveNow();   // a paused tab is often a tab about to be closed
            var p = Panel("small", "Paused");
            var g = Game.I;
            var st = p.El("row stats3");
            void Stat(string icon, string v, string cap)
            {
                var c = st.El("statbox");
                c.Icon(icon);
                c.Text(v, "v");
                c.Text(cap, "c");
            }
            Stat("hud_coo", $"{Ui.N(g.SortedTotal)}/{Ui.N(g.ShelfTotal)}", "sorted");
            Stat("hud_shelf", $"{g.CatsDone}/{Catalogue.Cats.Length}", "categories");
            Stat("hud_bell", $"{g.BellsFound}/{Game.Bells}", "bells");
            Stat("ach_fame", $"{g.LegendsPlaced}/{Legends.Ids.Length}", "legends");
            int m = (int)g.S.time / 60;
            p.Text($"Time in the shop: {m / 60}h {m % 60:00}m", "sub center");
            var col = p.El("buttons");
            col.Button("Resume", "big", Close);
            col.Button("Settings", "", () => SettingsPanel(PauseMenu));
            col.Button("Achievements", "", () => Book(PauseMenu));
            col.Button("Respawn Coos", "", () =>
                       {
                           int n = Herd.I.RespawnStuck();
                           Close();
                           Hud.I.Note(n > 0 ? $"{n} stray coos went back on the heap."
                                            : "No coos were stuck. They're all where you can reach them.");
                       });
            col.Button("Save", "", () =>
                       {
                           Game.I.Save();
                           Close();
                       });
            col.Button("Quit to Title", "", Flow.I.ToTitle);
            back = Close;
            Nav();
        }

        void Confirm(string q, Action yes, Action no)
        {
            var p = Panel("small", "Are you sure?");
            p.Text(q, "sub center");
            var r = p.El("row buttons2");
            r.Button("Yes", "big", yes);
            r.Button("No", "", no);
            back = no;
            Nav();
        }

        // ---- settings -----------------------------------------------------------------------
        static int setTab = 0;
        Action<int> tabStep;
        readonly Dictionary<VisualElement, Action<int>> adjust = new Dictionary<VisualElement, Action<int>>();
        public void SettingsPanel(Action from) => SettingsPanel(from, setTab);
        public void SettingsPanel(Action from, int tab)
        {
            setTab = tab;
            adjust.Clear();
            var p = Panel("settings", "Settings");
            var tabs = p.El("row tabs");
            VisualElement openTab = null;
            string[] names = { "Sound", "Controls", "Graphics", "Display" };
            string[] icons = { "set_sound", "set_controls", "set_graphics", "set_display" };
            for (int i = 0; i < names.Length; i++)
            {
                int k = i;
                var t = tabs.El("tab row" + (i == tab ? " on" : ""));
                if (i == tab) openTab = t;
                if (Ui.Tex(icons[i])) t.Icon(icons[i], "ticon");
                t.Text(names[i], "tlab");
                t.Click(() =>
                        {
                            if (k == setTab) return;
                            Settings.Save();
                            SettingsPanel(from, k);
                            Sfx.Play("click", .4f);
                        });
            }
            var body = p.El("setbody");
            void Refresh() => SettingsPanel(from, setTab);
            tabStep = d =>
                      {
                          Settings.Save();
                          SettingsPanel(from, (setTab + d + names.Length) % names.Length);
                          Sfx.Play("click", .4f);
                      };
            VisualElement Row(string label, string note = null)
            {
                var r = body.El("setrow");
                var l = r.El("labs");
                l.Text(label, "lab");
                if (note != null) l.Text(note, "note");
                return r;
            }
            void SliderRow(string label, float min, float max, float v, Action<float> set, Func<float, string> fmt, string note = null, float step = 0)
            {
                var r = Row(label, note);
                var sl = new Slider(min, max) { value = v };
                sl.AddToClassList("slider");
                sl.focusable = false;
                r.Add(sl);
                var val = r.Text(fmt(v), "val");
                float Snap(float f) => step > 0 ? Mathf.Round(f / step) * step : f;
                sl.RegisterValueChangedCallback(ev =>
                                                {
                                                    float f = Snap(ev.newValue);
                                                    set(f);
                                                    val.text = fmt(f);
                                                    Settings.Apply();
                                                });
                r.AddToClassList("nav");
                r.focusable = false;
                adjust[r] = d => sl.value = Mathf.Clamp(sl.value + d * (step > 0 ? step : (max - min) / 20), min, max);
            }
            void Choice(string label, string[] opts, int v, Action<int> set, string note = null, bool rebuild = false)
            {
                var r = Row(label, note);
                var box = r.El("row choice");
                var bs = new List<Label>();
                int cur = v;
                void To(int k)
                {
                    cur = k;
                    set(k);
                    Settings.Apply();
                    for (int j = 0; j < bs.Count; j++) bs[j].EnableInClassList("on", j == k);
                    if (rebuild) Refresh();
                }
                for (int i = 0; i < opts.Length; i++)
                {
                    int k = i;
                    var x = box.Button(opts[i], "opt" + (i == v ? " on" : ""), () => To(k));
                    x.RemoveFromClassList("nav");
                    bs.Add(x);
                }
                r.AddToClassList("nav");
                r.focusable = false;
                r.userData = (Action)(() => To((cur + 1) % opts.Length));
                adjust[r] = d => To(Mathf.Clamp(cur + d, 0, opts.Length - 1));
            }
            string Pct(float f) => Mathf.RoundToInt(f * 100) + "%";
            string[] offOn = { "Off", "On" };
            switch (tab)
            {
                case 0:
                    SliderRow("Master volume", 0, 1, Settings.Master, f => Settings.Master = f, Pct);
                    SliderRow("Music", 0, 1, Settings.Music, f => Settings.Music = f, Pct);
                    SliderRow("Sound effects", 0, 1, Settings.Effects, f => Settings.Effects = f, Pct);
                    SliderRow("Hamish's voice", 0, 1, Settings.Voice, f => Settings.Voice = f, Pct);
                    break;
                case 1:
                    SliderRow("Look sensitivity", .2f, 3, Settings.Sens, f => Settings.Sens = f, f => f.ToString("0.0"), step: .1f);
                    Choice("Invert Y", offOn, Settings.InvertY ? 1 : 0, i => Settings.InvertY = i == 1);
                    Choice("Head bob", offOn, Settings.Bob ? 1 : 0, i => Settings.Bob = i == 1);
                    Choice("Tutorial", offOn, Settings.Tutorial ? 1 : 0, i => Settings.Tutorial = i == 1, "Lessons and a guiding light for your first coos");
                    break;
                case 2:
                {
                    int rec = Settings.Detect();
                    Choice("Quality preset", Settings.Presets, Settings.Quality, Settings.Preset,
                           "Shadows, soft shading, glow and anti-aliasing", true);
                    var rr = body.El("row recline");
                    rr.Text($"{"Best for this machine"}: <b>{Settings.Presets[rec]}</b>   ·   {SystemInfo.graphicsDeviceName}", "rec");
                    if (rec != Settings.Quality)
                        rr.Button("Use it", "small", () =>
                                  {
                                      Settings.Preset(rec);
                                      Settings.Apply();
                                      Refresh();
                                  });
                    SliderRow("Render scale", .5f, 1, Settings.RenderScale, f => Settings.RenderScale = f, Pct,
                              "Lower draws fewer pixels: faster, softer", .05f);
                    Choice("Auto resolution", offOn, Settings.AutoRes ? 1 : 0, i => Settings.AutoRes = i == 1,
                           "Drops the render scale when frames run late");
                    SliderRow("Coo detail", .5f, 2, Settings.Detail, f => Settings.Detail = f, Pct,
                              "How far coos keep their full fluff", .05f);
                    break;
                }
                default:
                {
                    if (!Application.isMobilePlatform && !Game.Web)
                    {
                        Choice("Window", new[] { "Windowed", "Fullscreen" }, Screen.fullScreen ? 1 : 0,
                               i =>
                               {
                                   Settings.Windowed = i == 0;
                                   Screen.fullScreenMode = i == 1 ? FullScreenMode.FullScreenWindow : FullScreenMode.Windowed;
                               });
                        var opts = new List<string>();
                        var picks = new List<Resolution>();
                        foreach (var rs in Screen.resolutions)
                        {
                            string s = $"{rs.width}×{rs.height}";
                            if (opts.Contains(s) || rs.height < 720) continue;
                            opts.Add(s);
                            picks.Add(rs);
                        }
                        int cur = picks.FindIndex(x => x.width == Screen.width && x.height == Screen.height);
                        if (opts.Count > 1)
                        {
                            var rw = Row("Resolution");
                            var box = rw.El("cycle");
                            int at = Mathf.Max(cur, 0);
                            Label val = null;
                            void Go(int d)
                            {
                                at = (at + d + picks.Count) % picks.Count;
                                val.text = opts[at];
                                Screen.SetResolution(picks[at].width, picks[at].height, Screen.fullScreenMode);
                            }
                            box.Button("‹", "cyc", () => Go(-1)).RemoveFromClassList("nav");
                            val = box.Text(opts[at], "cycval");
                            box.Button("›", "cyc", () => Go(1)).RemoveFromClassList("nav");
                            rw.AddToClassList("nav");
                            rw.focusable = false;
                            rw.userData = (Action)(() => Go(1));
                            adjust[rw] = Go;
                        }
                    }
                    if (!Game.Web)   // a browser draws in time with the screen whatever these say
                    {
                        Choice("Frame rate cap", Settings.CapNames, Settings.Cap, i => Settings.Cap = i);
                        Choice("V-Sync", offOn, Settings.VSync ? 1 : 0, i => Settings.VSync = i == 1, "Stops tearing; follows the screen's refresh");
                    }
                    SliderRow("Field of view", 50, 100, Settings.Fov, f => Settings.Fov = Mathf.Round(f), f => Mathf.Round(f) + "°", step: 1);
                    Choice("Text size", Settings.Sizes, Settings.UiSize, i => Settings.UiSize = i);
                    Choice("Show FPS", offOn, Settings.ShowFps ? 1 : 0, i => Settings.ShowFps = i == 1);
                    break;
                }
            }
            var bt = p.El("row buttons2");
            bt.Button("Privacy Policy", "", () => Application.OpenURL("https://nearbycoder.github.io/sort-them-highlands/privacy.html"));
            bt.Button("Done", "big", () =>
                      {
                          Settings.Save();
                          from();
                      });
            back = () =>
                   {
                       Settings.Save();
                       from();
                   };
            Nav(openTab);
        }

        public void Oatcakes()
        {
            Pause(true);
            var g = Game.I;
            var p = Panel("small", TreatCounter.Item);
            var buttons = p.El("buttons");
            if (g.HasOatcake)
                buttons.Text($"Oatcake enjoyed! You can now carry {g.Carry} coos.", "sub center");
            else
            {
                buttons.Text($"Permanently carry {TreatCounter.ExtraCarry} more coos. Your capacity goes from {g.Carry} to {g.Carry + TreatCounter.ExtraCarry}.", "sub center");
                buttons.Text($"One per shop. {TreatCounter.Price} coins. You have {Ui.N(g.S.money)}.", "sub center");
                if (g.S.money >= TreatCounter.Price)
                    buttons.Button($"Buy for {TreatCounter.Price} coins", "big", () =>
                    {
                        g.BuyOatcake();
                        Oatcakes();
                    });
            }
            buttons.Button("Back to sorting", "", Close);
            back = Close;
            Nav();
        }

        // ---- MOO-VE UP -----------------------------------------------------------------------
        Upgrade upSel;
        public void Upgrades()
        {
            Tutorial.I?.SawUpgrades();
            Pause(true);
            var p = Panel("wide upgrades", "MOO-VE UP");
            var g = Game.I;
            var top = p.El("hcard row moneyline");
            top.Icon(Ui.Tex("coin") ? "coin" : "hud_money");
            top.Text(Ui.N(g.S.money), "num");
            var shop = p.El("shop");
            var grid = shop.El("grid");
            var detail = shop.El("detail");
            if (upSel == null) upSel = Array.Find(Upgrade.All, u => g.Level(u) < u.Max && g.S.money >= u.cost[g.Level(u)]) ?? Upgrade.All[0];
            var cards = new Dictionary<Upgrade, VisualElement>();
            void Select(Upgrade u)
            {
                upSel = u;
                foreach (var kv in cards) kv.Value.EnableInClassList("sel", kv.Key == u);
                Detail(detail, u);
            }
            foreach (var u in Upgrade.All)
            {
                int l = g.Level(u);
                bool max = l >= u.Max;
                var card = grid.El("upcard" + (max ? " max" : ""));
                cards[u] = card;
                card.Icon(u.icon, "icon upicon");
                card.Text(u.name, "name");
                if (u.Max > 1)
                {
                    var pips = card.El("row pips");
                    for (int i = 0; i < u.Max; i++) pips.El("pip" + (i < l ? " on" : ""));
                }
                if (max) card.Text(u.Max == 1 ? "Owned" : "MAX", "chipdone");
                else
                {
                    var chip = card.El("row chipprice" + (g.S.money >= u.cost[l] ? "" : " poor"));
                    chip.Icon(Ui.Tex("coin") ? "coin" : "hud_money");
                    chip.Text(Ui.N(u.cost[l]));
                }
                var uu = u;
                card.Click(() =>
                           {
                               if (upSel == uu) TryBuy(uu);
                               else Select(uu);
                           });
                onPoint[card] = () => Select(uu);
            }
            Select(upSel);
            p.El("row buttons2").Button("Back to sorting", "", Close);
            back = Close;
            Nav();
        }
        public void TryBuy(Upgrade u)
        {
            if (Game.I.Buy(u))
            {
                Fx.Burst(Player.I.cam.transform.position + Player.I.cam.transform.forward, "star", 12, new Color(.3f, .9f, .8f));
                Upgrades();
            }
            else Sfx.Play("nope", .5f);
        }
        void Detail(VisualElement d, Upgrade u)
        {
            var g = Game.I;
            d.Clear();
            int l = g.Level(u);
            bool max = l >= u.Max;
            d.Icon(u.icon, "icon bigicon");
            d.Text(u.name, "dname");
            d.Text(In.Say(u.desc).Replace("<b>", "").Replace("</b>", ""), "ddesc");
            if (u.ability)
            {
                int ai = Array.IndexOf(Upgrade.Abilities, u);
                d.El("row dkeys").Keys($"[{ai + 1}]  {"to use"}  ·  {"recharges in"} {Mathf.RoundToInt(g.Cooldown(ai))}s", 32);
            }
            if (u.Max > 1)
            {
                var pips = d.El("row pips");
                for (int i = 0; i < u.Max; i++) pips.El("pip" + (i < l ? " on" : ""));
                d.Text($"{"Level"} {l} / {u.Max}", "lvl");
                if (u.value != null && u.value.Length > l)
                {
                    var v = d.El("row vals");
                    float bonus = u == Upgrade.Arms ? g.S.carryBonus : 0;
                    string F(float x) => (x + bonus).ToString(x % 1 == 0 ? "0" : "0.0");
                    v.Text(F(u.value[l]), "from");
                    if (!max)
                    {
                        v.Text("to", "arrow");
                        v.Text(F(u.value[l + 1]), "to");
                    }
                }
            }
            d.El("spacer");
            if (max) d.Text(u.Max == 1 ? "Owned" : "All done!", "chipdone");
            else
            {
                int c = u.cost[l];
                bool can = g.S.money >= c;
                var b = d.Button((can ? "Buy for " : "Needs ") + Ui.Money(c), can ? "big" : "poor", () => TryBuy(u));
            }
        }

        // ---- achievements --------------------------------------------------------------------------
        public void Book(Action from)
        {
            var p = Panel("wide", "Achievements");
            var grid = p.El("achgrid");
            foreach (var a in Ach.All)
            {
                bool got = Game.I.S.ach.Contains(a.id);
                var r = grid.El("achrow" + (got ? " got" : ""));
                r.Icon(a.icon, "icon achi");
                var c = r.El("grow");
                c.Text(a.name, "name");
                c.Text(a.desc, "sub");
            }
            p.El("row buttons2").Button("Back", "big", from);
            back = from;
            Nav();
        }

        // ---- the end ---------------------------------------------------------------------------------
        public void Credits(Action done)
        {
            var p = Panel("credits", null);
            layer.AddToClassList("clear");
            p.Icon("logo", "logo small");
            if (Ui.Tex("hamish_happy")) p.Icon("hamish_happy", "icon hamish");
            p.Text("Crofter of the Month", "headline");
            int m = (int)Game.I.S.time / 60;
            p.Text($"{Ui.N(Game.I.ShelfTotal)} {"coos sorted in"} {m / 60}h {m % 60:00}m", "sub center");
            p.Text("Made with love, wool and a wee bit of tartan.", "sub center");
            var col = p.El("buttons");
            col.Button("Keep sorting", "big", () =>
                       {
                           layer.RemoveFromClassList("clear");
                           Close();
                           done?.Invoke();
                       });
            back = null;
            Nav();
        }

        // ---- keyboard and pad -----------------------------------------------------------------------
        /// <summary>The highlighted menu item: what the pad's A button presses. Mouse hover moves it too.</summary>
        public VisualElement Current { get; private set; }
        readonly Dictionary<VisualElement, Action> onPoint = new Dictionary<VisualElement, Action>();
        public void Point(VisualElement e)
        {
            // an option inside a settings row highlights the row it belongs to
            while (e != null && !e.ClassListContains("nav") && e.parent != null && e.parent != layer) e = e.parent;
            if (e != null && !e.ClassListContains("nav")) return;
            if (Current == e) return;
            Current?.RemoveFromClassList("pf");
            Current = e;
            if (e == null) return;
            e.AddToClassList("pf");
            if (onPoint.TryGetValue(e, out var a)) a();
        }
        /// <summary>Every element the pad can land on right now, in screen order.</summary>
        List<VisualElement> Navs()
        {
            navs.Clear();
            layer.Query(className: "nav").ForEach(e =>
                                                  {
                                                      var r = e.worldBound;
                                                      if (e.enabledInHierarchy && e.visible && r.width > 1 && r.height > 1 && !float.IsNaN(r.x) &&
                                                          e.resolvedStyle.display != DisplayStyle.None && !Hidden(e))
                                                          navs.Add(e);
                                                  });
            return navs;
        }
        static bool Hidden(VisualElement e)
        {
            for (var p = e; p != null; p = p.parent)
                if (p.ClassListContains("hide") || p.resolvedStyle.display == DisplayStyle.None) return true;
            return false;
        }
        void Nav(VisualElement first = null)
        {
            // layout isn't done on the frame a panel is built, so pick the first element a moment later
            layer.schedule.Execute(() =>
                                   {
                                       var l = Navs();
                                       if (l.Count == 0) return;
                                       var f = first != null && l.Contains(first) ? first : l[0];
                                       focus = l.IndexOf(f);
                                       Point(f);
                                   }).StartingIn(30);
        }
        /// <summary>The nearest element in the pressed direction; wraps round to the far side when there is none.</summary>
        VisualElement Step(VisualElement from, Vector2Int d)
        {
            var l = Navs();
            if (l.Count == 0) return null;
            if (from == null || !l.Contains(from)) return l[0];
            var dir = new Vector2(d.x, -d.y);   // screen y grows downwards
            var c = from.worldBound.center;
            VisualElement best = null;
            float bestS = float.MaxValue;
            foreach (var e in l)
            {
                if (e == from) continue;
                var v = e.worldBound.center - c;
                float along = Vector2.Dot(v, dir);
                if (along < 4) continue;
                float side = Mathf.Abs(dir.x != 0 ? v.y : v.x);
                // stay in the same row or column where possible
                float score = along + side * 2.5f;
                if (score < bestS)
                {
                    bestS = score;
                    best = e;
                }
            }
            if (best != null) return best;
            // nothing that way: wrap to the element furthest the other way, nearest in line
            foreach (var e in l)
            {
                var v = e.worldBound.center - c;
                float along = -Vector2.Dot(v, dir);
                float side = Mathf.Abs(dir.x != 0 ? v.y : v.x);
                float score = -along + side * 2.5f;
                if (e != from && along > 4 && score < bestS)
                {
                    bestS = score;
                    best = e;
                }
            }
            return best ?? from;
        }
        void Update()
        {
            if (!Flow.I) return;
            if (Open)
            {
                if (In.BackDown && back != null)
                {
                    back();
                    return;
                }
                if (In.TabStep != 0 && tabStep != null)
                {
                    tabStep(In.TabStep);
                    return;
                }
                var n = In.Nav;
                var fe = Current != null && Current.panel != null ? Current : null;
                if (n.x != 0 && fe != null && adjust.TryGetValue(fe, out var adj))
                {
                    adj(n.x);
                    Sfx.Play("hover", .2f);
                }
                else if (n != Vector2Int.zero)
                {
                    var to = Step(fe, n);
                    if (to != null && to != fe)
                    {
                        Point(to);
                        Sfx.Play("hover", .2f);
                    }
                }
                if (In.Submit)
                {
                    var f = Current;
                    if (f != null && f.panel != null && f.ClassListContains("nav")) (f.userData as Action)?.Invoke();
                    else if (Navs().Count > 0) Point(navs[0]);
                }
                return;
            }
            if (!Flow.I.Playing || Ending.Running) return;
            // A browser gives the mouse back on Escape without passing the key on, so losing it pauses the game there.
            bool locked = UnityEngine.Cursor.lockState == CursorLockMode.Locked;
            if (Game.Web && hadLock && !locked && !Game.Testing)
            {
                hadLock = false;
                PauseMenu();
                return;
            }
            hadLock = locked;
            if (In.EscDown) PauseMenu();
            else if (In.TabDown) Upgrades();
            // clicking back into the window takes the mouse again
            if (UnityEngine.Cursor.lockState != CursorLockMode.Locked && Application.isFocused && !Game.Testing &&
                UnityEngine.InputSystem.Mouse.current != null && UnityEngine.InputSystem.Mouse.current.leftButton.wasPressedThisFrame)
            {
                UnityEngine.Cursor.lockState = CursorLockMode.Locked;
                UnityEngine.Cursor.visible = false;
                In.Hush();
            }
        }
        bool hadLock;
        void OnApplicationFocus(bool f)
        {
            if (!f && Flow.I && Flow.I.Playing && !Open && !Game.Testing && !Application.isEditor) PauseMenu();
        }
    }
}
