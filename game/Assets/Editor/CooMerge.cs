using System.Collections.Generic;
using System.IO;
using System.Runtime.InteropServices;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;

namespace Highlands.EditorTools
{
    /// <summary>
    /// Folds each coo model's parts into one mesh drawn with one material (Shaders/Coo.shader), so 3,251 coos cost
    /// one draw each rather than one per material, about seven. What made each part look the way it did (its
    /// Highlands/Prop material's tint, shine, metal, glow, fluffy rim and detail texture) is written onto its
    /// vertices. The meshes go to Assets/Generated, which is rebuilt rather than kept in git; the game uses the
    /// original models for any coo that hasn't got one.
    /// </summary>
    public static class CooMerge
    {
        const string Dir = "Assets/Generated/Coos";
        const int Size = 512;
        static readonly List<Texture2D> details = new List<Texture2D>(), pictures = new List<Texture2D>();

        public static void Run(CooLibrary lib)
        {
            Directory.CreateDirectory(Dir);
            details.Clear();
            pictures.Clear();
            var lod0 = new Mesh[lib.models.Length];
            var lod1 = new Mesh[lib.models.Length];
            int made = 0, kept = 0, skipped = 0;
            AssetDatabase.StartAssetEditing();
            try
            {
                for (int i = 0; i < lib.models.Length; i++)
                {
                    var g = lib.models[i];
                    var lg = g ? g.GetComponent<LODGroup>() : null;
                    if (!lg)
                    {
                        skipped++;
                        continue;
                    }
                    var l = lg.GetLODs();
                    string src = AssetDatabase.GetAssetPath(g), path = $"{Dir}/{lib.keys[i].Replace('/', '_')}.asset";
                    // a merged coo is kept while its model and the materials haven't changed (the textures it uses still have to be listed)
                    bool fresh = File.Exists(path) && File.GetLastWriteTimeUtc(path) > File.GetLastWriteTimeUtc(src) &&
                                 File.GetLastWriteTimeUtc(path) > File.GetLastWriteTimeUtc("Assets/Editor/CooMerge.cs");
                    var meshes = new Mesh[2];
                    bool ok = true;
                    for (int k = 0; k < Mathf.Min(2, l.Length); k++)
                    {
                        var r = l[k].renderers.Length == 1 ? l[k].renderers[0] : null;
                        meshes[k] = r ? Fold(r, fresh) : null;
                        ok &= meshes[k] != null || fresh;
                    }
                    if (!ok)
                    {
                        skipped++;
                        continue;
                    }
                    if (fresh)
                    {
                        var old = AssetDatabase.LoadAllAssetsAtPath(path);
                        foreach (var o in old)
                            if (o is Mesh m)
                            {
                                if (AssetDatabase.IsMainAsset(m)) lod0[i] = m;
                                else lod1[i] = m;
                            }
                        if (lod0[i])
                        {
                            kept++;
                            continue;
                        }
                    }
                    meshes[0].name = lib.keys[i] + " LOD0";
                    AssetDatabase.CreateAsset(meshes[0], path);
                    if (meshes[1])
                    {
                        meshes[1].name = lib.keys[i] + " LOD1";
                        AssetDatabase.AddObjectToAsset(meshes[1], path);
                    }
                    lod0[i] = meshes[0];
                    lod1[i] = meshes[1];
                    made++;
                }
            }
            finally
            {
                AssetDatabase.StopAssetEditing();
            }
            AssetDatabase.SaveAssets();
            // the meshes were created in memory; point at the saved copies
            for (int i = 0; i < lod0.Length; i++)
            {
                string path = $"{Dir}/{lib.keys[i].Replace('/', '_')}.asset";
                if (!File.Exists(path)) continue;
                foreach (var o in AssetDatabase.LoadAllAssetsAtPath(path))
                    if (o is Mesh m)
                    {
                        // the file's main mesh is LOD0 (Unity renames it after the file), the one added to it is LOD1
                        if (AssetDatabase.IsMainAsset(m)) lod0[i] = m;
                        else lod1[i] = m;
                    }
            }
            lib.lod0 = lod0;
            lib.lod1 = lod1;
            lib.cooMaterial = Material();
            EditorUtility.SetDirty(lib);
            AssetDatabase.SaveAssets();
            Debug.Log($"HIGHLANDS merged coos: {made} made, {kept} kept, {skipped} left as they were; {details.Count} detail textures, {pictures.Count} pictures");
        }

