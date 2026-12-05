using System.Collections.Generic;
using UnityEngine;

namespace Highlands
{
    /// <summary>
    /// Little flourishes drawn as camera-facing quads: coins popping out of a shelf, stars, puffs of wool, the
    /// bagpipes' bang, and the beams Shelf Sense raises over the right shelves.
    /// </summary>
    public class Fx : MonoBehaviour
    {
        static Fx I;
        public Material soft, puff, star, heart, confetti, coin, note, beam;
        class P
        {
            public Vector3 p, v;
            public float life, max, size, spin, rot, grav, drag;
            public Color c;
            public int kind;
        }
        readonly List<P> live = new List<P>();
        readonly Stack<P> free = new Stack<P>();
        Material[] mats;
        Mesh[] meshes;
        readonly List<Vector3> vs = new List<Vector3>();
        readonly List<Vector2> uvs = new List<Vector2>();
        readonly List<Color> cs = new List<Color>();
        readonly List<int> tris = new List<int>();
        class B
        {
            public Vector3 p;
            public float until;
        }
        readonly List<B> beams = new List<B>();
        /// <summary>Where the tutorial wants you to go, or null.</summary>
        public static Vector3? Guide;
        float guideA;
        Vector3 guideAt;
        /// <summary>A soft column of light. The texture is brightest high up; starting it part-way means the light reaches down to the shelf.</summary>
        void AddBeam(Camera cam, Vector3 p, float alpha, float v0 = .45f, float half = .32f)
        {
            var side = Vector3.Cross(Vector3.up, cam.transform.position - p);
            side.y = 0;
            side = side.normalized * half;
            int n = vs.Count;
            float bot = -.25f, top = 5.5f;
            vs.Add(p + side + Vector3.up * bot);
            vs.Add(p - side + Vector3.up * bot);
            vs.Add(p - side + Vector3.up * top);
            vs.Add(p + side + Vector3.up * top);
            uvs.Add(new Vector2(0, v0));
            uvs.Add(new Vector2(1, v0));
            uvs.Add(new Vector2(1, 1));
            uvs.Add(new Vector2(0, 1));
            var c = new Color(1, .8f, .35f, alpha);
            for (int j = 0; j < 4; j++) cs.Add(c);
            tris.Add(n);
            tris.Add(n + 2);
            tris.Add(n + 1);
            tris.Add(n);
            tris.Add(n + 3);
            tris.Add(n + 2);
        }
        Mesh beamMesh;

        void Awake()
        {
            I = this;
            mats = new[] { soft, puff, star, heart, confetti, coin, note };
            meshes = new Mesh[mats.Length];
            for (int i = 0; i < meshes.Length; i++)
            {
                meshes[i] = new Mesh { name = "fx" + i };
                meshes[i].MarkDynamic();
            }
            beamMesh = new Mesh { name = "beams" };
            beamMesh.MarkDynamic();
        }
        static int Kind(string k) => k switch { "puff" => 1, "star" => 2, "heart" => 3, "confetti" => 4, "coin" => 5, "note" => 6, _ => 0 };
        static P New()
        {
            var p = I.free.Count > 0 ? I.free.Pop() : new P();
            I.live.Add(p);
            return p;
        }
        public static void Burst(Vector3 at, string kind, int n, Color c)
        {
            if (!I) return;
            int k = Kind(kind);
            for (int i = 0; i < n; i++)
            {
                var p = New();
                p.kind = k;
                p.p = at;
                p.v = Random.onUnitSphere * Random.Range(1.5f, 4f) + Vector3.up * 2;
                p.max = p.life = Random.Range(.7f, 1.4f);
                p.size = k == 4 ? Random.Range(.04f, .07f) : Random.Range(.08f, .16f);
                p.spin = Random.Range(-6f, 6f);
                p.rot = Random.Range(0, 6.28f);
                p.grav = k == 4 ? 2.5f : 4;
                p.drag = 1.6f;
                p.c = k == 4 ? Color.HSVToRGB(Random.value, .65f, 1) : c;
            }
        }
        public static void Coins(Vector3 at, int n)
        {
            if (!I) return;
            for (int i = 0; i < Mathf.Clamp(n, 1, 60); i++)
            {
                var p = New();
                p.kind = 5;
                p.p = at;
                p.v = new Vector3(Random.Range(-.6f, .6f), Random.Range(2.2f, 3.4f), Random.Range(-.6f, .6f));
                p.max = p.life = .8f;
                p.size = .07f;
                p.spin = 0;
                p.grav = 7;
                p.drag = .2f;
                p.c = Color.white;
            }
        }
        public static void Puff(Vector3 at, int n)
        {
            if (!I) return;
            for (int i = 0; i < n; i++)
            {
                var p = New();
                p.kind = 1;
                p.p = at + Random.insideUnitSphere * .05f;
                p.v = Random.insideUnitSphere * .6f + Vector3.up * .3f;
                p.max = p.life = Random.Range(.4f, .7f);
                p.size = Random.Range(.06f, .12f);
                p.spin = Random.Range(-2f, 2f);
                p.grav = -.2f;
                p.drag = 2;
                p.c = new Color(1, .97f, .92f, .8f);
            }
        }
        public static void Boom(Vector3 at)
        {
            if (!I) return;
            for (int i = 0; i < 26; i++)
            {
                var p = New();
                p.kind = 1;
                p.p = at;
                p.v = Random.onUnitSphere * Random.Range(1f, 4.5f);
                p.max = p.life = Random.Range(.6f, 1.2f);
                p.size = Random.Range(.25f, .55f);
                p.spin = Random.Range(-2f, 2f);
                p.grav = -.4f;
                p.drag = 3;
                p.c = new Color(.95f, .93f, .9f, .9f);
            }
            Burst(at, "confetti", 40, Color.white);
            Burst(at, "note", 8, new Color(.2f, .15f, .12f));
        }
        public static void Notes(Vector3 at)
        {
            if (!I) return;
            var p = New();
            p.kind = 6;
            p.p = at;
            p.v = new Vector3(Random.Range(-.2f, .2f), .5f, Random.Range(-.2f, .2f));
            p.max = p.life = 1.6f;
            p.size = .09f;
            p.grav = 0;
            p.drag = 0;
            p.spin = 0;
            p.c = new Color(.25f, .18f, .14f);
        }
        public static void Beam(Vector3 at, float seconds)
        {
            if (!I) return;
            I.beams.Add(new B { p = at, until = Time.time + seconds });
        }

