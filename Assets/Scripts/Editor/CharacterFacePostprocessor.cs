using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEngine;

namespace SpinRivals.EditorTools
{
    /// <summary>
    /// Adds the face to an avatar FBX at import, so the rigged file from Mixamo is used exactly as downloaded
    /// (re-exporting a Mixamo skeleton from Blender changes its bone orientations and breaks the Humanoid avatar).
    ///
    /// For <c>Name.fbx</c> it needs two files next to it:
    /// - <c>Name_Face.json</c>: where the face cell sits, as fractions of the model's height (centreX, centreY, size).
    /// - <c>Name_FaceMask.png</c>: the face polygons drawn white in the body texture's UV space
    ///   (Tools/Faces/face_mask_from_uv.py).
    /// It writes UV1 on every mesh: xy = front projection into the face cell, z = 1 on face triangles.
    /// The shader "SpinRivals/Character" uses it. Steps: Docs/Styleguide/character-pipeline.md.
    /// </summary>
    public class CharacterFacePostprocessor : AssetPostprocessor
    {
        [System.Serializable]
        class FaceConfig
        {
            public float centreX;
            public float centreY;
            public float size;
        }

        public override uint GetVersion() => 4;

        void OnPreprocessModel()
        {
            if (!TryGetFiles(assetPath, out string json, out string mask)) return;
            context.DependsOnSourceAsset(json);
            context.DependsOnSourceAsset(mask);
        }

        void OnPostprocessModel(GameObject root)
        {
            if (!TryGetFiles(assetPath, out string jsonPath, out string maskPath)) return;
            var cfg = JsonUtility.FromJson<FaceConfig>(File.ReadAllText(jsonPath));
            var maskTex = new Texture2D(2, 2, TextureFormat.R8, false);
            maskTex.LoadImage(File.ReadAllBytes(maskPath));
            int mw = maskTex.width, mh = maskTex.height;
            var maskPx = maskTex.GetPixels32();
            Object.DestroyImmediate(maskTex);

            // Skinned meshes (a rigged Mixamo FBX) and plain meshes (a model that borrows another character's rig,
            // see CharacterRigTransfer) get the same face UVs.
            var targets = new List<(Mesh mesh, Transform tr, string name)>();
            foreach (var r in root.GetComponentsInChildren<SkinnedMeshRenderer>(true)) targets.Add((r.sharedMesh, r.transform, r.name));
            foreach (var f in root.GetComponentsInChildren<MeshFilter>(true)) targets.Add((f.sharedMesh, f.transform, f.name));
            foreach (var (mesh, meshTransform, meshName) in targets)
            {
                if (mesh == null) continue;
                var verts = mesh.vertices;
                var uv0 = new List<Vector2>();
                mesh.GetUVs(0, uv0);
                if (uv0.Count != verts.Length) continue;

                // Positions in the model's root space (Y up, the character faces +Z).
                var toRoot = root.transform.worldToLocalMatrix * meshTransform.localToWorldMatrix;
                var p = new Vector3[verts.Length];
                float minX = float.MaxValue, maxX = float.MinValue, minY = float.MaxValue, maxY = float.MinValue;
                for (int i = 0; i < verts.Length; i++)
                {
                    p[i] = toRoot.MultiplyPoint3x4(verts[i]);
                    minX = Mathf.Min(minX, p[i].x); maxX = Mathf.Max(maxX, p[i].x);
                    minY = Mathf.Min(minY, p[i].y); maxY = Mathf.Max(maxY, p[i].y);
                }
                float h = maxY - minY;
                float cx = (minX + maxX) * 0.5f + cfg.centreX * h;
                float cy = minY + cfg.centreY * h;
                float s = cfg.size * h;

                // Face triangles: the mask at the triangle's UV0 centre.
                var isFace = new bool[verts.Length];
                int faceTris = 0;
                for (int sub = 0; sub < mesh.subMeshCount; sub++)
                {
                    var tris = mesh.GetTriangles(sub);
                    for (int t = 0; t < tris.Length; t += 3)
                    {
                        Vector2 c = (uv0[tris[t]] + uv0[tris[t + 1]] + uv0[tris[t + 2]]) / 3f;
                        int x = Mathf.Clamp(Mathf.FloorToInt(Mathf.Repeat(c.x, 1f) * mw), 0, mw - 1);
                        int y = Mathf.Clamp(Mathf.FloorToInt(Mathf.Repeat(c.y, 1f) * mh), 0, mh - 1);
                        if (maskPx[y * mw + x].r < 128) continue;
                        isFace[tris[t]] = isFace[tris[t + 1]] = isFace[tris[t + 2]] = true;
                        faceTris++;
                    }
                }

                // Front projection: seen from the front (camera on +Z looking back), screen right is -X.
                var uv1 = new List<Vector3>(verts.Length);
                for (int i = 0; i < verts.Length; i++)
                    uv1.Add(new Vector3(0.5f - (p[i].x - cx) / s, 0.5f + (p[i].y - cy) / s, isFace[i] ? 1f : 0f));
                mesh.SetUVs(1, uv1);
                Debug.Log($"[CharacterFacePostprocessor] {Path.GetFileName(assetPath)} {meshName}: {faceTris} face triangles, " +
                          $"height {h:F3}, cell {s:F3} at ({cx:F3}, {cy:F3})");
            }
        }

        static bool TryGetFiles(string modelPath, out string json, out string mask)
        {
            string dir = Path.GetDirectoryName(modelPath);
            string name = Path.GetFileNameWithoutExtension(modelPath);
            json = Path.Combine(dir, name + "_Face.json").Replace('\\', '/');
            mask = Path.Combine(dir, name + "_FaceMask.png").Replace('\\', '/');
            return File.Exists(json) && File.Exists(mask);
        }
    }
}
