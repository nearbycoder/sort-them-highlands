using System.Collections;
using System.Collections.Generic;
using System.IO;
using UnityEngine;

namespace Highlands
{
    /// <summary>Makes every coo, keeps track of the loose ones and puts the world back together from a save.</summary>
    public class Herd : MonoBehaviour
    {
        public static Herd I;
        public const float Scale = .62f;
        public const int PipesCode = -10, WeeCode = -20;
        public Vector3 pileCentre = new Vector3(-4, 0, 0);
        public float pileRadius = 5;
        public Bounds hall = new Bounds(new Vector3(4, 3, 0), new Vector3(46, 12, 26));
        public readonly HashSet<Coo> Loose = new HashSet<Coo>();
        public readonly List<Bagpipes> Pipes = new List<Bagpipes>();
        CooLibrary lib;
        Transform pileRoot, shelfRoot;
        public bool Ready { get; private set; }

        void Awake()
        {
            I = this;
            lib = CooLibrary.I;
            pileRoot = new GameObject("Loose coos").transform;
        }

        public GameObject Model(TypeData t)
        {
            int i = lib.Find(t.Key);
            return i >= 0 ? lib.models[i] : null;
        }

        /// <summary>A new coo. With physics it tumbles about; without, it is scenery.</summary>
        public Coo Make(TypeData t, Vector3 p, Quaternion r, bool physics, int legend = -1, bool wee = false)
        {
            GameObject src;
            int merged = -1;
            Vector3 size, centre;
            if (legend >= 0)
            {
                src = lib.legends[legend];
                size = new Vector3(.24f, .3f, .32f);
                centre = new Vector3(0, .15f, 0);
            }
            else if (wee)
            {
                src = lib.weeYou;
                size = new Vector3(.24f, .3f, .32f);
                centre = new Vector3(0, .15f, 0);
            }
            else
            {
                int i = lib.Find(t.Key);
                if (i < 0)
                {
                    Debug.LogWarning("HIGHLANDS no model for " + t.Key);
                    return null;
                }
                src = lib.models[i];
                size = lib.sizes[i];
                centre = lib.centres[i];
                merged = i;
            }
            var g = Instantiate(src, p, r, physics ? pileRoot : null);
            if (merged >= 0) Merge(g, merged);
            g.transform.localScale = Vector3.one * ScaleOf(t);
            var c = g.AddComponent<Coo>();
            c.type = t;
            c.legend = legend;
            c.weeYou = wee;
            c.box = g.AddComponent<BoxCollider>();
            // horns stick out sideways; the body is what bumps into things
            c.box.size = new Vector3(size.x * .72f, size.y * .9f, size.z * .9f);
            c.box.center = centre;
            c.Setup();
            if (g.GetComponent<LODGroup>() is LODGroup lg)
            {
                var l = lg.GetLODs();
                if (l.Length == 2)
                {
                    l[0].screenRelativeTransitionHeight = .07f;
                    l[1].screenRelativeTransitionHeight = .004f;
                    lg.SetLODs(l);
                }
            }
            if (physics)
            {
                c.Physics(true);
                c.state = Coo.St.Loose;
                Loose.Add(c);
            }
            else
            {
                c.box.enabled = false;
                c.Shadows(false);
                g.layer = Layers.Shelved;
            }
            return c;
        }

        static Material[] one;
        /// <summary>Swaps a coo's meshes for the merged ones, which draw with one material: a seventh of the draw calls.</summary>
        void Merge(GameObject g, int i)
        {
            if (lib.cooMaterial == null || lib.lod0 == null || i >= lib.lod0.Length || !lib.lod0[i] || !(g.GetComponent<LODGroup>() is LODGroup lg)) return;
            one ??= new[] { lib.cooMaterial };
            var l = lg.GetLODs();
            for (int k = 0; k < l.Length && k < 2; k++)
            {
                var m = k == 0 ? lib.lod0[i] : lib.lod1 != null && i < lib.lod1.Length ? lib.lod1[i] : null;
                if (!m || l[k].renderers.Length != 1 || !(l[k].renderers[0] is MeshRenderer mr) || !mr.TryGetComponent<MeshFilter>(out var mf)) continue;
                mf.sharedMesh = m;
                mr.sharedMaterials = one;
            }
        }

        public static float ScaleOf(TypeData t) => Scale * (t != null && t.id == "BigRedBull" ? 3.4f : 1);

        /// <summary>Takes the coo out of the physical world: it is about to be held or shelved.</summary>
        public void Settle(Coo c)
        {
            Loose.Remove(c);
            c.Physics(false);
            c.Shadows(false);
            c.state = Coo.St.Shelved;
            c.gameObject.layer = Layers.Shelved;
        }
        public void Free(Coo c, Vector3 p, Quaternion r, Vector3 v)
        {
            c.transform.SetParent(pileRoot, false);
            c.transform.SetPositionAndRotation(p, r);
            c.transform.localScale = Vector3.one * ScaleOf(c.type);
            c.gameObject.SetActive(true);
            c.Physics(true);
            c.Shadows(true);
            c.state = Coo.St.Loose;
            c.rb.linearVelocity = v;
            c.rb.angularVelocity = Random.insideUnitSphere * 6;
            Loose.Add(c);
        }

