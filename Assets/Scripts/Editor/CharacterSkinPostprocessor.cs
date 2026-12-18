using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;

namespace SpinRivals.EditorTools
{
    /// <summary>
    /// Corrects auto-rig skin weights at import, so the Mixamo FBX stays exactly as downloaded.
    ///
    /// Mixamo's auto-skinning weights a long cloak or tail to the thigh bones, so it stretches with every stride.
    /// For <c>Name.fbx</c>, <c>Name_Skin.json</c> lists rules; each picks vertices by their albedo colour
    /// (<c>Name_Albedo.png</c> at the vertex's UV0) and by sitting behind the hips, then moves their weight from
    /// <c>fromBones</c> to <c>toBone</c>. Above <c>fullAbove</c> (fraction of the model's height) all of it moves;
    /// towards the hem a share up to <c>keepAtHem</c> stays, so the legs don't push through the cloth.
    /// Steps: Docs/Styleguide/character-pipeline.md.
    /// </summary>
    public class CharacterSkinPostprocessor : AssetPostprocessor
    {
        [System.Serializable]
        class Rule
        {
            public string name;
            public float colourMaxSaturation = 0.08f; // max(rgb) - min(rgb), 0..1
            public float colourMinValue = 0.25f;
            public float colourMaxValue = 0.85f;
            public float behindHips = 0.05f;           // fraction of height behind the Hips bone (-Z)
            public float frontOfHips = -1f;            // if 0 or more: pick vertices this far in FRONT of the hips instead
            public float maxHalfWidth = 1f;            // fraction of height from the hips' centre line (sideways)
            public float minHalfWidth = 0f;            // vertices nearer the centre line than this are left alone
            public float minAbove = 0f;                // fraction of height; vertices below are left alone
            public string[] fromBones;
            public string toBone = "mixamorig:Hips";
            public float fullAbove = 0.40f;            // fraction of height
            public float hemSpan = 0.35f;              // fraction of height over which keepAtHem fades in
            public float keepAtHem = 0.25f;
        }

        [System.Serializable]
        class Config
        {
            public Rule[] rules;
            // Blend the bone weights of fur-coloured vertices with their neighbours (positions welded across UV seams) this
            // many times, below the hips: where a rule moved one vertex and not the one next to it, the cloth tore open.
            public int smoothFur = 0;
            public float smoothMaxSaturation = 0.1f;
        }

        public override uint GetVersion() => 1;

        void OnPreprocessModel()
        {
            if (!TryGetFiles(assetPath, out string json, out string albedo)) return;
            context.DependsOnSourceAsset(json);
            context.DependsOnSourceAsset(albedo);
        }

        void OnPostprocessModel(GameObject root)
        {
            if (!TryGetFiles(assetPath, out string jsonPath, out string albedoPath)) return;
            var hipsT = root.GetComponentsInChildren<Transform>(true).FirstOrDefault(t => t.name.EndsWith("Hips"));
            if (hipsT == null) return;
            foreach (var smr in root.GetComponentsInChildren<SkinnedMeshRenderer>(true))
            {
                if (smr.sharedMesh == null) continue;
                var toRoot = root.transform.worldToLocalMatrix * smr.transform.localToWorldMatrix;
                ApplyRules(jsonPath, albedoPath, smr.sharedMesh, smr.bones, toRoot,
                           root.transform.InverseTransformPoint(hipsT.position), $"{Path.GetFileName(assetPath)} {smr.name}");
            }
        }

