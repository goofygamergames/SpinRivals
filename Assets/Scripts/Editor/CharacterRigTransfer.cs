using System.Collections.Generic;
using UnityEditor;
using UnityEngine;

namespace SpinRivals.EditorTools
{
    /// <summary>
    /// Gives a plain (unrigged) character model the rig of another character, inside Unity, so the donor's Mixamo FBX
    /// stays exactly as downloaded (Docs/Styleguide/character-pipeline.md, "One Mixamo rig for every battle ruler").
    ///
    /// Both models must be the same character pose and size (A-pose, feet at 0, facing +Z); they are matched by their
    /// bounds. Every vertex of the new mesh takes the bone weights of the nearest donor vertices that face the same way
    /// (so a cloak vertex does not pick up a leg behind it), and the mesh is moved into the donor's mesh space so the
    /// donor's bones and bind poses fit it. The donor's skin fixes (<c>Name_Skin.json</c>) come along with its weights.
    /// </summary>
    public static class CharacterRigTransfer
    {
        const int Neighbours = 4;

        public static Mesh Transfer(GameObject model, GameObject donorModel, string meshAssetPath, CharacterJointFit.Result fit = null)
        {
            var mf = model.GetComponentInChildren<MeshFilter>();
            var smr = donorModel.GetComponentInChildren<SkinnedMeshRenderer>();
            if (mf == null) throw new System.Exception($"{model.name}: no plain mesh to rig");
            if (smr == null) throw new System.Exception($"{donorModel.name}: no skinned mesh to take the rig from");
            var src = mf.sharedMesh;
            var donor = smr.sharedMesh;

            // Both meshes in their model's root space (Y up, facing +Z).
            var toRootN = model.transform.worldToLocalMatrix * mf.transform.localToWorldMatrix;
            var toRootD = donorModel.transform.worldToLocalMatrix * smr.transform.localToWorldMatrix;
            var nv = src.vertices; var nn = src.normals;
            var dv = donor.vertices; var dn = donor.normals; var dw = donor.boneWeights;
            var pN = new Vector3[nv.Length]; var qN = new Vector3[nv.Length];
            for (int i = 0; i < nv.Length; i++) { pN[i] = toRootN.MultiplyPoint3x4(nv[i]); qN[i] = toRootN.MultiplyVector(nn[i]).normalized; }
            var pD = new Vector3[dv.Length]; var qD = new Vector3[dv.Length];
            for (int i = 0; i < dv.Length; i++) { pD[i] = toRootD.MultiplyPoint3x4(dv[i]); qD[i] = toRootD.MultiplyVector(dn[i]).normalized; }

            // Match by bounds: same height, feet on the same floor, same centre line (the donor as built, before fitting).
            Bounds bN = Bound(pN), bD = Bound(pD);
            if (fit != null)
            {
                // Pose the donor mesh onto the fitted skeleton, so its arms and legs lie where this model's are.
                for (int i = 0; i < pD.Length; i++)
                {
                    var b = dw[i];
                    var m = Blend(fit.Deform, b);
                    pD[i] = m.MultiplyPoint3x4(pD[i]);
                    qD[i] = m.MultiplyVector(qD[i]).normalized;
                }
            }
            float k = bD.size.y / bN.size.y;
            var shift = new Vector3(bD.center.x - bN.center.x * k, bD.min.y - bN.min.y * k, bD.center.z - bN.center.z * k);
            for (int i = 0; i < pN.Length; i++) pN[i] = pN[i] * k + shift;
            Debug.Log($"[CharacterRigTransfer] {model.name} -> {donorModel.name}: scale {k:F4}, height {bD.size.y:F3}, " +
                      $"new {nv.Length} verts, donor {dv.Length} verts");

            // Bone weights from the nearest donor vertices facing the same way.
            var weights = new BoneWeight[nv.Length];
            var bestI = new int[Neighbours]; var bestD = new float[Neighbours];
            float maxDist = 0f, sumDist = 0f;
            for (int i = 0; i < pN.Length; i++)
            {
                for (int n = 0; n < Neighbours; n++) { bestI[n] = -1; bestD[n] = float.MaxValue; }
                for (int j = 0; j < pD.Length; j++)
                {
                    float d = (pD[j] - pN[i]).sqrMagnitude;
                    if (d >= bestD[Neighbours - 1]) continue;
                    float facing = Vector3.Dot(qN[i], qD[j]);
                    d *= 1f + 3f * (1f - facing);           // facing away costs up to 7x the distance
                    if (d >= bestD[Neighbours - 1]) continue;
                    int at = Neighbours - 1;
                    while (at > 0 && bestD[at - 1] > d) { bestD[at] = bestD[at - 1]; bestI[at] = bestI[at - 1]; at--; }
                    bestD[at] = d; bestI[at] = j;
                }
                float near = Mathf.Sqrt((pD[bestI[0]] - pN[i]).sqrMagnitude);
                maxDist = Mathf.Max(maxDist, near); sumDist += near;
                var acc = new Dictionary<int, float>();
                float total = 0f;
                for (int n = 0; n < Neighbours; n++)
                {
                    if (bestI[n] < 0) continue;
                    float w = 1f / (Mathf.Sqrt(bestD[n]) + 1e-4f);
                    var b = dw[bestI[n]];
                    Add(acc, b.boneIndex0, b.weight0 * w); Add(acc, b.boneIndex1, b.weight1 * w);
                    Add(acc, b.boneIndex2, b.weight2 * w); Add(acc, b.boneIndex3, b.weight3 * w);
                    total += w;
                }
                var top = new List<KeyValuePair<int, float>>(acc);
                top.Sort((a, c) => c.Value.CompareTo(a.Value));
                float sum = 0f; for (int t = 0; t < Mathf.Min(4, top.Count); t++) sum += top[t].Value;
                var bw = new BoneWeight();
                if (top.Count > 0) { bw.boneIndex0 = top[0].Key; bw.weight0 = top[0].Value / sum; }
                if (top.Count > 1) { bw.boneIndex1 = top[1].Key; bw.weight1 = top[1].Value / sum; }
                if (top.Count > 2) { bw.boneIndex2 = top[2].Key; bw.weight2 = top[2].Value / sum; }
                if (top.Count > 3) { bw.boneIndex3 = top[3].Key; bw.weight3 = top[3].Value / sum; }
                weights[i] = bw;
            }
            Debug.Log($"[CharacterRigTransfer] nearest donor vertex: mean {sumDist / pN.Length:F4}, max {maxDist:F4} (model height {bD.size.y:F3})");

            // The new mesh in the donor's mesh space, so the donor's bind poses fit it.
            var toMeshD = toRootD.inverse;
            var outV = new Vector3[nv.Length]; var outN = new Vector3[nv.Length];
            for (int i = 0; i < nv.Length; i++)
            {
                outV[i] = toMeshD.MultiplyPoint3x4(pN[i]);
                outN[i] = toMeshD.MultiplyVector(qN[i]).normalized;
            }
            var mesh = new Mesh { name = System.IO.Path.GetFileNameWithoutExtension(meshAssetPath) };
            mesh.indexFormat = src.indexFormat;
            mesh.vertices = outV;
            mesh.normals = outN;
            for (int ch = 0; ch < 4; ch++)
            {
                var uv = new List<Vector3>();
                src.GetUVs(ch, uv);
                if (uv.Count == nv.Length) mesh.SetUVs(ch, uv);
            }
            mesh.subMeshCount = src.subMeshCount;
            for (int s = 0; s < src.subMeshCount; s++) mesh.SetTriangles(src.GetTriangles(s), s);
            mesh.boneWeights = weights;
            mesh.bindposes = fit != null ? fit.BindPoses : donor.bindposes;
            mesh.RecalculateTangents();
            mesh.RecalculateBounds();

            AssetDatabase.DeleteAsset(meshAssetPath);
            AssetDatabase.CreateAsset(mesh, meshAssetPath);
            AssetDatabase.SaveAssets();
            return mesh;
        }

