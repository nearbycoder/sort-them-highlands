using UnityEngine;
using UnityEngine.UIElements;

namespace Highlands
{
    /// <summary>
    /// The first few minutes: a coach card that teaches one thing at a time, and a golden beam that leads you
    /// to the shelf for whatever's in your arms until you've shelved the first few coos yourself.
    /// </summary>
    public class Tutorial : MonoBehaviour
    {
        public static Tutorial I;
        /// <summary>How many coos the beam leads you to before you're on your own.</summary>
        public const int Guided = 8;
        const int Done = 99;

        enum Step { Pick, Find, Shelve, Carry, Throw, Save, Upgrades }
        static readonly string[] Titles = { "Pick up a coo", "Find its shelf", "Shelve it", "Carry a few", "Wrong coo?", "Save up", "Spend your money" };

        VisualElement card, dots, keyRow, fill;
        Label title, body, count;
        Step shown = (Step)(-1);
        bool running;
        int lastPad = -1;
        float briefT;
        float sparkT, stepT;
        int startThrown, startSorted, shownMoney = -1;

        void Awake() => I = this;
        void OnDestroy()
        {
            Fx.Guide = null;
            if (I == this) I = null;
        }

        void Start()
        {
            var layer = Hud.I.Layer;
            card = layer.El("hcard hide", "coach");
            var head = card.El("row chead");
            head.Text("TUTORIAL", "ctag");
            dots = head.El("row cdots");
            for (int i = 0; i < Titles.Length; i++) dots.El("cdot");
            title = card.Text("", "ctitle");
            keyRow = card.El("row ckeys");
            body = card.Text("", "cbody");
            var prog = card.El("row cprog");
            var bar = prog.El("bar thin grow");
            fill = bar.El("fillbar");
            count = prog.Text("", "ccount");
        }

        /// <summary>Called once Hamish has said hello on a new game.</summary>
        public void Begin()
        {
            var s = Game.I.S;
            // a save from before the tutorial existed, already well under way: no lessons
            if (s.tut == 0 && Game.I.SortedTotal >= Guided) s.tut = Done;
            if (s.tut >= Done || !Settings.Tutorial) return;
            running = true;
            startThrown = s.thrown;
            startSorted = Game.I.SortedTotal - s.tutSorted;
            stepT = Time.time;
        }

        /// <summary>Hamish's welcome is skipped on a loaded game, so pick up where the lessons left off.</summary>
        public void Resume()
        {
            var s = Game.I.S;
            if (s.started && s.tut > 0 && s.tut < Done) Begin();
        }

        public bool Active => running && Settings.Tutorial;

        /// <summary>Opening the MOO-VE UP machine is the last lesson.</summary>
        public void SawUpgrades()
        {
            if (running && (Step)Game.I.S.tut == Step.Upgrades) Finish();
        }

        void Finish()
        {
            running = false;
            Game.I.S.tut = Done;
            Fx.Guide = null;
            Hide();
            Sfx.Play("ach", .6f);
            Hud.I.Toast("Tutorial complete", "You've got the hang of it. Hamish's shop is all yours.", Ui.Tex("hud_coo"));
        }

        void Hide()
        {
            if (!card.ClassListContains("in")) return;
            card.RemoveFromClassList("in");
            card.schedule.Execute(() =>
                                  {
                                      if (!card.ClassListContains("in")) card.Show(false);
                                  }).StartingIn(300);
        }