        /// <summary>One mesh from a renderer's mesh and materials, or null if a material can't be folded in.</summary>
        static Mesh Fold(Renderer r, bool countOnly)
        {
            var mf = r.GetComponent<MeshFilter>();
            var src = mf ? mf.sharedMesh : null;
            if (!src) return null;
            var mats = r.sharedMaterials;
            var props = new (Color tint, Vector4 m1, Vector4 m2, float uvScale)[mats.Length];
            for (int s = 0; s < mats.Length; s++)
            {
                var m = mats[s];
                if (!m || m.shader.name != "Highlands/Prop" || m.GetFloat("_Cull") != 2 || m.GetFloat("_Moss") > 0) return null;
                int di = Index(details, m.GetTexture("_Detail") as Texture2D);
                if (di < 0) return null;
                var pic = m.IsKeywordEnabled("_TEXTURED") ? m.GetTexture("_MainTex") as Texture2D : null;
                int pi = pic ? Index(pictures, pic) + 1 : 0;
                float texScale = pic ? m.GetTextureScale("_MainTex").x : 1;
                int mode = m.IsKeywordEnabled("_TRIPLANAR") ? m.IsKeywordEnabled("_OBJTRI") ? 2 : 1 : 0;
                float scale = m.GetFloat("_DetailScale") / (mode == 0 ? texScale : 1);
                props[s] = (m.GetColor("_Tint"), new Vector4(m.GetFloat("_Spec"), m.GetFloat("_Metal"), m.GetFloat("_Emit"), m.GetFloat("_Sheen")),
                            new Vector4(m.GetFloat("_DetailAmt"), scale, di, mode + 4 * pi), texScale);
            }
            if (countOnly) return null;
            if (src.subMeshCount != mats.Length) return null;

            // a mesh the importer has made unreadable is read through a copy
            var mesh = src.isReadable ? src : Readable(src);
            var pos = mesh.vertices;
            var nrm = mesh.normals;
            var uv = mesh.uv;
            var col = mesh.colors;
            var P = new List<Vector3>();
            var N = new List<Vector3>();
            var U = new List<Vector2>();
            var C = new List<Color>();
            var M1 = new List<Vector4>();
            var M2 = new List<Vector4>();
            var T = new List<int>();
            for (int s = 0; s < mesh.subMeshCount; s++)
            {
                var map = new Dictionary<int, int>();
                var p = props[s];
                foreach (int v in mesh.GetTriangles(s))
                {
                    if (!map.TryGetValue(v, out int at))
                    {
                        at = map[v] = P.Count;
                        P.Add(pos[v]);
                        N.Add(nrm.Length > 0 ? nrm[v] : Vector3.up);
                        U.Add((uv.Length > 0 ? uv[v] : Vector2.zero) * p.uvScale);
                        var c = col.Length > 0 ? col[v] : Color.white;
                        // the tint multiplies the colour after it's turned linear, so do the same here and turn it back
                        C.Add(new Color(Mathf.LinearToGammaSpace(Mathf.GammaToLinearSpace(c.r) * p.tint.r),
                                        Mathf.LinearToGammaSpace(Mathf.GammaToLinearSpace(c.g) * p.tint.g),
                                        Mathf.LinearToGammaSpace(Mathf.GammaToLinearSpace(c.b) * p.tint.b), c.a));
                        M1.Add(p.m1);
                        M2.Add(p.m2);
                    }
                    T.Add(at);
                }
            }
            if (mesh != src) Object.DestroyImmediate(mesh);
            return Pack(P, N, U, C, M1, M2, T, src.bounds);
        }

        [StructLayout(LayoutKind.Sequential)]
        struct Vtx
        {
            public Vector3 p;
            public short nx, ny, nz, nw;
            public Color32 c;
            public ushort u, v;
            public Color32 m1;   // shine, metal, glow / 2, fluffy rim
            public ushort amt, scale, detail, mode;
        }
        static short S(float f) => (short)Mathf.RoundToInt(Mathf.Clamp(f, -1, 1) * 32767);
        static ushort H(float f) => Mathf.FloatToHalf(f);
        static byte B(float f) => (byte)Mathf.RoundToInt(Mathf.Clamp01(f) * 255);

