using System.Collections.Generic;
using System.IO;
using SpinRivals.Characters;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;

namespace SpinRivals.EditorTools
{
    /// <summary>
    /// Builds Assets/Scenes/Dev/AllRulersLineup.unity: every ruler of the roster, the battle versions on a riser at the
    /// back and the small world versions in front (plus the base ruler), each with its name, and a FaceLineupCycler that
    /// steps all of them through the sixteen expressions together (the talking mouths included).
    /// Batch: CharacterPrefabBuilder.BuildRulersBatch builds the prefabs and then this scene.
    /// </summary>
    public static class AllRulersLineupBuilder
    {
        public const string ScenePath = "Assets/Scenes/Dev/AllRulersLineup.unity";

        // Roster order (Docs/GameDesign/ruler-avatars.md): file prefix and the name shown.
        static readonly (string key, string label)[] Roster =
        {
            ("Elara", "Queen Elara"), ("Gunna", "Gunna Ironbraid"), ("Matilde", "Queen Mother Matilde"),
            ("Fenna", "Queen Fenna"), ("Penny", "Baroness Penny"), ("Aldric", "The Young King"),
            ("Rorik", "Lord Rorik"), ("Barnabus", "King Barnabus"), ("Mortimer", "Mortimer the Sly"), ("Tarn", "Chief Tarn"),
        };

        // The world version stands at this fraction of the battle version's height (about 2.5 against 6 heads, but kept
        // readable next to them).
        const float WorldScale = 0.6f;

        static string BattlePrefab(string key) => key == "Tarn" ? "Tarn_Battle_Nose" : $"{key}_Battle";

