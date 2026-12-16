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
            public string[] fromBones;
            public string toBone = "mixamorig:Hips";
            public float fullAbove = 0.40f;            // fraction of height
            public float hemSpan = 0.35f;              // fraction of height over which keepAtHem fades in
            public float keepAtHem = 0.25f;
        }

        [System.Serializable]
        class Config { public Rule[] rules; }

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
            var cfg = JsonUtility.FromJson<Config>(File.ReadAllText(jsonPath));
            if (cfg?.rules == null) return;
            var tex = new Texture2D(2, 2, TextureFormat.RGBA32, false);
            tex.LoadImage(File.ReadAllBytes(albedoPath));
            int tw = tex.width, th = tex.height;
            var px = tex.GetPixels32();
            Object.DestroyImmediate(tex);

            var hipsT = root.GetComponentsInChildren<Transform>(true).FirstOrDefault(t => t.name.EndsWith("Hips"));
            if (hipsT == null) return;
            Vector3 hips = root.transform.InverseTransformPoint(hipsT.position);

            foreach (var smr in root.GetComponentsInChildren<SkinnedMeshRenderer>(true))
            {
                var mesh = smr.sharedMesh;
                if (mesh == null) continue;
                var verts = mesh.vertices;
                var uv0 = new List<Vector2>();
                mesh.GetUVs(0, uv0);
                var weights = mesh.boneWeights;
                if (uv0.Count != verts.Length || weights.Length != verts.Length) continue;
                var boneIndex = new Dictionary<string, int>();
                for (int b = 0; b < smr.bones.Length; b++) if (smr.bones[b]) boneIndex[smr.bones[b].name] = b;

                var toRoot = root.transform.worldToLocalMatrix * smr.transform.localToWorldMatrix;
                var p = verts.Select(v => toRoot.MultiplyPoint3x4(v)).ToArray();
                float minY = p.Min(v => v.y), h = p.Max(v => v.y) - minY;

                foreach (var rule in cfg.rules)
                {
                    if (!boneIndex.TryGetValue(rule.toBone, out int to)) { Debug.LogWarning($"[CharacterSkinPostprocessor] no bone {rule.toBone}"); continue; }
                    var from = new HashSet<int>(rule.fromBones.Where(boneIndex.ContainsKey).Select(n => boneIndex[n]));
                    int changed = 0;
                    for (int i = 0; i < verts.Length; i++)
                    {
                        if (p[i].z > hips.z - rule.behindHips * h) continue;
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
                    Debug.Log($"[CharacterSkinPostprocessor] {Path.GetFileName(assetPath)} {smr.name}: rule '{rule.name}' re-weighted {changed} vertices to {rule.toBone}");
                }
                mesh.boneWeights = weights;
            }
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