        /// <summary>40 bytes a vertex: full positions, 16-bit normals, 8-bit colours and settings, half-float UVs and detail.</summary>
        static Mesh Pack(List<Vector3> P, List<Vector3> N, List<Vector2> U, List<Color> C, List<Vector4> M1, List<Vector4> M2, List<int> T, Bounds bounds)
        {
            var v = new Vtx[P.Count];
            for (int i = 0; i < v.Length; i++)
            {
                var n = N[i].normalized;
                var c = C[i];
                v[i] = new Vtx
                {
                    p = P[i], nx = S(n.x), ny = S(n.y), nz = S(n.z), c = new Color32(B(c.r), B(c.g), B(c.b), B(c.a)), u = H(U[i].x), v = H(U[i].y),
                    m1 = new Color32(B(M1[i].x), B(M1[i].y), B(M1[i].z / 2), B(M1[i].w)), amt = H(M2[i].x), scale = H(M2[i].y), detail = H(M2[i].z), mode = H(M2[i].w),
                };
            }
            var o = new Mesh();
            o.SetVertexBufferParams(v.Length,
                                    new VertexAttributeDescriptor(VertexAttribute.Position, VertexAttributeFormat.Float32, 3),
                                    new VertexAttributeDescriptor(VertexAttribute.Normal, VertexAttributeFormat.SNorm16, 4),
                                    new VertexAttributeDescriptor(VertexAttribute.Color, VertexAttributeFormat.UNorm8, 4),
                                    new VertexAttributeDescriptor(VertexAttribute.TexCoord0, VertexAttributeFormat.Float16, 2),
                                    new VertexAttributeDescriptor(VertexAttribute.TexCoord1, VertexAttributeFormat.UNorm8, 4),
                                    new VertexAttributeDescriptor(VertexAttribute.TexCoord2, VertexAttributeFormat.Float16, 4));
            o.SetVertexBufferData(v, 0, 0, v.Length);
            bool small = v.Length <= 65535;
            o.SetIndexBufferParams(T.Count, small ? IndexFormat.UInt16 : IndexFormat.UInt32);
            if (small)
            {
                var idx = new ushort[T.Count];
                for (int i = 0; i < idx.Length; i++) idx[i] = (ushort)T[i];
                o.SetIndexBufferData(idx, 0, 0, idx.Length);
            }
            else o.SetIndexBufferData(T, 0, 0, T.Count);
            o.subMeshCount = 1;
            o.SetSubMesh(0, new SubMeshDescriptor(0, T.Count) { bounds = bounds, vertexCount = v.Length }, MeshUpdateFlags.DontRecalculateBounds);
            o.bounds = bounds;
            o.UploadMeshData(true);
            return o;
        }

        static Mesh Readable(Mesh src)
        {
            // copying through the GPU's buffers works whatever the importer's Read/Write setting
            var o = new Mesh();
            using (var data = Mesh.AcquireReadOnlyMeshData(src))
                Mesh.ApplyAndDisposeWritableMeshData(Copy(data[0], src), o);
            o.bounds = src.bounds;
            return o;
        }
        static Mesh.MeshDataArray Copy(Mesh.MeshData d, Mesh src)
        {
            var w = Mesh.AllocateWritableMeshData(1);
            var o = w[0];
            var attrs = src.GetVertexAttributes();
            o.SetVertexBufferParams(d.vertexCount, attrs);
            for (int s = 0; s < d.vertexBufferCount; s++) o.GetVertexData<byte>(s).CopyFrom(d.GetVertexData<byte>(s));
            o.SetIndexBufferParams(d.GetIndexData<byte>().Length / (d.indexFormat == UnityEngine.Rendering.IndexFormat.UInt16 ? 2 : 4), d.indexFormat);
            o.GetIndexData<byte>().CopyFrom(d.GetIndexData<byte>());
            o.subMeshCount = d.subMeshCount;
            for (int s = 0; s < d.subMeshCount; s++) o.SetSubMesh(s, d.GetSubMesh(s), UnityEngine.Rendering.MeshUpdateFlags.DontRecalculateBounds);
            return w;
        }

        static int Index(List<Texture2D> list, Texture2D t)
        {
            if (!t) return -1;
            int i = list.IndexOf(t);
            if (i >= 0) return i;
            list.Add(t);
            return list.Count - 1;
        }

