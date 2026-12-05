using System.Linq;
using UnityEditor;
using UnityEngine;

namespace Highlands.EditorTools
{
    /// <summary>Counts what drawing a coo costs: renderers, materials and triangles in each model. Highlands.EditorTools.Stats.Coos</summary>
    public static class Stats
    {
        public static void Coos()
        {
            var lib = AssetDatabase.LoadAssetAtPath<CooLibrary>("Assets/Resources/CooLibrary.asset");
            int n = 0, rends = 0, subs = 0, lods = 0;
            long tri0 = 0, tri1 = 0;
            var mats = new System.Collections.Generic.Dictionary<string, int>();
            foreach (var g in lib.models)
            {
                n++;
                var rs = g.GetComponentsInChildren<Renderer>(true);
                rends += rs.Length;
                if (g.GetComponent<LODGroup>() is LODGroup lg)
                {
                    lods++;
                    var l = lg.GetLODs();
                    foreach (var r in l[0].renderers) tri0 += Tris(r);
                    if (l.Length > 1) foreach (var r in l[1].renderers) tri1 += Tris(r);
                }
                foreach (var r in rs)
                {
                    subs += r.sharedMaterials.Length;
                    foreach (var m in r.sharedMaterials) if (m) mats[m.name] = mats.TryGetValue(m.name, out int c) ? c + 1 : 1;
                }
                if (n <= 3)
                    Debug.Log($"HIGHLANDS stats {g.name}: " + string.Join(", ", rs.Select(r => $"{r.name}[{r.sharedMaterials.Length} mats, {Tris(r)} tris]")));
            }
            Debug.Log($"HIGHLANDS stats {n} models, {rends} renderers ({rends / (float)n:0.0} each), {subs} material slots ({subs / (float)n:0.0} each), {lods} with LODs, " +
                      $"LOD0 {tri0 / n} tris avg, LOD1 {tri1 / n} tris avg");
            Debug.Log("HIGHLANDS stats materials: " + string.Join(", ", mats.OrderByDescending(x => x.Value).Select(x => $"{x.Key} {x.Value}")));
        }
        static int Tris(Renderer r)
        {
            var m = r is SkinnedMeshRenderer s ? s.sharedMesh : r.GetComponent<MeshFilter>()?.sharedMesh;
            return m ? m.triangles.Length / 3 : 0;
        }
    }
}