        [MenuItem("Spin Rivals/Characters/Build All Rulers Lineup Scene")]
        public static void Build()
        {
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            var lightGo = new GameObject("Sun");
            var light = lightGo.AddComponent<Light>();
            light.type = LightType.Directional; light.intensity = 1.6f; light.shadows = LightShadows.Soft;
            lightGo.transform.rotation = Quaternion.Euler(40f, 150f, 0f);
            RenderSettings.ambientMode = AmbientMode.Trilight;
            RenderSettings.ambientSkyColor = new Color(0.75f, 0.78f, 0.85f);
            RenderSettings.ambientEquatorColor = new Color(0.6f, 0.58f, 0.55f);
            RenderSettings.ambientGroundColor = new Color(0.35f, 0.32f, 0.3f);

            var font = Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf");
            TextMesh Label(string text, Vector3 pos, float size, Transform parent)
            {
                var go = new GameObject($"Label {text}");
                go.transform.SetParent(parent, false);
                go.transform.position = pos;
                go.transform.rotation = Quaternion.Euler(0f, 180f, 0f);
                var tm = go.AddComponent<TextMesh>();
                tm.text = text; tm.font = font; tm.fontSize = 64; tm.characterSize = size;
                tm.anchor = TextAnchor.LowerCenter; tm.alignment = TextAlignment.Center;
                tm.color = new Color(0.15f, 0.15f, 0.15f);
                go.GetComponent<MeshRenderer>().sharedMaterial = font.material;
                return tm;
            }
            GameObject Load(string prefab) => AssetDatabase.LoadAssetAtPath<GameObject>($"Assets/Prefabs/Characters/{prefab}.prefab");

            var probe = (GameObject)PrefabUtility.InstantiatePrefab(Load(BattlePrefab("Elara")));
            float H = probe.GetComponentInChildren<SkinnedMeshRenderer>().bounds.size.y;
            Object.DestroyImmediate(probe);
            float spacing = 0.62f * H, riserY = 0.25f * H, backZ = -0.9f * H;

            var root = new GameObject("Lineup").transform;
            var riser = GameObject.CreatePrimitive(PrimitiveType.Cube);
            riser.name = "Riser";
            riser.transform.SetParent(root, false);
            riser.transform.localScale = new Vector3(spacing * (Roster.Length + 1), riserY, 0.7f * H);
            riser.transform.localPosition = new Vector3(0f, riserY / 2f, backZ);

            var faces = new List<FaceController>();
            void Place(string prefab, Vector3 pos, float scale, string label, bool labelAbove)
            {
                var p = Load(prefab);
                if (p == null) { Debug.LogWarning($"[AllRulersLineupBuilder] missing prefab {prefab}, left out"); return; }
                var ch = (GameObject)PrefabUtility.InstantiatePrefab(p, root);
                ch.transform.position = pos; ch.transform.rotation = Quaternion.identity; ch.transform.localScale = Vector3.one * scale;
                if (ch.TryGetComponent(out Animator a)) a.enabled = false;
                var f = ch.GetComponent<FaceController>(); f.SetExpression(FaceExpression.Idle); faces.Add(f);
                float h = H * scale;
                Label(label, pos + (labelAbove ? new Vector3(0f, 1.03f * h, 0f) : new Vector3(0f, -0.12f * H, 0.25f * H)), 0.011f * H, ch.transform);
            }
            float mid = (Roster.Length - 1) / 2f;
            for (int i = 0; i < Roster.Length; i++)
            {
                float x = (mid - i) * spacing;
                Place(BattlePrefab(Roster[i].key), new Vector3(x, riserY, backZ), 1f, Roster[i].label, true);
                Place($"{Roster[i].key}_World", new Vector3(x, 0f, 0f), WorldScale, Roster[i].label, false);
            }
            Place("Base_World", new Vector3((mid + 1.2f) * spacing, 0f, 0f), WorldScale, "Base ruler", false);

            var camGo = new GameObject("Main Camera") { tag = "MainCamera" };
            var cam = camGo.AddComponent<Camera>();
            cam.clearFlags = CameraClearFlags.SolidColor; cam.backgroundColor = new Color(0.81f, 0.81f, 0.81f);
            cam.fieldOfView = 24f; cam.nearClipPlane = 0.05f;
            camGo.transform.position = new Vector3(0f, 1.0f * H, 8.6f * H);
            camGo.transform.LookAt(new Vector3(0f, 0.68f * H, backZ / 2f));
            camGo.AddComponent<AudioListener>();

            var cyclerGo = new GameObject("Face Cycler");
            var cycler = cyclerGo.AddComponent<FaceLineupCycler>();
            var exprLabel = Label("1/16  Idle", new Vector3(0f, 1.22f * H + riserY, backZ - 0.3f * H), 0.016f * H, cyclerGo.transform);
            exprLabel.color = new Color(0.1f, 0.1f, 0.35f);
            var so = new SerializedObject(cycler);
            var arr = so.FindProperty("faces");
            arr.arraySize = faces.Count;
            for (int i = 0; i < faces.Count; i++) arr.GetArrayElementAtIndex(i).objectReferenceValue = faces[i];
            so.FindProperty("expressionLabel").objectReferenceValue = exprLabel;
            so.ApplyModifiedPropertiesWithoutUndo();

            Directory.CreateDirectory(Path.GetDirectoryName(ScenePath));
            EditorSceneManager.SaveScene(scene, ScenePath);
            Debug.Log($"[AllRulersLineupBuilder] saved {ScenePath} with {faces.Count} rulers");

            string outDir = Path.GetFullPath("Logs/CharacterChecks/AllRulersLineup");
            Directory.CreateDirectory(outDir);
            void Shot(string file, int w, int h)
            {
                var rt = RenderTexture.GetTemporary(w, h, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB, 4);
                cam.targetTexture = rt; cam.Render(); RenderTexture.active = rt;
                var tex = new Texture2D(w, h, TextureFormat.RGB24, false);
                tex.ReadPixels(new Rect(0, 0, w, h), 0, 0); tex.Apply();
                RenderTexture.active = null; cam.targetTexture = null; RenderTexture.ReleaseTemporary(rt);
                File.WriteAllBytes(Path.Combine(outDir, file), tex.EncodeToPNG()); // file may include a subfolder
                Object.DestroyImmediate(tex);
            }
            foreach (var e in new[] { FaceExpression.Idle, FaceExpression.Happy, FaceExpression.Cheer, FaceExpression.Fury, FaceExpression.Talk })
            {
                foreach (var f in faces) f.SetExpression(e);
                exprLabel.text = e.ToString();
                Shot($"lineup-{(int)e:00}-{e}.png", 3200, 1400);
            }
            // Head close-ups of every ruler at a few expressions.
            var camPos = camGo.transform.position; var camRot = camGo.transform.rotation;
            cam.fieldOfView = 20f;
            string headDir = Path.Combine(outDir, "heads");
            Directory.CreateDirectory(headDir);
            for (int i = 0; i < faces.Count; i++)
            {
                var head = faces[i].GetComponent<Animator>().GetBoneTransform(HumanBodyBones.Head);
                float s = faces[i].transform.localScale.y;
                var target = new Vector3(faces[i].transform.position.x, head.position.y + 0.09f * H * s, faces[i].transform.position.z);
                camGo.transform.position = target + new Vector3(0f, 0.02f * H * s, 1.3f * H * s);
                camGo.transform.LookAt(target);
                foreach (var e in new[] { FaceExpression.Idle, FaceExpression.Cheer, FaceExpression.Talk, FaceExpression.Worried })
                {
                    faces[i].SetExpression(e);
                    Shot($"heads/{i + 1:00}-{faces[i].name.Replace("(Clone)", "")}-{(int)e:00}-{e}.png", 320, 320);
                }
                faces[i].SetExpression(FaceExpression.Idle);
            }
            camGo.transform.SetPositionAndRotation(camPos, camRot); cam.fieldOfView = 24f;
            exprLabel.text = "1/16  Idle";
            EditorSceneManager.SaveScene(scene, ScenePath);
        }

        public static void BuildBatch()
        {
            int code = 0;
            try { Build(); }
            catch (System.Exception e) { Debug.LogException(e); code = 1; }
            EditorApplication.Exit(code);
        }
    }
}
