using System.Collections;
using UnityEngine;

namespace Highlands
{
    /// <summary>The shop itself: reacts to finished shelves and categories, and runs the odd surprise from the lorry.</summary>
    public class Shop : MonoBehaviour
    {
        public static Shop I;
        public Transform spawn, lorryDoor, bothy, towerTop;
        float pipesT;

        void Awake() => I = this;
        void Start()
        {
            Game.I.CatDone += c => StartCoroutine(Chorus(c));
            pipesT = Time.time + 240;
        }
        public void Refresh()
        {
            foreach (var c in Catalogue.Cats)
                if (Game.I.Done(c) && Sign.ByCat.TryGetValue(c.id, out var s))
                    s.Golden();
        }

        IEnumerator Chorus(CatData c)
        {
            yield return new WaitForSeconds(1.1f);
            if (Sign.ByCat.TryGetValue(c.id, out var s))
            {
                s.Golden();
                Fx.Burst(s.transform.position, "confetti", 60, Color.white);
            }
            Sfx.Play("fanfare", .8f);
            Hud.I?.Big(c.name, c.id == "tower" ? "The Tartan Tower is complete!"
                                                : "Category complete!");
            int k = 0;
            foreach (var t in c.types)
                if (Slot.ByType.TryGetValue(t, out var sl))
                    StartCoroutine(sl.Chorus(.12f * k++));
        }

        /// <summary>Now and then the lorry driver lobs in a set of grumpy bagpipes, just to keep things lively.</summary>
        void Update()
        {
            if (!Herd.I || !Herd.I.Ready || Game.Paused || !lorryDoor) return;
            if (Time.time < pipesT) return;
            pipesT = Time.time + Random.Range(200f, 320f);
            if (Game.I.SortedTotal < 150 || Game.I.Everything) return;
            var b = Herd.I.SpawnPipes(lorryDoor.position + Vector3.up * 1.5f, Random.rotation, true);
            var to = Herd.I.pileCentre + new Vector3(Random.Range(-2f, 2f), 0, Random.Range(-2f, 2f)) - b.transform.position;
            var rb = b.GetComponent<Rigidbody>();
            rb.linearVelocity = new Vector3(to.x, 0, to.z) / 1.1f + Vector3.up * 5.5f;
            Sfx.Play("whistle", .7f, lorryDoor.position);
            Hud.I?.Note("Incoming bagpipes!");
        }
    }
}
