using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace Highlands
{
    /// <summary>Everything drawn over the shop while playing. Small, glanceable pieces: numbers with icons, a hotbar, key glyphs.</summary>
    [DefaultExecutionOrder(50)]
    public class Hud : MonoBehaviour
    {
        public static Hud I;
        public VisualElement Root { get; private set; }
        VisualElement hud, hotbar, armsPill, aim, aimBar, aimFill, aimIcon, promptRow, toasts, bigBox, speech, speechFace, achBox, achIcon, fade, flash, cross,
                      goal, goalIcon, goalFill, hints, warnBox, noteBox, sortedFill;
        Label fpsText;
        float fpsT;
        Label sorted, sortedOf, shelves, bells, money, armsText, selName, aimName, aimCount, warn, note, bigT, bigS, speechWho, speechLine, achT, achS, saved, gain,
              goalText;
        readonly VisualElement[] abBox = new VisualElement[3], abFill = new VisualElement[3], abLock = new VisualElement[3];
        readonly Label[] abTime = new Label[3];
        bool dirty = true;
        int lastPad = -1;
        string typeText;
        float typeStart, typeDur;
        float bigUntil, speechUntil, achUntil, savedUntil, noteUntil, gainUntil, hintsUntil, selUntil, flashA;
        int lastMoney = -1, gainSum, lastSel = -1;
        string lastPrompt, lastHints;
        readonly Queue<(string, string, Texture2D)> toastQ = new Queue<(string, string, Texture2D)>();
        readonly Queue<Ach> achQ = new Queue<Ach>();
        readonly List<(VisualElement e, float until)> live = new List<(VisualElement, float)>();
        float shake;

        void Awake()
        {
            I = this;
            Root = GetComponent<UIDocument>().rootVisualElement;
            Root.AddToClassList("root");
            Root.pickingMode = PickingMode.Ignore;
            hud = Root.El("fill", "hud");
            hud.El("fill vignette");

            // top left: how far along the shop is
            var prog = hud.El("hcard", "progress");
            var pr = prog.El("row");
            pr.El("badge").Icon("hud_coo", "icon");
            var pc = pr.El("grow");
            var nums = pc.El("row baseline");
            sorted = nums.Text("", "num");
            sortedOf = nums.Text("", "of");
            sortedFill = pc.El("bar").El("fillbar");
            var chips = hud.El("row", "chips");
            Label Chip(string icon)
            {
                var c = chips.El("hcard chip row");
                c.Icon(icon);
                return c.Text("", "cnum");
            }
            shelves = Chip("hud_shelf");
            bells = Chip("hud_bell");

            // top middle: what to aim for next
            goal = hud.El("pill row hide", "goal");
            goalIcon = goal.El("icon");
            var gcol = goal.El();
            goalText = gcol.Text("", "gt");
            goalFill = gcol.El("bar thin").El("fillbar");

            // top right: money
            var mc = hud.El("hcard row", "money");
            mc.Icon(Ui.Tex("coin") ? "coin" : "hud_money");
            money = mc.Text("", "num");
            gain = hud.Text("", "hide", "gain");

            // bottom left: abilities
            var ab = hud.El("row", "abilities");
            for (int i = 0; i < 3; i++)
            {
                var b = abBox[i] = ab.El("ability");
                var face = b.El("face");
                face.Icon(Upgrade.Abilities[i].icon, "icon abi");
                abFill[i] = face.El("cool");
                abTime[i] = face.Text("", "time");
                abLock[i] = b.Icon("icon_lock", "lock");
                b.El("keypos").Key((i + 1).ToString(), 40);
            }

            // bottom middle: the hotbar of whatever's in your arms
            var bottom = hud.El(null, "bottom");
            // key hints sit in the same stack, above the name, so they never cover what you're holding
            hints = bottom.El("row hide", "hints");
            selName = bottom.Text("", "selname hide");
            armsPill = bottom.El("pill dark row", "arms");
            armsPill.Icon(Ui.Tex("arms") ? "arms" : "up_arms");
            armsText = armsPill.Text("", "cnum");
            hotbar = bottom.El("row", "hotbar");

            // centre
            cross = hud.El(null, "cross");
            fpsText = Root.Text("", "fps", "fps");
            fpsText.pickingMode = PickingMode.Ignore;
            aim = hud.El("pill row hide", "aim");
            aimIcon = aim.El("icon aimicon");
            var ac = aim.El();
            var arow = ac.El("row");
            aimName = arow.Text("", "name");
            aimCount = arow.Text("", "count");
            aimBar = ac.El("bar thin");
            aimFill = aimBar.El("fillbar");
            promptRow = hud.El("row hide", "prompt");
            warnBox = hud.El("pill warn row hide", "warn");
            warn = warnBox.Text("", "wt");
            noteBox = hud.El("pill dark row hide", "note");
            note = noteBox.Text("", "wt");

            toasts = hud.El(null, "toasts");
            bigBox = hud.El("hide", "big");
            bigT = bigBox.Text("", "t");
            bigS = bigBox.Text("", "s");

            speech = hud.El("row hide", "speech");
            speechFace = speech.El("face");
            speechFace.Icon(Ui.Tex("hamish") ? "hamish" : "hud_coo", "icon");
            var bubble = speech.El("bubble grow");
            speechWho = bubble.Text("", "who");
            speechLine = bubble.Text("", "line");

            achBox = hud.El("row hide", "ach");
            var ring = achBox.El("achring");
            achIcon = ring.El("icon achicon");
            var acol = achBox.El();
            acol.Text("Achievement!", "cap");
            achT = acol.Text("", "name");
            achS = acol.Text("", "sub");
            saved = hud.Text("Saved", "hide", "saved");
            flash = Root.El("fill", "flash");
            fade = Root.El("fill", "fade");
        }
        void Start()
        {
            if (!GetComponent<Tutorial>()) gameObject.AddComponent<Tutorial>();
            Game.I.Changed += Dirty;
            Game.I.Unlocked += id =>
                               {
                                   var a = Ach.Find(id);
                                   if (a != null) achQ.Enqueue(a);
                               };
        }
        public void Dirty() => dirty = true;
        /// <summary>The in-game layer, for other pieces of HUD (the tutorial's card).</summary>
        public VisualElement Layer => hud;
        /// <summary>The hotbar slot for the i-th group in your arms, for tapping.</summary>
        public VisualElement Slot(int i) => hotbar != null && i < hotbar.childCount ? hotbar[i] : null;
        public VisualElement Ability(int i) => abBox[i];
        public bool Talking => speech.ClassListContains("in");
        public void ShowHud(bool on) => hud.Show(on);

        public void Toast(string title, string sub, Texture2D icon) => toastQ.Enqueue((title, sub, icon));
        /// <summary>Drops every toast waiting or showing (for filming after a big instant sort).</summary>
        public void ClearToasts()
        {
            toastQ.Clear();
            toasts.Clear();
        }
        public void Big(string t, string s)
        {
            bigT.text = t;
            bigS.text = s;
            bigBox.Show(true);
            bigBox.RemoveFromClassList("in");
            bigBox.schedule.Execute(() => bigBox.AddToClassList("in")).StartingIn(20);
            bigUntil = Time.unscaledTime + 3.6f;
        }
        public void Note(string s)
        {
            note.text = In.Say(s);
            noteBox.Show(true);
            noteUntil = Time.unscaledTime + 3;
        }
        /// <summary>Shows the line in a bubble and, if it was recorded, says it. Returns the recording's length (0 if none).</summary>
        public float Speech(string who, string line, float t = 5)
        {
            float said = who == "Hamish" ? Sfx.Voice(line) : 0;
            if (said > 0) t = Mathf.Max(t, said + .8f);
            speechWho.text = who;
            // a recorded line types out as he says it; the rest of the words are there already, just invisible,
            // so the bubble is its full size from the start
            typeText = said > 0 ? line : null;
            typeStart = Time.unscaledTime;
            typeDur = said * .88f;
            speechLine.text = said > 0 ? "<alpha=#00>" + line : line;
            if (speech.ClassListContains("hide") || !speech.ClassListContains("in"))
            {
                speech.Show(true);
                speech.RemoveFromClassList("in");
                speech.schedule.Execute(() => speech.AddToClassList("in")).StartingIn(20);
            }
            speechUntil = Time.unscaledTime + t;
            return said;
        }
        public void HideSpeech()
        {
            speechUntil = Mathf.Min(speechUntil, Time.unscaledTime + .01f);
            typeText = null;
            Sfx.Hush();
        }
        /// <summary>A row of key hints, e.g. "[LMB] Pick up | [RMB] Throw".</summary>
        public void Hints(string s, float t = 8)
        {
            lastHints = s;
            BuildHints();
            hints.Show(true);
            hintsUntil = Time.unscaledTime + t;
        }
        void BuildHints()
        {
            hints.Clear();
            if (lastHints == null) return;
            foreach (var part in lastHints.Split('|'))
                hints.El("pill dark row hint").Keys(part.Trim(), 36);
        }
        public void Saved()
        {
            saved.Show(true);
            savedUntil = Time.unscaledTime + 1.5f;
        }
        public void Shake(float a) => shake = Mathf.Max(shake, a);
        public void Flash(float a) => flashA = a;
        public void Fade(float a) => fade.style.opacity = a;

        void Refresh()
        {
            dirty = false;
            var g = Game.I;
            sorted.text = Ui.N(g.SortedTotal);
            sortedOf.text = "/ " + Ui.N(g.ShelfTotal);
            sortedFill.style.width = Length.Percent(100f * g.SortedTotal / Mathf.Max(1, g.ShelfTotal));
            shelves.text = $"{g.TypesDone}<size=70%><color=#ffffffaa>/{g.ShelfTypes}</color></size>";
            bells.text = $"{g.BellsFound}<size=70%><color=#ffffffaa>/{Game.Bells}</color></size>";
            money.text = Ui.N(g.S.money);
            if (lastMoney >= 0 && g.S.money > lastMoney)
            {
                // the moment something becomes affordable, say so (the tutorial has its own card for the first time)
                int cheap = Upgrade.Cheapest(g);
                if (cheap > 0 && lastMoney < cheap && g.S.money >= cheap && !(Tutorial.I && Tutorial.I.Active))
                    Hints("[TAB] Upgrade ready at the MOO-VE UP machine", 5);
                gainSum = (Time.unscaledTime < gainUntil ? gainSum : 0) + g.S.money - lastMoney;
                gain.text = "+" + Ui.N(gainSum);
                gain.Show(true);
                gain.RemoveFromClassList("pop");
                gain.schedule.Execute(() => gain.AddToClassList("pop")).StartingIn(10);
                gainUntil = Time.unscaledTime + 1.4f;
            }
            lastMoney = g.S.money;

            // the next category to finish: the one closest to done
            CatData best = null;
            float bf = -1;
            int bn = 0;
            foreach (var c in Catalogue.Cats)
            {
                int n = 0;
                foreach (var t in c.types) n += g.Shelved[t.index];
                float f = n / (float)Mathf.Max(1, c.Total);
                if (f < 1 && f > bf && n > 0)
                {
                    bf = f;
                    best = c;
                    bn = n;
                }
            }
            goal.Show(best != null);
            if (best != null)
            {
                goalText.text = $"{best.name}  <color=#9a7a56>{bn}/{best.Total}</color>";
                goalIcon.style.backgroundImage = Catalogue.Icon(best.types[0]);
                goalFill.style.width = Length.Percent(bf * 100);
            }

            var h = Hands.I;
            if (!h) return;
            armsText.text = $"{h.Count}<size=70%><color=#ffffffaa> / {g.Carry}</color></size>";
            armsPill.EnableInClassList("full", h.Full);
            hotbar.Clear();
            hotbar.EnableInClassList("many", h.Groups.Count > 9);
            for (int i = 0; i < h.Groups.Count; i++)
            {
                var gr = h.Groups[i];
                var slot = hotbar.El("slot" + (i == h.Selected ? " sel" : ""));
                var first = gr.First;
                var tex = first.type != null && !first.Special ? Catalogue.Icon(first.type) : null;
                if (tex) slot.Pic(tex, "icon");
                else slot.Icon(first.legend >= 0 ? "ach_fame" : "hud_coo", "icon");
                if (gr.coos.Count > 1) slot.Text(gr.coos.Count.ToString(), "badge");
            }
            if (h.Selected != lastSel && h.Groups.Count > 0 && h.Selected >= 0 && h.Selected < h.Groups.Count)
            {
                selName.text = h.Groups[h.Selected].Name;
                selUntil = Time.unscaledTime + 1.6f;
            }
            lastSel = h.Groups.Count > 0 ? h.Selected : -1;
        }

        void Update()
        {
            if (!Game.I) return;
            if (In.Device != lastPad)
            {
                lastPad = In.Device;
                Root.EnableInClassList("touch", In.Touch);
                lastPrompt = "";
                BuildHints();
                for (int i = 0; i < 3; i++)
                {
                    var kp = abBox[i].Q(className: "keypos");
                    kp.Clear();
                    kp.Key((i + 1).ToString(), 40);
                }
            }
            if (dirty) Refresh();
            float now = Time.unscaledTime;
            fpsText.Show(Settings.ShowFps);
            if (Settings.ShowFps && now > fpsT)
            {
                fpsT = now + .25f;
                fpsText.text = $"{Pace.Fps:0} fps  ·  {Pace.Scale * 100:0}%" + (Pace.GpuMs > 0 ? $"  ·  GPU {Pace.GpuMs:0.0} ms" : "");
            }
            var h = Hands.I;
            bool playing = h && Herd.I && Herd.I.Ready && !Game.InMenu;
            hud.Show(playing || speechUntil > now);
            hud.EnableInClassList("cine", Ending.Running && Player.I && Player.I.Frozen);
            hud.EnableInClassList("talking", speech.ClassListContains("in"));
            if (typeText != null)
            {
                float k = Mathf.Clamp01((now - typeStart) / Mathf.Max(.1f, typeDur));
                int n = Mathf.RoundToInt(k * typeText.Length);
                speechLine.text = n >= typeText.Length ? typeText : typeText.Substring(0, n) + "<alpha=#00>" + typeText.Substring(n);
                if (n >= typeText.Length) typeText = null;
            }
            if (!playing) return;

            // what's under the crosshair
            string name = null, count = null, pr = null;
            float frac = -1;
            Texture2D icon = null;
            if (h.AimSlot)
            {
                var s = h.AimSlot;
                name = s.type.name;
                count = s.Full ? "✔" : $"{s.Filled}/{s.type.count}";
                frac = s.Filled / (float)s.type.count;
                icon = Catalogue.Icon(s.type);
                bool fits = h.Groups.Exists(gr => s.Accepts(gr.First));
                if (fits) pr = "[LMB] Shelve";
            }
            else if (h.AimCoo)
            {
                name = h.AimCoo.Name;
                if (h.AimCoo.type != null && !h.AimCoo.Special) icon = Catalogue.Icon(h.AimCoo.type);
                else count = h.AimCoo.legend >= 0 ? "★" : "";
                if (!h.Full) pr = "[LMB] Pick up";
            }
            else if (h.AimPipes) pr = "[LMB] Grab the bagpipes";
            else if (h.AimThing) pr = h.AimThing.Prompt;
            aim.Show(name != null);
            if (name != null)
            {
                aimName.text = name;
                aimCount.text = count ?? "";
                aimCount.Show(!string.IsNullOrEmpty(count));
                aimBar.Show(frac >= 0);
                if (frac >= 0) aimFill.style.width = Length.Percent(frac * 100);
                aimIcon.style.backgroundImage = icon;
                aimIcon.Show(icon);
                aim.EnableInClassList("done", h.AimSlot && h.AimSlot.Full);
            }
            if (Ending.Running && Player.I.Frozen) pr = null;   // nothing to click during the speech
            promptRow.Show(pr != null);
            if (pr != lastPrompt)
            {
                lastPrompt = pr;
                if (pr != null) promptRow.Keys(pr, 40);
            }
            cross.EnableInClassList("on", name != null || pr != null);
            warnBox.Show(h.Warn != null);
            if (h.Warn != null) warn.text = In.Say(h.Warn);

            // abilities
            for (int i = 0; i < 3; i++)
            {
                bool un = h.Unlocked(i);
                abLock[i].Show(!un);
                abBox[i].EnableInClassList("locked", !un);
                float cd = h.Cool(i), full = Game.I.Cooldown(i);
                abFill[i].style.height = Length.Percent(un ? 100 * cd / full : 0);
                abTime[i].text = un && cd > 0 ? Mathf.CeilToInt(cd).ToString() : "";
                abBox[i].EnableInClassList("ready", un && cd <= 0);
                abBox[i].EnableInClassList("active", Time.time < h.activeUntil[i]);
            }

            // pop-ups
            if (bigUntil > 0 && now > bigUntil)
            {
                bigBox.RemoveFromClassList("in");
                bigUntil = 0;
                bigBox.schedule.Execute(() => bigBox.Show(false)).StartingIn(400);
            }
            if (speechUntil > 0 && now > speechUntil)
            {
                speechUntil = 0;
                speech.RemoveFromClassList("in");
                speech.schedule.Execute(() =>
                                        {
                                            if (speechUntil <= 0) speech.Show(false);
                                        }).StartingIn(300);
            }
            hints.Show(now < hintsUntil && speechUntil <= now);
            saved.Show(now < savedUntil);
            noteBox.Show(now < noteUntil);
            gain.Show(now < gainUntil);
            selName.Show(now < selUntil && h.Count > 0);
            if (toastQ.Count > 0 && toasts.childCount < 3)
            {
                var (t, s, ic) = toastQ.Dequeue();
                var e = toasts.El("toast row");
                if (ic) e.Pic(ic, "icon");
                var c = e.El("grow");
                c.Text(t, "name");
                if (!string.IsNullOrEmpty(s)) c.Text(s, "sub");
                e.schedule.Execute(() => e.AddToClassList("in")).StartingIn(20);
                live.Add((e, now + 3.2f));
            }
            for (int i = live.Count - 1; i >= 0; i--)
                if (now > live[i].until)
                {
                    var e = live[i].e;
                    e.RemoveFromClassList("in");
                    e.schedule.Execute(() => e.RemoveFromHierarchy()).StartingIn(350);
                    live.RemoveAt(i);
                }
            if (achUntil < now && achQ.Count > 0)
            {
                var a = achQ.Dequeue();
                achT.text = a.name;
                achS.text = a.desc;
                achIcon.style.backgroundImage = Ui.Tex(a.icon);
                achBox.Show(true);
                achBox.schedule.Execute(() => achBox.AddToClassList("in")).StartingIn(20);
                achUntil = now + 4.5f;
                Sfx.Play("ach", .8f);
            }
            else if (achUntil > 0 && achUntil < now + .4f) achBox.RemoveFromClassList("in");
            flashA = Mathf.MoveTowards(flashA, 0, Time.unscaledDeltaTime * 2);
            flash.style.opacity = flashA;
            shake = Mathf.MoveTowards(shake, 0, Time.deltaTime * 2);
            if (shake > 0 && Player.I) Player.I.cam.transform.localPosition += Random.insideUnitSphere * shake * .08f;
        }
    }
}