        void Update()
        {
            var h = Hands.I;
            if (!running || !Settings.Tutorial || !h || !Herd.I || !Herd.I.Ready || Game.InMenu || Ending.Running)
            {
                Fx.Guide = null;
                if (card != null && (!running || !Settings.Tutorial)) Hide();
                return;
            }
            var g = Game.I;
            var s = g.S;
            int sorted = g.SortedTotal - startSorted;
            s.tutSorted = sorted;

            // ---- which lesson ---------------------------------------------------------------------------
            var step = (Step)s.tut;
            if (step <= Step.Shelve)
            {
                if (sorted >= 3) step = Step.Carry;
                else if (h.Count == 0) step = Step.Pick;
                else step = h.AimSlot && h.Groups.Exists(gr => h.AimSlot.Accepts(gr.First)) ? Step.Shelve : Step.Find;
            }
            else if (step == Step.Carry && (sorted >= 6 || h.Groups.Count >= 2 && sorted >= 4)) step = Step.Throw;
            else if (step == Step.Throw && (s.thrown > startThrown || sorted >= Guided)) step = Step.Save;
            // only send you shopping once there's something you can actually buy
            if (step == Step.Save && s.money >= Upgrade.Cheapest(g)) step = Step.Upgrades;
            if (step != (Step)s.tut)
            {
                if (step > Step.Shelve) Sfx.Play("tick", .5f);
                s.tut = (int)step;
                stepT = Time.time;
            }
            // nobody has to buy anything: the last card bows out on its own after a while
            if (step == Step.Upgrades && Time.time - stepT > 45)
            {
                Finish();
                return;
            }

            // ---- where to go ----------------------------------------------------------------------------
            Fx.Guide = null;
            if (sorted < Guided)
            {
                if (h.Count > 0)
                {
                    var target = Target(h);
                    if (target)
                    {
                        Fx.Guide = target.Beacon;
                        target.Sense(.5f);
                        if (Time.time > sparkT)
                        {
                            // and a twinkle on the very spot
                            sparkT = Time.time + 1.2f;
                            Fx.Burst(target.Centre + Vector3.up * .1f, "star", 4, new Color(1, .86f, .35f));
                        }
                    }
                }
                else if (Time.time > sparkT)
                {
                    // a twinkle over the nearest coo you could pick up
                    sparkT = Time.time + 1.1f;
                    var c = Nearest();
                    if (c) Fx.Burst(c.transform.position + Vector3.up * .35f, "star", 5, new Color(1, .86f, .35f));
                }
            }

            // ---- the card -------------------------------------------------------------------------------
            bool talking = Hud.I.Talking;
            if (talking) Hide();
            else if (!card.ClassListContains("in"))
            {
                card.Show(true);
                card.schedule.Execute(() => card.AddToClassList("in")).StartingIn(20);
            }
            // on a phone the card shrinks to its title once you've had a while to read it, to keep the shop in view
            card.EnableInClassList("brief", Screens.Phone && Time.time - briefT > 9 && !card.ClassListContains("bump"));
            if (step != shown || In.Device != lastPad)
            {
                if (step != shown) briefT = Time.time;
                if (step != shown && shown >= 0) card.AddToClassList("bump");
                card.schedule.Execute(() => card.RemoveFromClassList("bump")).StartingIn(180);
                shown = step;
                lastPad = In.Device;
                title.text = Titles[(int)step];
                var (keys, words) = Text(step, g);
                keyRow.Keys(keys, 40, "ckt");
                body.text = words;
                for (int i = 0; i < dots.childCount; i++)
                {
                    int lesson = Mathf.Min(i, Titles.Length - 1);
                    dots[i].EnableInClassList("on", lesson == (int)step);
                    dots[i].EnableInClassList("past", lesson < (int)step);
                }
            }
            int led = Mathf.Min(sorted, Guided);
            if (step == Step.Save)
            {
                int want = Upgrade.Cheapest(g);
                fill.style.width = Length.Percent(100f * Mathf.Min(s.money, want) / Mathf.Max(1, want));
                count.text = $"${s.money} / ${want}";
                if (s.money != shownMoney)
                {
                    shownMoney = s.money;
                    body.text = Text(step, g).words;
                }
            }
            else
            {
                fill.style.width = Length.Percent(100f * led / Guided);
                count.text = sorted < Guided ? $"Guided {led}/{Guided}" : "On your own!";
            }
        }

        static (string keys, string words) Text(Step step, Game g)
        {
            switch (step)
            {
                case Step.Pick:
                    return In.Touch ? ("[LMB] Pick up", "Tap a coo on the floor, or look at it and hold the grab button. The twinkling one is closest.")
                                    : ("[LMB] Pick up", "Look at a coo on the floor. The twinkling one is closest.");
                case Step.Find: return ("Follow the golden light", "Every coo has its own shelf, with its name on the label.");
                case Step.Shelve: return ("[LMB] Shelve", In.Touch ? "That's the spot! Tap the shelf to pop it on." : "That's the spot! Pop it on the shelf.");
                case Step.Carry:
                    return ("[SCROLL] Switch coo", In.Touch ? $"Your arms hold {g.Carry} coos. Grab a few, then shelve them one by one. Tap one in the row at the bottom to hold it up."
                                                            : $"Your arms hold {g.Carry} coos. Grab a few, then shelve them one by one.");
                case Step.Throw: return ("[RMB] Throw", "Holding one you don't want? Toss it away and grab another.");
                case Step.Save:
                {
                    int left = Mathf.Max(0, Upgrade.Cheapest(g) - g.S.money);
                    return ("Keep sorting", $"Every coo you shelve earns money, and a finished shelf earns a bonus. ${left} more for your first upgrade!");
                }
                default:
                    return ("[TAB] Upgrades", In.Touch ? "You can afford your first upgrade! Tap the upgrades button by your money and pick one: bigger arms, a longer reach or a sprint."
                                                       : "You can afford your first upgrade! Open the MOO-VE UP machine and pick one: bigger arms, a longer reach or a sprint.");
            }
        }

        /// <summary>The shelf for the coo you've selected, or failing that for anything you're holding.</summary>
        static Slot Target(Hands h)
        {
            var cur = h.Current?.First;
            if (cur && !cur.Special && cur.type != null && Slot.ByType.TryGetValue(cur.type, out var s) && !s.Full) return s;
            foreach (var gr in h.Groups)
            {
                var c = gr.First;
                if (c && !c.Special && c.type != null && Slot.ByType.TryGetValue(c.type, out var o) && !o.Full) return o;
            }
            return null;
        }

        static Coo Nearest()
        {
            var me = Player.I.transform.position;
            Coo best = null;
            float bd = 14 * 14;
            foreach (var c in Herd.I.Loose)
            {
                if (!c || c.Special || c.type == null || Game.I.Done(c.type)) continue;
                float d = (c.transform.position - me).sqrMagnitude;
                if (d < bd)
                {
                    bd = d;
                    best = c;
                }
            }
            return best;
        }
    }
}
