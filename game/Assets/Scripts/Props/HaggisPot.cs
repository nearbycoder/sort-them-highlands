using System.Collections;
using UnityEngine;

namespace Highlands
{
    /// <summary>
    /// The Haggis Pot: $100 a pull. Three reels of six symbols. Three of a kind wins something good, a pair gets
    /// a little back, and three bagpipes... well.
    /// </summary>
    public class HaggisPot : Thing
    {
        public const int Cost = 100;
        public Renderer[] reels;          // quads showing a strip of symbols
        public Transform lever;
        public Light lamp;
        /// <summary>For filming: every reel lands on this symbol.</summary>
        public static int Force = -1;
        public static readonly string[] Symbols = { "Coo", "Thistle", "Haggis", "Heart", "Star", "Bagpipes" };
        // reel weights: haggis (jackpot) rarest, bagpipes common enough to be funny
        static readonly float[] weight = { 20, 20, 9, 20, 20, 14 };
        bool spinning;
        static MaterialPropertyBlock mpb;
        readonly float[] at = new float[3];

        public override string Prompt => spinning ? null : $"[E] {"Pull the lever"}  <color=#ffd25c>${Cost}</color>";
        public override float Reach => 3.4f;
        void Start()
        {
            for (int i = 0; i < 3; i++) Show(i, Random.Range(0, 6));
        }
        public override void Use()
        {
            if (spinning) return;
            if (Game.I.S.money < Cost)
            {
                Hands.I.Say($"You need ${Cost} to play.");
                Sfx.Play("nope", .5f);
                return;
            }
            Game.I.Spend(Cost);
            Game.I.S.spins++;
            StartCoroutine(Spin());
        }
        int Roll()
        {
            float t = 0, r = Random.value * 103;
            for (int i = 0; i < 6; i++)
            {
                t += weight[i];
                if (r < t) return i;
            }
            return 5;
        }
        void Show(int reel, float pos)
        {
            at[reel] = pos;
            if (reels == null || reel >= reels.Length || !reels[reel]) return;
            mpb ??= new MaterialPropertyBlock();
            reels[reel].GetPropertyBlock(mpb);
            // the strip has six symbols stacked vertically; the window shows one
            mpb.SetVector("_MainTex_ST", new Vector4(1, 1f / 6, 0, ((5 - pos % 6) + 6) % 6 / 6f));
            reels[reel].SetPropertyBlock(mpb);
        }
        IEnumerator Spin()
        {
            spinning = true;
            Sfx.Play("lever", .8f, transform.position);
            for (float t = 0; t < 1; t += Time.deltaTime / .35f)
            {
                if (lever) lever.localRotation = Quaternion.Euler(Mathf.Sin(t * Mathf.PI) * 70, 0, 0);
                yield return null;
            }
            if (lever) lever.localRotation = Quaternion.identity;
            int[] res = { Roll(), Roll(), Roll() };
            if (Force >= 0) res[0] = res[1] = res[2] = Force;   // the trailer wants a jackpot
            // a little kindness: a near miss is more fun than nothing at all
            if (res[0] != res[1] && res[1] != res[2] && res[0] != res[2] && Random.value < .3f) res[1] = res[0];
            float[] stop = { 1.1f, 1.6f, 2.15f };
            float t0 = Time.time;
            bool[] done = new bool[3];
            Sfx.Play("reels", .7f, transform.position);
            while (!done[2])
            {
                float e = Time.time - t0;
                for (int i = 0; i < 3; i++)
                {
                    if (done[i]) continue;
                    if (e >= stop[i])
                    {
                        done[i] = true;
                        Show(i, res[i]);
                        Sfx.Play("reel_stop", .6f, transform.position, 1 + i * .08f);
                        continue;
                    }
                    Show(i, at[i] + Time.deltaTime * 22);
                }
                if (lamp) lamp.intensity = 2 + Mathf.Sin(Time.time * 30) * 1.5f;
                yield return null;
            }
            yield return new WaitForSeconds(.25f);
            Pay(res);
            yield return new WaitForSeconds(.6f);
            spinning = false;
        }
        void Pay(int[] r)
        {
            var g = Game.I;
            var top = transform.position + Vector3.up * 1.9f;
            string what = null;
            if (r[0] == r[1] && r[1] == r[2])
            {
                switch (r[0])
                {
                    case 0:
                        g.S.carryBonus += 2;
                        what = "+2 coos you can carry!";
                        break;
                    case 1:
                        g.S.cd[0] *= .8f;
                        what = "Spot the Coo recharges 20% faster!";
                        break;
                    case 2:
                        g.Earn(500);
                        g.Achieve("jackpot");
                        what = "HAGGIS JACKPOT! +$500";
                        Fx.Coins(top, 40);
                        break;
                    case 3:
                        g.S.cd[1] *= .8f;
                        what = "Come Bye! recharges 20% faster!";
                        break;
                    case 4:
                        g.S.cd[2] *= .8f;
                        what = "Shelf Sense recharges 20% faster!";
                        break;
                    default:
                        what = "Three bagpipes... uh oh.";
                        var b = Herd.I.SpawnPipes(top + transform.forward * .4f, Random.rotation, true);
                        b.GetComponent<Rigidbody>().linearVelocity = transform.forward * 2.5f + Vector3.up * 3;
                        break;
                }
                Sfx.Play(r[0] == 5 ? "nope" : "jackpot", 1, transform.position);
                if (r[0] != 5) Fx.Burst(top, "star", 40, new Color(1, .8f, .3f));
                g.Poke();
            }
            else if (r[0] == r[1] || r[1] == r[2] || r[0] == r[2])
            {
                g.Earn(60);
                Fx.Coins(top, 6);
                Sfx.Play("coin", .8f, transform.position);
                what = "A pair! +$60";
            }
            else
            {
                what = "Nothing this time.";
                Sfx.Play("aww", .5f, transform.position);
            }
            Hud.I?.Toast("The Haggis Pot", what, null);
            if (lamp) lamp.intensity = 2;
        }
    }
}