        // ---- building the world -----------------------------------------------------------------
        public IEnumerator Begin(bool load)
        {
            Ready = false;
            var g = Game.I;
            var bytes = Resources.Load<TextAsset>("Data/pile");
            if (load && g.S.loose != null)
            {
                var f = g.S.loose;
                for (int k = 0; k + 7 < f.Length; k += 8)
                {
                    int code = (int)f[k];
                    var p = new Vector3(f[k + 1], f[k + 2], f[k + 3]);
                    var r = new Quaternion(f[k + 4], f[k + 5], f[k + 6], f[k + 7]);
                    Spawn(code, p, r, g.S.keys);
                    if (k % 1600 == 0) yield return null;
                }
            }
            else if (bytes)
            {
                using var br = new BinaryReader(new MemoryStream(bytes.bytes));
                int n = br.ReadInt32();
                int nk = br.ReadInt32();
                var keys = new string[nk];
                for (int i = 0; i < nk; i++) keys[i] = br.ReadString();
                for (int i = 0; i < n; i++)
                {
                    int code = br.ReadInt16();
                    var p = new Vector3(br.ReadSingle(), br.ReadSingle(), br.ReadSingle());
                    var r = new Quaternion(br.ReadSingle(), br.ReadSingle(), br.ReadSingle(), br.ReadSingle());
                    Spawn(code, p, r, keys);
                    if (i % 200 == 0) yield return null;
                }
            }
            else
            {
                // no baked heap (a fresh checkout): drop them all in and let them settle
                int i = 0;
                foreach (var t in Catalogue.Types)
                    for (int k = 0; k < t.count; k++, i++)
                    {
                        var p = pileCentre + Random.insideUnitSphere * pileRadius;
                        p.y = 1 + i * .002f;
                        Make(t, p, Random.rotation, true);
                    }
                yield return null;
            }
            foreach (var s in Slot.All) s.Fill();
            if (load) Hands.I.Restore(g.S.held);
            Ready = true;
        }
        void Spawn(int code, Vector3 p, Quaternion r, string[] keys)
        {
            if (code == PipesCode)
            {
                SpawnPipes(p, r, false);
                return;
            }
            if (code == WeeCode)
            {
                Make(null, p, r, true, -1, true);
                return;
            }
            if (code < 0)
            {
                int l = -code - 1;
                if (l < Legends.Ids.Length && !Game.I.S.legends[l]) Make(null, p, r, true, l);
                return;
            }
            if (code >= keys.Length) return;
            var t = Catalogue.Find(keys[code]);
            if (t != null) Make(t, p, r, true);
        }
        public Bagpipes SpawnPipes(Vector3 p, Quaternion r, bool lit)
        {
            var g = Instantiate(lib.bagpipes, p, r, pileRoot);
            g.transform.localScale = Vector3.one * .9f;
            var b = g.AddComponent<Bagpipes>();
            if (lit) b.Light();
            return b;
        }

        /// <summary>What the save keeps of the loose world.</summary>
        public float[] Pack(string[] keys)
        {
            var at = new Dictionary<string, int>();
            for (int i = 0; i < keys.Length; i++) at[keys[i]] = i;
            var f = new List<float>(Loose.Count * 8 + 80);
            void Put(int code, Transform t)
            {
                var p = t.position;
                var r = t.rotation;
                f.Add(code);
                f.Add(p.x);
                f.Add(p.y);
                f.Add(p.z);
                f.Add(r.x);
                f.Add(r.y);
                f.Add(r.z);
                f.Add(r.w);
            }
            foreach (var c in Loose)
            {
                if (!c) continue;
                int code = c.legend >= 0 ? -c.legend - 1 : c.weeYou ? WeeCode : at.TryGetValue(c.type.Key, out int k) ? k : -99;
                if (code != -99) Put(code, c.transform);
            }
            foreach (var b in Pipes)
                if (b && !b.Held && !b.Lit)
                    Put(PipesCode, b.transform);
            return f.ToArray();
        }

        // ---- keeping things tidy --------------------------------------------------------------
        readonly List<Coo> scratch = new List<Coo>();
        float checkT;
        void Update()
        {
            if (!Ready || Time.time < checkT) return;
            checkT = Time.time + 1.5f;
            scratch.Clear();
            foreach (var c in Loose)
                if (c && (c.transform.position.y < -3 || !hall.Contains(c.transform.position)))
                    scratch.Add(c);
            foreach (var c in scratch) Respawn(c);
        }
        public Vector3 PileDrop()
        {
            var p2 = Random.insideUnitCircle * pileRadius * .6f;
            return pileCentre + new Vector3(p2.x, 3.5f, p2.y);
        }
        public void Respawn(Coo c)
        {
            c.transform.position = PileDrop();
            if (c.rb)
            {
                c.rb.linearVelocity = Vector3.zero;
                c.rb.position = c.transform.position;
            }
        }
        /// <summary>Settings: Respawn Coos. Anything stuck somewhere silly goes back on the heap.</summary>
        public int RespawnStuck()
        {
            int n = 0;
            scratch.Clear();
            foreach (var c in Loose)
            {
                if (!c) continue;
                var p = c.transform.position;
                bool high = p.y > 2.3f; // on top of the shelving
                bool cubby = Physics.CheckSphere(p + Vector3.up * .05f, .04f, 1 << Layers.Slot, QueryTriggerInteraction.Collide); // fell into a shelf
                bool stuck = !hall.Contains(p) || p.y < -1 || high || cubby;
                if (stuck) scratch.Add(c);
            }
            foreach (var c in scratch)
            {
                Respawn(c);
                n++;
            }
            return n;
        }
        public int Left => Loose.Count;
    }
}
