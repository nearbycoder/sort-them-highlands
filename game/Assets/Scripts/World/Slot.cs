using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Highlands
{
    /// <summary>
    /// The place for one kind of coo: a shelf in a shelving unit, or a ring round one tier of the Tartan Tower.
    /// Local +z faces the room; coos sit on the local floor at y = 0.
    /// </summary>
    public class Slot : MonoBehaviour
    {
        public string key;
        public bool ring;
        public float width = .94f, depth = .40f, radius = 1;
        public Renderer label;          // the name plate; turns gold when the shelf is full
        public Renderer glow;           // a soft box of light for Shelf Sense
        public Sign sign;
        [System.NonSerialized] public TypeData type;
        [System.NonSerialized] public readonly List<Coo> coos = new List<Coo>();
        public static readonly List<Slot> All = new List<Slot>();
        public static readonly Dictionary<TypeData, Slot> ByType = new Dictionary<TypeData, Slot>();
        Vector3[] spots;
        float sense, pulse;
        static MaterialPropertyBlock mpb;

        public int Filled => Game.I.Shelved[type.index];
        public bool Full => Filled >= type.count;
        public bool Accepts(Coo c) => c && !c.Special && c.type == type && !Full;
        /// <summary>Where a beam of light for this spot stands: just out in front of the shelf, where nothing hides it.</summary>
        public Vector3 Beacon
        {
            get
            {
                var out_ = ring ? Centre - transform.position : transform.parent ? transform.parent.forward : transform.forward;
                out_.y = 0;
                return Centre + out_.normalized * .42f;
            }
        }
        public Vector3 Centre => transform.TransformPoint(ring ? new Vector3(0, .1f, radius) : new Vector3(0, .12f, 0));

        void Awake()
        {
            type = Catalogue.Find(key);
            if (type == null)
            {
                Debug.LogWarning("HIGHLANDS slot with no type " + key);
                enabled = false;
                return;
            }
            All.Add(this);
            ByType[type] = this;
            Layout();
            if (glow) glow.enabled = false;
            // on a phone the name plates are a third bigger, so they can be read from further off
            if (label && label.transform.parent && Screens.Pocket) label.transform.parent.localScale *= 1.35f;
        }
        void OnDestroy()
        {
            All.Remove(this);
            if (type != null && ByType.TryGetValue(type, out var s) && s == this) ByType.Remove(type);
        }

        void Layout()
        {
            int n = type.count;
            spots = new Vector3[n];
            if (ring)
            {
                // one ring round the tier; the slot's origin is the tower's axis at the ledge height
                for (int i = 0; i < n; i++)
                {
                    float a = (i + .5f) / n * Mathf.PI * 2;
                    spots[i] = new Vector3(Mathf.Sin(a) * radius, 0, Mathf.Cos(a) * radius);
                }
                return;
            }
            int rows = n > 7 ? 2 : 1;
            int back = Mathf.CeilToInt(n / (float)rows), front = n - back;
            float zb = rows == 2 ? -depth * .2f : 0, zf = depth * .22f;
            void Row(int from, int count, float z, float shift)
            {
                float step = width / Mathf.Max(count, 5);
                float x0 = -(count - 1) * step * .5f + shift * step;
                for (int i = 0; i < count; i++) spots[from + i] = new Vector3(x0 + i * step, 0, z);
            }
            Row(0, back, zb, 0);
            if (front > 0) Row(back, front, zf, back == front ? .5f : 0);
        }
        Vector3 SpotWorld(int i) => transform.TransformPoint(spots[Mathf.Clamp(i, 0, spots.Length - 1)]);
        Quaternion SpotRot(int i)
        {
            if (!ring) return transform.rotation * Quaternion.Euler(0, Random.Range(-14f, 14f), 0);
            var s = spots[i];
            if (s.sqrMagnitude < 1e-4f) return transform.rotation;
            return transform.rotation * Quaternion.LookRotation(new Vector3(s.x, 0, s.z));
        }

        /// <summary>A coo hops from wherever it is into the next free place.</summary>
        public void Take(Coo c, bool thrown = false)
        {
            int i = Filled;
            Herd.I.Settle(c);
            c.transform.SetParent(transform, true);
            coos.Add(c);
            Game.I.Sorted(type);
            StartCoroutine(Hop(c, SpotWorld(i), SpotRot(i), thrown ? .22f : .3f));
            Sfx.Play("pop", .7f, SpotWorld(i), 1 + Random.Range(-.05f, .05f) + Filled / (float)type.count * .25f);
            Sfx.Moo(SpotWorld(i), .55f, type.Tower ? 1.1f : 1);
            Fx.Coins(SpotWorld(i) + Vector3.up * .15f, type.price);
            if (Full) StartCoroutine(Complete());
        }
        IEnumerator Hop(Coo c, Vector3 to, Quaternion rot, float dur)
        {
            var from = c.transform.position;
            var r0 = c.transform.rotation;
            float h = Mathf.Max(.25f, Vector3.Distance(from, to) * .25f);
            for (float t = 0; t < 1; t += Time.deltaTime / dur)
            {
                float e = 1 - (1 - t) * (1 - t);
                c.transform.SetPositionAndRotation(Vector3.Lerp(from, to, e) + Vector3.up * (Mathf.Sin(t * Mathf.PI) * h), Quaternion.Slerp(r0, rot, e));
                yield return null;
            }
            c.transform.SetPositionAndRotation(to, rot);
            yield return Squash(c.transform, .18f);
        }
        public static IEnumerator Squash(Transform t, float dur, float amt = .22f)
        {
            var s0 = t.localScale;
            for (float k = 0; k < 1; k += Time.deltaTime / dur)
            {
                float w = Mathf.Sin(k * Mathf.PI) * amt * (1 - k);
                t.localScale = Vector3.Scale(s0, new Vector3(1 + w, 1 - w, 1 + w));
                yield return null;
            }
            t.localScale = s0;
        }

        /// <summary>Puts already-sorted coos back without any fuss, when a save loads.</summary>
        public void Fill()
        {
            int n = Filled;
            for (int i = 0; i < n; i++)
            {
                var c = Herd.I.Make(type, SpotWorld(i), SpotRot(i), false);
                c.state = Coo.St.Shelved;
                c.transform.SetParent(transform, true);
                coos.Add(c);
            }
            if (Full) Golden(true);
        }

        IEnumerator Complete()
        {
            yield return new WaitForSeconds(.35f);
            Golden(true);
            Sfx.Play("shelf", .9f);
            Fx.Burst(Centre + Vector3.up * .15f, "star", 18, new Color(1, .85f, .3f));
            Hud.I?.Toast(type.name, "Shelf complete!", Catalogue.Icon(type));
            for (int k = 0; k < coos.Count; k++)
            {
                StartCoroutine(Squash(coos[k].transform, .3f, .3f));
                coos[k].Flash(new Color(1, .8f, .3f, .7f));
                yield return new WaitForSeconds(.035f);
            }
            yield return new WaitForSeconds(.4f);
            foreach (var c in coos) c.Flash(Color.clear);
        }
        public void Golden(bool on)
        {
            if (!label) return;
            mpb ??= new MaterialPropertyBlock();
            label.GetPropertyBlock(mpb);
            mpb.SetColor("_Tint", on ? new Color(1.25f, .95f, .45f) : Color.white);
            label.SetPropertyBlock(mpb);
        }

        /// <summary>The whole category is done: every coo in it lights up and they all moo together.</summary>
        public IEnumerator Chorus(float delay)
        {
            yield return new WaitForSeconds(delay);
            foreach (var c in coos)
            {
                StartCoroutine(Squash(c.transform, .4f, .35f));
                c.Flash(new Color(1, .9f, .5f, 1));
            }
            Sfx.Moo(Centre, .35f, Random.Range(.9f, 1.15f));
            yield return new WaitForSeconds(1.6f);
            foreach (var c in coos) c.Flash(new Color(1, .85f, .4f, .12f));
        }

        public void Sense(float seconds)
        {
            sense = Time.time + seconds;
            if (glow) glow.enabled = true;
            enabled = true;
        }
        void Update()
        {
            if (!glow || sense == 0)
            {
                enabled = false; // nothing to pulse: stay off the update list until Sense() wakes it
                return;
            }
            bool on = Time.time < sense && !Full;
            if (!on)
            {
                glow.enabled = false;
                sense = 0;
                enabled = false;
                return;
            }
            pulse += Time.deltaTime;
            mpb ??= new MaterialPropertyBlock();
            glow.GetPropertyBlock(mpb);
            mpb.SetColor("_Tint", new Color(1, .82f, .35f, .35f + Mathf.Sin(pulse * 5) * .15f));
            glow.SetPropertyBlock(mpb);
        }
        public bool Sensing => Time.time < sense;
    }
}