        /// <summary>The coo material, with the textures the merged coos use gathered into two texture arrays.</summary>
        static Material Material()
        {
            const string mp = "Assets/Materials/Coo.mat";
            var m = AssetDatabase.LoadAssetAtPath<Material>(mp);
            if (!m)
            {
                m = new Material(Shader.Find("Highlands/Coo"));
                AssetDatabase.CreateAsset(m, mp);
            }
            m.shader = Shader.Find("Highlands/Coo");
            m.enableInstancing = true;
            m.SetTexture("_Details", Array(details, "Assets/Generated/CooDetails.asset", TextureFormat.R8, Color.gray));
            m.SetTexture("_Albedos", Array(pictures, "Assets/Generated/CooPictures.asset", TextureFormat.RGBA32, Color.white));
            m.SetColor("_Flash", Color.clear);
            EditorUtility.SetDirty(m);
            return m;
        }
        static Texture2DArray Array(List<Texture2D> list, string path, TextureFormat f, Color blank)
        {
            int n = Mathf.Max(1, list.Count);
            bool grey = f == TextureFormat.R8;   // detail textures are linear greys; the pictures are colour, in sRGB
            var a = new Texture2DArray(Size, Size, n, f, true, grey) { wrapMode = TextureWrapMode.Repeat, filterMode = FilterMode.Trilinear, anisoLevel = 4 };
            for (int i = 0; i < n; i++)
            {
                Color32[] px;
                if (i < list.Count)
                {
                    // the source file at our size, whatever the import settings say
                    var t = new Texture2D(2, 2, TextureFormat.RGBA32, false, true);
                    t.LoadImage(File.ReadAllBytes(AssetDatabase.GetAssetPath(list[i])));
                    px = Shrink(t);
                    Object.DestroyImmediate(t);
                }
                else
                {
                    px = new Color32[Size * Size];
                    for (int k = 0; k < px.Length; k++) px[k] = blank;
                }
                // each smaller mip a 2x2 average of the one above
                int s = Size;
                for (int mip = 0; mip < a.mipmapCount; mip++)
                {
                    if (grey)
                    {
                        var bytes = new byte[px.Length];
                        for (int k = 0; k < px.Length; k++) bytes[k] = px[k].r;
                        a.SetPixelData(bytes, mip, i);
                    }
                    else a.SetPixelData(px, mip, i);
                    if (s == 1) break;
                    int h = s / 2;
                    var next = new Color32[h * h];
                    for (int y = 0; y < h; y++)
                        for (int x = 0; x < h; x++)
                        {
                            Color32 c0 = px[2 * y * s + 2 * x], c1 = px[2 * y * s + 2 * x + 1], c2 = px[(2 * y + 1) * s + 2 * x], c3 = px[(2 * y + 1) * s + 2 * x + 1];
                            next[y * h + x] = new Color32((byte)((c0.r + c1.r + c2.r + c3.r) / 4), (byte)((c0.g + c1.g + c2.g + c3.g) / 4),
                                                          (byte)((c0.b + c1.b + c2.b + c3.b) / 4), (byte)((c0.a + c1.a + c2.a + c3.a) / 4));
                        }
                    px = next;
                    s = h;
                }
            }
            a.Apply(false, false);
            if (AssetDatabase.LoadAssetAtPath<Texture2DArray>(path)) AssetDatabase.DeleteAsset(path);
            AssetDatabase.CreateAsset(a, path);
            return a;
        }
        static Color32[] Shrink(Texture2D t)
        {
            var src = t.GetPixels32();
            int w = t.width, h = t.height;
            var o = new Color32[Size * Size];
            for (int y = 0; y < Size; y++)
                for (int x = 0; x < Size; x++)
                {
                    // a box filter over the source pixels under this one (the sources are square, 512 or 1024)
                    int x0 = x * w / Size, x1 = Mathf.Max(x0 + 1, (x + 1) * w / Size), y0 = y * h / Size, y1 = Mathf.Max(y0 + 1, (y + 1) * h / Size);
                    int r = 0, g = 0, b = 0, a = 0, n = 0;
                    for (int yy = y0; yy < y1; yy++)
                        for (int xx = x0; xx < x1; xx++)
                        {
                            var c = src[yy * w + xx];
                            r += c.r;
                            g += c.g;
                            b += c.b;
                            a += c.a;
                            n++;
                        }
                    o[y * Size + x] = new Color32((byte)(r / n), (byte)(g / n), (byte)(b / n), (byte)(a / n));
                }
            return o;
        }
    }
}
