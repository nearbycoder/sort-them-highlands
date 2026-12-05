using System.Collections.Generic;
using UnityEngine;

namespace Highlands
{
    /// <summary>Sound effects from Resources/Audio (takes like moo_1, moo_2 are one sound) and music from Resources/Music.</summary>
    public class Sfx : MonoBehaviour
    {
        static Sfx I;
        readonly Dictionary<string, List<AudioClip>> clips = new Dictionary<string, List<AudioClip>>();
        readonly List<AudioSource> pool = new List<AudioSource>();
        readonly Dictionary<string, float> last = new Dictionary<string, float>();
        readonly Dictionary<string, AudioSource> loops = new Dictionary<string, AudioSource>();
        readonly Dictionary<string, int> asked = new Dictionary<string, int>();
        AudioClip[] tracks;
        AudioSource music, amb, voice;
        readonly Dictionary<string, AudioClip> lines = new Dictionary<string, AudioClip>();
        float voiceDuck = 1;
        int track;
        float duck = 1;
        public static bool MusicOn = true;
        int at;

        void Awake()
        {
            I = this;
            foreach (var c in Resources.LoadAll<AudioClip>("Audio"))
            {
                string n = c.name.TrimEnd('0', '1', '2', '3', '4', '5', '6', '7', '8', '9').TrimEnd('_');
                if (!clips.TryGetValue(n, out var l)) clips[n] = l = new List<AudioClip>();
                l.Add(c);
            }
            for (int i = 0; i < 32; i++)
            {
                var s = new GameObject("sfx").AddComponent<AudioSource>();
                s.transform.parent = transform;
                s.playOnAwake = false;
                s.dopplerLevel = 0;
                s.rolloffMode = AudioRolloffMode.Linear;
                s.minDistance = 3;
                s.maxDistance = 40;
                pool.Add(s);
            }
            foreach (var c in Resources.LoadAll<AudioClip>("Voice")) lines[c.name] = c;
            voice = gameObject.AddComponent<AudioSource>();
            voice.playOnAwake = false;
            // the recorded soundtrack if this copy has it, otherwise the synthesised tunes
            tracks = Resources.LoadAll<AudioClip>("Score");
            if (tracks.Length == 0) tracks = Resources.LoadAll<AudioClip>("Music");
            System.Array.Sort(tracks, (a, b) => string.CompareOrdinal(a.name, b.name));
            music = gameObject.AddComponent<AudioSource>();
            music.loop = false;
            music.volume = 0;
            amb = gameObject.AddComponent<AudioSource>();
            amb.loop = true;
            if (clips.TryGetValue("amb_shop", out var a))
            {
                amb.clip = a[0];
                amb.volume = .25f;
                amb.Play();
            }
        }
        public static void Play(string n, float vol = 1, Vector3? p = null, float pitch = 0)
        {
            if (!I || !I.clips.TryGetValue(n, out var c)) return;
            float t = Time.unscaledTime;
            if (I.last.TryGetValue(n, out float l) && t - l < .03f) return;
            I.last[n] = t;
            var s = I.pool[I.at = (I.at + 1) % I.pool.Count];
            s.clip = c[Random.Range(0, c.Count)];
            s.volume = vol * Settings.Effects;
            s.pitch = pitch > 0 ? pitch : Random.Range(.94f, 1.06f);
            s.spatialBlend = p.HasValue ? .8f : 0;
            if (p.HasValue) s.transform.position = p.Value;
            s.Play();
        }
        /// <summary>A moo. Wee coos are high and squeaky; Hamish is a deep old rumble.</summary>
        public static void Moo(Vector3 p, float vol = .6f, float pitch = 1)
        {
            if (!I || !I.clips.ContainsKey("moo")) return;
            // a big old bull has his own moo rather than a calf's slowed down
            if (pitch < .75f && I.clips.ContainsKey("bull"))
            {
                Play("bull", vol, p, Random.Range(.96f, 1.04f));
                return;
            }
            float t = Time.unscaledTime;
            if (I.last.TryGetValue("moo", out float l) && t - l < .09f) return;
            I.last["moo"] = 0;
            Play("moo", vol, p, pitch * Random.Range(.92f, 1.12f));
            I.last["moo"] = t;
        }
        public static void Loop(string n, float vol, float pitch = 1)
        {
            if (!I || !I.clips.TryGetValue(n, out var c)) return;
            if (!I.loops.TryGetValue(n, out var s))
            {
                s = I.gameObject.AddComponent<AudioSource>();
                s.clip = c[0];
                s.loop = true;
                s.volume = 0;
                I.loops[n] = s;
            }
            I.asked[n] = Time.frameCount;
            if (!s.isPlaying) s.Play();
            s.volume = Mathf.MoveTowards(s.volume, vol * Settings.Effects, Time.unscaledDeltaTime * 4);
            s.pitch = Mathf.Lerp(s.pitch, pitch, Time.unscaledDeltaTime * 6);
        }