        static Matrix4x4 Blend(Matrix4x4[] m, BoneWeight b)
        {
            var r = new Matrix4x4();
            void Acc(int i, float w) { if (w <= 0f) return; for (int k = 0; k < 16; k++) r[k] += m[i][k] * w; }
            Acc(b.boneIndex0, b.weight0); Acc(b.boneIndex1, b.weight1); Acc(b.boneIndex2, b.weight2); Acc(b.boneIndex3, b.weight3);
            return r;
        }

        public static Bounds DonorBounds(GameObject donorModel)
        {
            var smr = donorModel.GetComponentInChildren<SkinnedMeshRenderer>();
            var toRoot = donorModel.transform.worldToLocalMatrix * smr.transform.localToWorldMatrix;
            var v = smr.sharedMesh.vertices;
            var p = new Vector3[v.Length];
            for (int i = 0; i < v.Length; i++) p[i] = toRoot.MultiplyPoint3x4(v[i]);
            return Bound(p);
        }

        static void Add(Dictionary<int, float> acc, int bone, float w)
        {
            if (w <= 0f) return;
            acc.TryGetValue(bone, out float v);
            acc[bone] = v + w;
        }

        static Bounds Bound(Vector3[] p)
        {
            var b = new Bounds(p[0], Vector3.zero);
            foreach (var v in p) b.Encapsulate(v);
            return b;
        }
    }
}
