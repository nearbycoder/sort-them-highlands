using System.Collections;
using UnityEngine;

namespace Highlands
{
    /// <summary>One of the ten golden cowbells tucked away round the shop.</summary>
    public class GoldenBell : Thing
    {
        public int index;
        Vector3 home;
        public override bool Clicks => true;
        public override string Prompt => "[E] Ring the golden bell";
        void Start()
        {
            home = transform.position;
            if (Game.I.S.bells[index]) gameObject.SetActive(false);
        }
        void Update()
        {
            transform.position = home + Vector3.up * Mathf.Sin(Time.time * 2 + index) * .02f;
            transform.Rotate(0, 40 * Time.deltaTime, 0, Space.World);
        }
        public override void Use()
        {
            Game.I.Bell(index);
            Sfx.Play("bell", 1, transform.position);
            Fx.Burst(transform.position, "star", 20, new Color(1, .85f, .3f));
            int n = Game.I.BellsFound;
            Hud.I?.Toast("Golden bell", $"{n} / {Game.Bells}", Ui.Tex("hud_bell"));
            if (n == Game.Bells) Shop.I.StartCoroutine(Hatch());
            gameObject.SetActive(false);
        }
        /// <summary>All ten rung: the bells call up a wee coo that looks just like you.</summary>
        static IEnumerator Hatch()
        {
            yield return new WaitForSeconds(1.2f);
            Sfx.Play("fanfare", 1);
            Hud.I?.Big("All ten bells rung!", "A Wee You has appeared!");
            var p = Player.I;
            var at = p.transform.position + p.transform.forward * 1.4f + Vector3.up * 1.2f;
            Fx.Burst(at, "heart", 30, new Color(1, .5f, .6f));
            var c = Herd.I.Make(null, at, Quaternion.LookRotation(-p.transform.forward), true, -1, true);
            c.rb.linearVelocity = Vector3.up * 2;
            Game.I.S.weeYou = true;
        }
    }
}