        /// <summary>
        /// Applies the rules of a <c>_Skin.json</c> to a skinned mesh. Also used for a mesh that borrows another
        /// character's rig (CharacterPrefabBuilder, RigDonor), which is built after import.
        /// </summary>
        /// <param name="toRoot">mesh space to the model's root space (Y up, facing +Z)</param>
        /// <param name="hips">the Hips bone in root space</param>
        public static void ApplyRules(string jsonPath, string albedoPath, Mesh mesh, Transform[] bones, Matrix4x4 toRoot, Vector3 hips, string label)
        {
            var cfg = JsonUtility.FromJson<Config>(File.ReadAllText(jsonPath));
            if (cfg?.rules == null) return;
            var tex = new Texture2D(2, 2, TextureFormat.RGBA32, false);
            tex.LoadImage(File.ReadAllBytes(albedoPath));
            int tw = tex.width, th = tex.height;
            var px = tex.GetPixels32();
            Object.DestroyImmediate(tex);

            var verts = mesh.vertices;
            var uv0 = new List<Vector2>();
            mesh.GetUVs(0, uv0);
            var weights = mesh.boneWeights;
            if (uv0.Count != verts.Length || weights.Length != verts.Length) return;
            var boneIndex = new Dictionary<string, int>();
            for (int b = 0; b < bones.Length; b++) if (bones[b]) boneIndex[bones[b].name] = b;

            var p = verts.Select(v => toRoot.MultiplyPoint3x4(v)).ToArray();
            float minY = p.Min(v => v.y), h = p.Max(v => v.y) - minY;

            foreach (var rule in cfg.rules)
            {
                if (!boneIndex.TryGetValue(rule.toBone, out int to)) { Debug.LogWarning($"[CharacterSkinPostprocessor] no bone {rule.toBone}"); continue; }
                var from = new HashSet<int>(rule.fromBones.Where(boneIndex.ContainsKey).Select(n => boneIndex[n]));
                int changed = 0;
                for (int i = 0; i < verts.Length; i++)
                {
                    if (rule.frontOfHips >= 0f) { if (p[i].z < hips.z + rule.frontOfHips * h) continue; }
                    else if (p[i].z > hips.z - rule.behindHips * h) continue;
                    if (Mathf.Abs(p[i].x - hips.x) > rule.maxHalfWidth * h) continue;
                    if (Mathf.Abs(p[i].x - hips.x) < rule.minHalfWidth * h) continue;
                    if ((p[i].y - minY) / h < rule.minAbove) continue;
                    var uv = uv0[i];
                    var c = px[Mathf.Clamp(Mathf.FloorToInt(Mathf.Repeat(uv.y, 1f) * th), 0, th - 1) * tw +
                               Mathf.Clamp(Mathf.FloorToInt(Mathf.Repeat(uv.x, 1f) * tw), 0, tw - 1)];
                    float mx = Mathf.Max(c.r, c.g, c.b) / 255f, mn = Mathf.Min(c.r, c.g, c.b) / 255f;
                    if (mx - mn > rule.colourMaxSaturation || mx < rule.colourMinValue || mx > rule.colourMaxValue) continue;

                    var w = ToDict(weights[i]);
                    float y = (p[i].y - minY) / h;
                    float keep = rule.keepAtHem * Mathf.Clamp01((rule.fullAbove - y) / rule.hemSpan);
                    float moved = 0f;
                    foreach (int b in w.Keys.Where(from.Contains).ToList())
                    {
                        moved += w[b] * (1f - keep);
                        w[b] *= keep;
                    }
                    if (moved <= 0f) continue;
                    w[to] = (w.TryGetValue(to, out float old) ? old : 0f) + moved;
                    weights[i] = FromDict(w);
                    changed++;
                }
                Debug.Log($"[CharacterSkinPostprocessor] {label}: rule '{rule.name}' re-weighted {changed} vertices to {rule.toBone}");
            }
            if (cfg.smoothFur > 0) SmoothFur(cfg, mesh, p, uv0, px, tw, th, hips, weights, label);
            mesh.boneWeights = weights;
        }