        void LateUpdate()
        {
            var cam = Camera.main;
            if (!cam) return;
            float dt = Time.deltaTime;
            var right = cam.transform.right;
            var up = cam.transform.up;
            for (int k = 0; k < mats.Length; k++)
            {
                vs.Clear();
                uvs.Clear();
                cs.Clear();
                tris.Clear();
                for (int i = live.Count - 1; i >= 0; i--)
                {
                    var p = live[i];
                    if (p.kind != k) continue;
                    if (k == 0) { }
                    p.life -= dt;
                    if (p.life <= 0)
                    {
                        live.RemoveAt(i);
                        free.Push(p);
                        continue;
                    }
                    p.v.y -= p.grav * dt;
                    p.v *= 1 - Mathf.Min(1, p.drag * dt);
                    p.p += p.v * dt;
                    p.rot += p.spin * dt;
                    float f = p.life / p.max, s = p.size * (k == 1 ? 1.6f - f * .6f : Mathf.Min(1, (1 - f) * 8));
                    var col = p.c;
                    col.a *= k == 1 ? f : Mathf.Min(1, f * 3);
                    float cr = Mathf.Cos(p.rot), sr = Mathf.Sin(p.rot);
                    var a = (right * cr + up * sr) * s;
                    var b = (-right * sr + up * cr) * s;
                    int n = vs.Count;
                    vs.Add(p.p - a - b);
                    vs.Add(p.p + a - b);
                    vs.Add(p.p + a + b);
                    vs.Add(p.p - a + b);
                    uvs.Add(new Vector2(0, 0));
                    uvs.Add(new Vector2(1, 0));
                    uvs.Add(new Vector2(1, 1));
                    uvs.Add(new Vector2(0, 1));
                    for (int j = 0; j < 4; j++) cs.Add(col);
                    tris.Add(n);
                    tris.Add(n + 2);
                    tris.Add(n + 1);
                    tris.Add(n);
                    tris.Add(n + 3);
                    tris.Add(n + 2);
                }
                var m = meshes[k];
                m.Clear();
                if (vs.Count == 0 || !mats[k]) continue;
                m.SetVertices(vs);
                m.SetUVs(0, uvs);
                m.SetColors(cs);
                m.SetTriangles(tris, 0);
                m.RecalculateBounds();
                Graphics.DrawMesh(m, Matrix4x4.identity, mats[k], 0);
            }
            // light beams for Shelf Sense: tall soft columns that always face you
            vs.Clear();
            uvs.Clear();
            cs.Clear();
            tris.Clear();
            for (int i = beams.Count - 1; i >= 0; i--)
            {
                var b = beams[i];
                float left = b.until - Time.time;
                if (left <= 0)
                {
                    beams.RemoveAt(i);
                    continue;
                }
                AddBeam(cam, b.p, Mathf.Min(1, left) * (.75f + Mathf.Sin(Time.time * 4 + i) * .2f));
            }
            // the tutorial's guide: one beam that follows whichever shelf you're being led to, fading between them
            guideA = Mathf.MoveTowards(guideA, Guide.HasValue ? 1 : 0, Time.deltaTime * 2.5f);
            if (Guide.HasValue) guideAt = Guide.Value;
            // fainter close up, so it doesn't hide the very spot it's pointing at
            float near = Mathf.Lerp(.3f, 1, Mathf.InverseLerp(1.5f, 4, Vector3.Distance(cam.transform.position, guideAt)));
            if (guideA > 0) AddBeam(cam, guideAt, guideA * near * (.85f + Mathf.Sin(Time.time * 3) * .15f), .6f, .42f);
            beamMesh.Clear();
            if (vs.Count > 0 && beam)
            {
                beamMesh.SetVertices(vs);
                beamMesh.SetUVs(0, uvs);
                beamMesh.SetColors(cs);
                beamMesh.SetTriangles(tris, 0);
                beamMesh.RecalculateBounds();
                Graphics.DrawMesh(beamMesh, Matrix4x4.identity, beam, 0);
            }
        }
    }
}
