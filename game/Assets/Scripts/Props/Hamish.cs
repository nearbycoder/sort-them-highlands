using System.Collections;
using UnityEngine;

namespace Highlands
{
    /// <summary>Old Hamish, the shop's owner: a big shaggy bull in a tweed bunnet.</summary>
    public class Hamish : Thing
    {
        public Transform head;
        int line;
        float talkT;
        public override string Prompt => "[E] " + "Talk to Hamish";
        public override float Reach => 4;
        public override void Use()
        {
            if (Game.I.Everything && !Game.I.S.ended)
            {
                Ending.I.Begin();
                return;
            }
            var g = Game.I;
            int left = g.ShelfTotal - g.SortedTotal;
            string[] lines;
            if (g.SortedTotal == 0) lines = First;
            else if (left > g.ShelfTotal / 2) lines = Early;
            else if (left > 200) lines = Middle;
            else lines = Late;
            float said = Hud.I ? Hud.I.Speech("Hamish", lines[line % lines.Length]) : 0;
            line++;
            Talk(said);
            if (said <= 0) Sfx.Moo(transform.position + Vector3.up, .7f, .62f);
        }

        // Every line is recorded (audio/eleven.py voice), so they're fixed words: no numbers spliced in.
        public static readonly string[] First =
        {
            "Ah, there you are! The lorry tipped the whole delivery on the floor.",
            "Every coo has its own shelf. Look at the labels, pick them up, and pop them in place.",
            "Earn a bit of money and spend it at the MOO-VE UP machine. Off you go!",
        };
        public static readonly string[] Early =
        {
            "Look at you go! Lovely work.",
            "Plenty more where those came from. Ha!",
            "If you find a golden bell, give it a ring. I've lost ten of them somewhere.",
            "Mind you don't squash any. They're softer than they look.",
            "My granny kept coos. Not this many, mind. Nobody keeps this many.",
        };
        public static readonly string[] Middle =
        {
            "The place is looking grand. Customers will be queuing out the door!",
            "Have you tried the Haggis Pot? Feeling lucky?",
            "Mind the bagpipes. Grumpy things, they are.",
            "Put a record on if you like. It helps the wee ones settle.",
        };
        public static readonly string[] Late =
        {
            "Nearly there! I can hardly believe it.",
            "Come and see me when the very last one is on its shelf.",
        };
        Quaternion rest;
        void Start()
        {
            if (head) rest = head.localRotation;
        }
        /// <summary>Nods along while he talks: for as long as the recording, or a moment if there isn't one.</summary>
        public void Talk(float seconds = 0) => talkT = Mathf.Max(1, seconds * .5f);
        void Update()
        {
            talkT = Mathf.MoveTowards(talkT, 0, Time.deltaTime * .5f);
            if (head) head.localRotation = rest * Quaternion.Euler(Mathf.Sin(Time.time * 9) * 4 * Mathf.Min(1, talkT), Mathf.Sin(Time.time * .6f) * 8, 0);
        }
    }
}