        static void SmoothFur(Config cfg, Mesh mesh, Vector3[] p, List<Vector2> uv0, Color32[] px, int tw, int th,
                              Vector3 hips, BoneWeight[] weights, string label)
        {
            // Weld by position: Tripo splits the mesh at every UV seam.
            var key = new Dictionary<Vector3Int, int>();
            var group = new int[p.Length];
            for (int i = 0; i < p.Length; i++)
            {
                var k = Vector3Int.RoundToInt(p[i] * 10000f);
                if (!key.TryGetValue(k, out int g)) { g = key.Count; key[k] = g; }
                group[i] = g;
            }
            int G = key.Count;
            var fur = new bool[G];
            for (int i = 0; i < p.Length; i++)
            {
                if (p[i].y > hips.y) continue;
                var uv = uv0[i];
                var c = px[Mathf.Clamp(Mathf.FloorToInt(Mathf.Repeat(uv.y, 1f) * th), 0, th - 1) * tw +
                           Mathf.Clamp(Mathf.FloorToInt(Mathf.Repeat(uv.x, 1f) * tw), 0, tw - 1)];
                float sat = (Mathf.Max(c.r, c.g, c.b) - Mathf.Min(c.r, c.g, c.b)) / 255f;
                if (sat <= cfg.smoothMaxSaturation) fur[group[i]] = true;
            }
            var adj = new HashSet<int>[G];
            for (int g = 0; g < G; g++) adj[g] = new HashSet<int>();
            var tris = mesh.triangles;
            for (int t = 0; t < tris.Length; t += 3)
                for (int e = 0; e < 3; e++)
                {
                    int a = group[tris[t + e]], b = group[tris[t + (e + 1) % 3]];
                    if (a != b) { adj[a].Add(b); adj[b].Add(a); }
                }
            var gw = new Dictionary<int, float>[G];
            for (int i = 0; i < p.Length; i++) if (gw[group[i]] == null) gw[group[i]] = ToDict(weights[i]);
            int n = 0; for (int g = 0; g < G; g++) if (fur[g]) n++;
            for (int it = 0; it < cfg.smoothFur; it++)
            {
                var next = (Dictionary<int, float>[])gw.Clone();
                for (int g = 0; g < G; g++)
                {
                    if (!fur[g] || adj[g].Count == 0) continue;
                    var d = new Dictionary<int, float>();
                    foreach (var kv in gw[g]) d[kv.Key] = 0.5f * kv.Value;
                    float share = 0.5f / adj[g].Count;
                    foreach (int o in adj[g])
                        foreach (var kv in gw[o]) d[kv.Key] = (d.TryGetValue(kv.Key, out float v) ? v : 0f) + share * kv.Value;
                    next[g] = d;
                }
                gw = next;
            }
            for (int i = 0; i < p.Length; i++) if (fur[group[i]]) weights[i] = FromDict(gw[group[i]]);
            Debug.Log($"[CharacterSkinPostprocessor] {label}: smoothed the weights of {n} fur points below the hips, {cfg.smoothFur} passes");
        }

        static Dictionary<int, float> ToDict(BoneWeight b)
        {
            var d = new Dictionary<int, float>();
            void Add(int i, float w) { if (w > 0f) d[i] = (d.TryGetValue(i, out float o) ? o : 0f) + w; }
            Add(b.boneIndex0, b.weight0); Add(b.boneIndex1, b.weight1); Add(b.boneIndex2, b.weight2); Add(b.boneIndex3, b.weight3);
            return d;
        }

        static BoneWeight FromDict(Dictionary<int, float> d)
        {
            var top = d.Where(kv => kv.Value > 1e-4f).OrderByDescending(kv => kv.Value).Take(4).ToList();
            float sum = top.Sum(kv => kv.Value);
            var bw = new BoneWeight();
            for (int k = 0; k < top.Count; k++)
            {
                float w = top[k].Value / sum;
                switch (k)
                {
                    case 0: bw.boneIndex0 = top[k].Key; bw.weight0 = w; break;
                    case 1: bw.boneIndex1 = top[k].Key; bw.weight1 = w; break;
                    case 2: bw.boneIndex2 = top[k].Key; bw.weight2 = w; break;
                    case 3: bw.boneIndex3 = top[k].Key; bw.weight3 = w; break;
                }
            }
            return bw;
        }

        static bool TryGetFiles(string modelPath, out string json, out string albedo)
        {
            string dir = Path.GetDirectoryName(modelPath);
            string name = Path.GetFileNameWithoutExtension(modelPath);
            json = Path.Combine(dir, name + "_Skin.json").Replace('\\', '/');
            albedo = Path.Combine(dir, name + "_Albedo.png").Replace('\\', '/');
            return File.Exists(json) && File.Exists(albedo);
        }
    }
}
