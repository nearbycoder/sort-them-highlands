using System.Collections;
using UnityEngine;

namespace Highlands
{
    /// <summary>
    /// Every coo sorted: Hamish makes a speech, names you Crofter of the Month, gives you a wee coo of your own...
    /// and then it turns out he ordered rather a lot of them.
    /// </summary>
    public class Ending : MonoBehaviour
    {
        public static Ending I;
        public static bool Running;
        public Transform hamish, flood, flood2;     // flood: where the stampede pours in
        public Vector3 stand = new Vector3(19.1f, 0, 4.2f);   // in front of Hamish's desk

        void Awake() => I = this;

        public void Begin()
        {
            if (Running) return;
            StartCoroutine(Run());
        }
        IEnumerator Say(string eng, float t)
        {
            float said = Hud.I.Speech("Hamish", eng, t + 1);
            if (said <= 0) Sfx.Moo(hamish.position + Vector3.up, .7f, .6f);
            hamish.GetComponent<Hamish>()?.Talk(said);
            float end = Time.time + Mathf.Max(t, said + .3f);
            yield return new WaitForSeconds(.4f);
            while (Time.time < end && !In.FireDown && !In.UseDown) yield return null;
            Sfx.Hush();
            yield return null;
        }
        IEnumerator Run()
        {
            Running = true;
            Flow.I?.StopWelcome();
            var p = Player.I;
            p.Frozen = true;
            Sfx.Duck(.5f);
            // a quick blink and you're stood in front of the desk
            if ((p.transform.position - stand).sqrMagnitude > .3f)
            {
                for (float t = 0; t < 1; t += Time.deltaTime / .35f)
                {
                    Hud.I.Fade(t);
                    yield return null;
                }
                var d = hamish.position - stand;
                p.Teleport(stand, Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg);
                yield return null;
                for (float t = 1; t > 0; t -= Time.deltaTime / .5f)
                {
                    Hud.I.Fade(t);
                    yield return null;
                }
                Hud.I.Fade(0);
            }
            for (float t = 0; t < 1; t += Time.deltaTime)
            {
                p.Face(hamish.position + Vector3.up * 1.1f, t * .15f);
                yield return null;
            }
            yield return Say("Well now. Would you look at that.", 3);
            yield return Say("Every last coo, on its very own shelf. In forty years I've never seen the place so tidy.", 5);
            yield return Say("There's only one thing for it...", 3);
            Sfx.Play("fanfare", 1);
            Hud.I.Flash(.6f);
            Hud.I.Big("Crofter of the Month!", "Hamish is very proud of you");
            Fx.Burst(hamish.position + Vector3.up * 2, "confetti", 120, Color.white);
            Fx.Burst(p.cam.transform.position + p.cam.transform.forward * 1.5f, "confetti", 80, Color.white);
            Game.I.Achieve("all");
            yield return new WaitForSeconds(3.5f);
            yield return Say("And here's a wee something to remember the day by. Made specially.", 4);
            var gift = Herd.I.Make(null, hamish.position + hamish.forward * .8f + Vector3.up * 1.3f, hamish.rotation, true, -1, true);
            gift.rb.linearVelocity = (p.transform.position - gift.transform.position).normalized * 2.2f + Vector3.up * 2.5f;
            Fx.Burst(gift.transform.position, "heart", 24, new Color(1, .5f, .6f));
            Sfx.Play("pop", 1);
            yield return new WaitForSeconds(1.2f);
            if (gift && gift.state == Coo.St.Loose && !Hands.I.Full) Hands.I.Pick(gift);
            yield return Say("It's you! Well... a wee coo version of you.", 4);
            yield return Say("Only... I may have ordered one or two extra.", 3.5f);
            Sfx.Play("rumble", 1);
            Hud.I.Shake(.6f);
            yield return new WaitForSeconds(.8f);
            Hud.I.HideSpeech();
            // turn to the door to see them coming
            for (float t = 0; t < 1.2f; t += Time.deltaTime)
            {
                p.Face(flood.position, t * .1f);
                yield return null;
            }
            p.Frozen = false;
            yield return Stampede(420);
            yield return new WaitForSeconds(2.5f);
            Sfx.Duck(1);
            Game.I.S.ended = true;
            Game.I.Save();
            bool closed = false;
            p.Frozen = true;
            Menus.I.Credits(() => closed = true);
            while (!closed) yield return null;
            p.Frozen = false;
            Running = false;
            Hud.I.Speech("Hamish", "Take your time with that lot. The shop's yours to enjoy.", 6);
        }
        IEnumerator Stampede(int n)
        {
            for (int i = 0; i < n; i++)
            {
                var f = flood2 && i % 3 == 2 ? flood2 : flood;   // most come for you; the rest fill the shop
                var at = f.position + f.right * Random.Range(-.7f, .7f) + Vector3.up * Random.Range(0, 1.2f) + f.forward * Random.Range(0, .8f);
                var c = Herd.I.Make(null, at, Quaternion.LookRotation(f.forward), true, -1, true);
                bool mine = f == flood;   // the Bothy lot tumble in and pile up round your feet
                c.rb.linearVelocity = f.forward * (mine ? Random.Range(.8f, 3.2f) : Random.Range(3f, 6.5f)) + f.right * Random.Range(-1.5f, 1.5f) + Vector3.up * Random.Range(.5f, 2.5f);
                if (i % 6 == 0) Sfx.Moo(at, .6f, Random.Range(1f, 1.3f));
                if (i % 30 == 0) Hud.I.Shake(.25f);
                yield return new WaitForSeconds(.018f);
            }
        }
    }
}
