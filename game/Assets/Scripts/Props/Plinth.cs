using System.Collections;
using UnityEngine;

namespace Highlands
{
    /// <summary>A stone plinth in the Hall of Hooves for one legendary coo (or the Wee You).</summary>
    public class Plinth : Thing
    {
        public int index;               // legend index; Legends.Ids.Length is the Wee You
        public Transform top;
        bool full;
        bool Wee => index >= Legends.Ids.Length;
        string Name => Wee ? "Wee You" : Legends.Names[index];
        void Start()
        {
            full = Wee ? Game.I.S.weeYouPlaced : Game.I.S.legends[index];
            if (full) Show(false);
        }
        public override string Prompt
        {
            get {
                if (full) return Wee ? "Wee You" : Name + "\n<size=70%>" + Legends.Lore[index] + "</size>";
                var g = Hands.I.Find(c => Wee ? c.weeYou : c.legend == index);
                if (g != null) return $"[E] Place {Name}";
                return Wee ? "An empty plinth... for someone very special."
                           : $"??? {Name}\n<size=70%>" + "Hidden somewhere in the heap." + "</size>";
            }
        }
        public override void Use()
        {
            if (full) return;
            var g = Hands.I.Find(c => Wee ? c.weeYou : c.legend == index);
            if (g == null) return;
            var c = Hands.I.Take(g);
            Destroy(c.gameObject);
            full = true;
            if (Wee)
            {
                Game.I.S.weeYouPlaced = true;
                Game.I.Poke();
            }
            else Game.I.Legend(index);
            Show(true);
        }
        void Show(bool fanfare)
        {
            var c = Herd.I.Make(null, top.position, top.rotation, false, Wee ? -1 : index, Wee);
            c.transform.SetParent(top, true);
            c.transform.localScale = Vector3.one * Herd.Scale * 1.6f;
            if (!fanfare) return;
            Sfx.Play("fanfare", .8f);
            Sfx.Moo(top.position, .8f, .85f);
            Fx.Burst(top.position + Vector3.up * .3f, "star", 30, new Color(1, .9f, .5f));
            StartCoroutine(Slot.Squash(c.transform, .5f, .3f));
            Hud.I?.Toast(Name, "Added to the Hall of Hooves!", null);
        }
    }
}
