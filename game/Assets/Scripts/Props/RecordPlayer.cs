using System.Collections;
using UnityEngine;

namespace Highlands
{
    /// <summary>The record player in the Bothy: changes the tune.</summary>
    public class RecordPlayer : Thing
    {
        public Transform disc;
        public override string Prompt => "[E] " + "Change the record" + "  <color=#ffd25c>♪ " + Sfx.TrackName + "</color>";
        public override void Use()
        {
            Sfx.NextTrack();
            Sfx.Play("needle", .6f, transform.position);
        }
        void Update()
        {
            if (disc && Sfx.MusicOn) disc.Rotate(0, 200 * Time.deltaTime, 0, Space.Self);
        }
    }
}