        public static string TrackName => !I || I.tracks.Length == 0 ? "-" : !MusicOn ? "(off)" : Pretty(I.tracks[I.track].name);
        static string Pretty(string n)
        {
            int u = n.IndexOf('_');
            if (u >= 0) n = n.Substring(u + 1);
            return System.Globalization.CultureInfo.InvariantCulture.TextInfo.ToTitleCase(n.Replace('_', ' ')).Replace("Hamishs", "Hamish's");
        }
        /// <summary>The record player: on to the next tune, and after the last one, silence.</summary>
        public static void NextTrack()
        {
            if (!I || I.tracks.Length == 0) return;
            if (!MusicOn)
            {
                MusicOn = true;
                I.track = 0;
            }
            else if (I.track + 1 >= I.tracks.Length) MusicOn = false;
            else I.track++;
            I.Begin();
            if (Game.I) Game.I.S.track = MusicOn ? I.track : -1;
        }
        public static void SetTrack(int t)
        {
            if (!I || I.tracks.Length == 0) return;
            MusicOn = t >= 0;
            I.track = Mathf.Clamp(t, 0, I.tracks.Length - 1);
            I.Begin();
        }
        void Begin()
        {
            music.Stop();
            var was = music.clip;
            if (!MusicOn) return;
            music.clip = tracks[track];
            music.time = 0;
            // a browser unpacks a whole tune into memory, so there only the one on the record player stays loaded
            if (Game.Web && was && was != music.clip) was.UnloadAudioData();
            waiting = !Ready(music.clip);
            if (!waiting) music.Play();
        }
        bool waiting;
        static bool Ready(AudioClip c)
        {
            if (!Game.Web) return true;   // elsewhere the tunes stream
            if (c.loadState == AudioDataLoadState.Loaded) return true;
            if (c.loadState == AudioDataLoadState.Unloaded) c.LoadAudioData();
            return c.loadState == AudioDataLoadState.Failed;   // play nothing rather than wait for ever
        }
        /// <summary>The recorded line for this text, if there is one: Resources/Voice/v_{FNV-1a of the UTF-8 text}.</summary>
        public static string VoiceKey(string text)
        {
            uint h = 2166136261;
            foreach (byte b in System.Text.Encoding.UTF8.GetBytes(text))
            {
                h ^= b;
                h *= 16777619;
            }
            return "v_" + h.ToString("x8");
        }
        /// <summary>Says the line out loud. Returns how long it lasts, or 0 if it was never recorded.</summary>
        public static float Voice(string text)
        {
            if (!I || !I.lines.TryGetValue(VoiceKey(text), out var c)) return 0;
            I.voice.Stop();
            I.voice.clip = c;
            I.voice.volume = Settings.Voice;
            I.voice.Play();
            return c.length;
        }
        public static void Hush()
        {
            if (I) I.voice.Stop();
        }
        public static bool Speaking => I && I.voice.isPlaying;
        /// <summary>Quieter music while someone is talking.</summary>
        public static void Duck(float d) { if (I) I.duck = d; }
        void Update()
        {
            AudioListener.volume = Settings.Master;
            foreach (var l in loops)
                if (asked[l.Key] < Time.frameCount - 2 && l.Value.isPlaying)
                {
                    l.Value.volume -= Time.unscaledDeltaTime * 3;
                    if (l.Value.volume <= 0) l.Value.Stop();
                }
            if (tracks.Length == 0) return;
            if (waiting && Ready(music.clip))
            {
                waiting = false;
                music.Play();
            }
            if (MusicOn && !waiting && !music.isPlaying && music.clip != null && Application.isFocused)
            {
                track = (track + 1) % tracks.Length;   // the record runs out: the next one drops
                Begin();
            }
            else if (MusicOn && music.clip == null) Begin();
            voiceDuck = Mathf.MoveTowards(voiceDuck, voice.isPlaying ? .45f : 1, Time.unscaledDeltaTime * (voice.isPlaying ? 3 : .8f));
            music.volume = Mathf.MoveTowards(music.volume, MusicOn ? Settings.Music * .6f * duck * voiceDuck : 0, Time.unscaledDeltaTime * (voice.isPlaying ? 1.5f : .5f));
        }
    }
}
