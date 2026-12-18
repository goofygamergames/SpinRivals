using System.IO;
using SpinRivals.Characters;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;

namespace SpinRivals.EditorTools
{
    /// <summary>
    /// Builds Assets/Scenes/Dev/TarnFaceLineup.unity: the Tarn face-design variants in two staggered rows with a
    /// numbered label each, and a FaceLineupCycler that steps them all through the sixteen expressions together.
    /// Batch: -executeMethod SpinRivals.EditorTools.TarnFaceLineupBuilder.BuildBatch (builds the prefabs first).
    /// </summary>
    public static class TarnFaceLineupBuilder
    {
        public const string ScenePath = "Assets/Scenes/Dev/TarnFaceLineup.unity";
        public const string DotScenePath = "Assets/Scenes/Dev/TarnDotFaceLineup.unity";

        // Prefab name and the label shown above it, in lineup order.
        static readonly (string prefab, string label)[] Lineup =
        {
            ("Tarn_Battle_SimpleMouth", "1 Simple mouth"),
            ("Tarn_Battle_FaceThinBrows", "2 Thin brows"),
            ("Tarn_Battle_FaceBushyBrows", "3 Bushy brows"),
            ("Tarn_Battle_FaceGlossyRound", "4 Glossy round"),
            ("Tarn_Battle_FaceDotFace", "5 Dot face"),
            ("Tarn_Battle_FaceBlushTiny", "6 Blush, tiny mouth"),
            ("Tarn_Battle_FaceSleepy", "7 Sleepy"),
            ("Tarn_Battle_FaceSmallIris", "8 Small iris"),
            ("Tarn_Battle_FaceBigIris", "9 Big dark iris"),
            ("Tarn_Battle_FaceLashes", "10 Lashes"),
            ("Tarn_Battle_FaceSoftMinimal", "11 Soft minimal"),
            ("Tarn_Battle_FaceCandyEyes", "12 Candy eyes"),
        };

        // Layout in units of the Tarn's height H (measured from the prefab): between Tarns in a row, and the back
        // row stands behind (away from the camera on +Z) on a riser, shifted half a place sideways.
        const float SpacingH = 0.95f, BackRowZH = -0.8f, BackRowYH = 0.3f;

        // Round 3: the dot face (#5 of the first lineup) and nine variations on it.
        static readonly (string prefab, string label)[] DotLineup =
        {
            ("Tarn_Battle_FaceDotFace", "1 Dot face"),
            ("Tarn_Battle_FaceDotBig", "2 Big dots"),
            ("Tarn_Battle_FaceDotThinBrows", "3 Thin brows"),
            ("Tarn_Battle_FaceDotBushy", "4 Bushy brows"),
            ("Tarn_Battle_FaceDotTinyMouth", "5 Tiny mouth"),
            ("Tarn_Battle_FaceDotBlush", "6 Blush"),
            ("Tarn_Battle_FaceDotBrown", "7 Brown, two shines"),
            ("Tarn_Battle_FaceDotLid", "8 Lash stroke"),
            ("Tarn_Battle_FaceDotWide", "9 Wide mouth"),
            ("Tarn_Battle_FaceDotRound", "10 Round dots, bean brows"),
            ("Tarn_Battle_FaceDotCombo", "11 Big dots + mouth of 1"),
        };

        public const string ElaraScenePath = "Assets/Scenes/Dev/ElaraFaceLineup.unity";

        // Elara (2026-12-18): Tarn's dot face drawn for her, five variations on it, and the pick (#7: #2 with #1's blush).
        static readonly (string prefab, string label)[] ElaraLineup =
        {
            ("Elara_Battle_FaceDotFace", "1 Dot face"),
            ("Elara_Battle_FaceLashes", "2 Lashes"),
            ("Elara_Battle_FaceThinBrows", "3 Thin brows"),
            ("Elara_Battle_FaceRoseLips", "4 Rose lips"),
            ("Elara_Battle_FaceEyeshadow", "5 Eyeshadow"),
            ("Elara_Battle_FaceQueen", "6 Lashes, thin brows, rose lips"),
            ("Elara_Battle", "7 Picked: lashes + pink blush of 1"),
        };

        [MenuItem("Spin Rivals/Characters/Build Elara Face Lineup Scene")]
        public static void BuildElara() => BuildScene(ElaraScenePath, ElaraLineup, "ElaraFaceLineup");

        /// <summary>Batch: Elara's prefabs, then her lineup scene.</summary>
        public static void BuildElaraBatch()
        {
            int code = 0;
            try { CharacterPrefabBuilder.BuildOnly("Elara_"); BuildElara(); }
            catch (System.Exception e) { Debug.LogException(e); code = 1; }
            EditorApplication.Exit(code);
        }

        [MenuItem("Spin Rivals/Characters/Build Tarn Face Lineup Scene")]
        public static void Build() => BuildScene(ScenePath, Lineup, "TarnFaceLineup");

        [MenuItem("Spin Rivals/Characters/Build Tarn Dot Face Lineup Scene")]
        public static void BuildDot() => BuildScene(DotScenePath, DotLineup, "TarnDotFaceLineup");

        static void BuildScene(string scenePath, (string prefab, string label)[] Lineup, string checkName)
        {
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);

            var lightGo = new GameObject("Sun");
            var light = lightGo.AddComponent<Light>();
            light.type = LightType.Directional;
            light.intensity = 1.6f;
            light.shadows = LightShadows.Soft;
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
                go.transform.rotation = Quaternion.Euler(0f, 180f, 0f); // read from the camera on +Z
                var tm = go.AddComponent<TextMesh>();
                tm.text = text;
                tm.font = font;
                tm.fontSize = 64;
                tm.characterSize = size;
                tm.anchor = TextAnchor.LowerCenter;
                tm.alignment = TextAlignment.Center;
                tm.color = new Color(0.15f, 0.15f, 0.15f);
                go.GetComponent<MeshRenderer>().sharedMaterial = font.material;
                return tm;
            }

            var first = AssetDatabase.LoadAssetAtPath<GameObject>($"Assets/Prefabs/Characters/{Lineup[0].prefab}.prefab");
            var probe = (GameObject)PrefabUtility.InstantiatePrefab(first);
            float H = probe.GetComponentInChildren<SkinnedMeshRenderer>().bounds.size.y;
            Object.DestroyImmediate(probe);
            float Spacing = SpacingH * H, BackRowZ = BackRowZH * H, BackRowY = BackRowYH * H;
            Debug.Log($"[TarnFaceLineupBuilder] Tarn height {H:0.000}");

            int perRow = (Lineup.Length + 1) / 2; // front row first, the rest behind on the riser
            var root = new GameObject("Lineup").transform;
            var riser = GameObject.CreatePrimitive(PrimitiveType.Cube);
            riser.name = "Riser";
            riser.transform.SetParent(root, false);
            riser.transform.localScale = new Vector3(Spacing * (perRow + 0.5f), BackRowY, 0.7f * H);
            riser.transform.localPosition = new Vector3(Spacing / 2f, BackRowY / 2f, BackRowZ);

            var faces = new FaceController[Lineup.Length];
            for (int i = 0; i < Lineup.Length; i++)
            {
                var prefab = AssetDatabase.LoadAssetAtPath<GameObject>($"Assets/Prefabs/Characters/{Lineup[i].prefab}.prefab");
                if (prefab == null) throw new System.Exception($"Missing prefab {Lineup[i].prefab}: build the character prefabs first");
                bool front = i < perRow;
                int slot = front ? i : i - perRow;
                float mid = (perRow - 1) / 2f;
                var pos = front
                    ? new Vector3((mid - slot) * Spacing, 0f, 0f)
                    : new Vector3((mid - slot) * Spacing + Spacing / 2f, BackRowY, BackRowZ);
                var ch = (GameObject)PrefabUtility.InstantiatePrefab(prefab, root);
                ch.transform.position = pos;
                ch.transform.rotation = Quaternion.identity; // faces +Z, towards the camera
                if (ch.TryGetComponent(out Animator a)) a.enabled = false;
                faces[i] = ch.GetComponent<FaceController>();
                faces[i].SetExpression(FaceExpression.Idle);
                // back row: label above the head; front row: on the floor in front of the feet, so no label covers a face
                Label(Lineup[i].label, pos + (front ? new Vector3(0f, -0.16f * H, 0.35f * H) : new Vector3(0f, 1.04f * H, 0f)), 0.012f * H, ch.transform);
            }

            var camGo = new GameObject("Main Camera") { tag = "MainCamera" };
            var cam = camGo.AddComponent<Camera>();
            cam.clearFlags = CameraClearFlags.SolidColor;
            cam.backgroundColor = new Color(0.81f, 0.81f, 0.81f);
            cam.fieldOfView = 24f;
            cam.nearClipPlane = 0.05f;
            camGo.transform.position = new Vector3(Spacing / 4f, 0.9f * H, 7.6f * H * Mathf.Max(1f, perRow / 5f));
            camGo.transform.LookAt(new Vector3(Spacing / 4f, 0.6f * H, BackRowZ / 2f));
            camGo.AddComponent<AudioListener>();

            var cyclerGo = new GameObject("Face Cycler");
            var cycler = cyclerGo.AddComponent<FaceLineupCycler>();
            var exprLabel = Label("1/16  Idle", new Vector3(Spacing / 4f, 1.5f * H, BackRowZ - 0.3f * H), 0.016f * H, cyclerGo.transform);
            exprLabel.color = new Color(0.1f, 0.1f, 0.35f);
            var so = new SerializedObject(cycler);
            var arr = so.FindProperty("faces");
            arr.arraySize = faces.Length;
            for (int i = 0; i < faces.Length; i++) arr.GetArrayElementAtIndex(i).objectReferenceValue = faces[i];
            so.FindProperty("expressionLabel").objectReferenceValue = exprLabel;
            so.ApplyModifiedPropertiesWithoutUndo();

            Directory.CreateDirectory(Path.GetDirectoryName(scenePath));
            EditorSceneManager.SaveScene(scene, scenePath);
            Debug.Log($"[TarnFaceLineupBuilder] saved {scenePath} with {faces.Length} Tarns");

            // Check images: the camera view at a few expressions.
            string outDir = Path.GetFullPath($"Logs/CharacterChecks/{checkName}");
            Directory.CreateDirectory(outDir);
            foreach (var e in new[] { FaceExpression.Idle, FaceExpression.Cheer, FaceExpression.Fury, FaceExpression.Worried, FaceExpression.Talk, FaceExpression.Blink })
            {
                foreach (var f in faces) f.SetExpression(e);
                exprLabel.text = e.ToString();
                const int w = 2400, h = 1350;
                var rt = RenderTexture.GetTemporary(w, h, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB, 4);
                cam.targetTexture = rt;
                cam.Render();
                RenderTexture.active = rt;
                var tex = new Texture2D(w, h, TextureFormat.RGB24, false);
                tex.ReadPixels(new Rect(0, 0, w, h), 0, 0);
                tex.Apply();
                RenderTexture.active = null;
                cam.targetTexture = null;
                RenderTexture.ReleaseTemporary(rt);
                File.WriteAllBytes(Path.Combine(outDir, $"lineup-{(int)e:00}-{e}.png"), tex.EncodeToPNG());
                Object.DestroyImmediate(tex);
            }
            // Head close-ups: every Tarn at every expression, from straight in front of its own head.
            var camPos = camGo.transform.position; var camRot = camGo.transform.rotation; float fov = cam.fieldOfView;
            cam.fieldOfView = 20f;
            string headDir = Path.Combine(outDir, "heads");
            Directory.CreateDirectory(headDir);
            for (int i = 0; i < faces.Length; i++)
            {
                var head = faces[i].GetComponent<Animator>().GetBoneTransform(HumanBodyBones.Head);
                var target = new Vector3(faces[i].transform.position.x, head.position.y + 0.09f * H, faces[i].transform.position.z);
                camGo.transform.position = target + new Vector3(0f, 0.02f * H, 1.3f * H);
                camGo.transform.LookAt(target);
                foreach (FaceExpression e in System.Enum.GetValues(typeof(FaceExpression)))
                {
                    faces[i].SetExpression(e);
                    const int size = 320;
                    var rt = RenderTexture.GetTemporary(size, size, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB, 4);
                    cam.targetTexture = rt;
                    cam.Render();
                    RenderTexture.active = rt;
                    var tex = new Texture2D(size, size, TextureFormat.RGB24, false);
                    tex.ReadPixels(new Rect(0, 0, size, size), 0, 0);
                    tex.Apply();
                    RenderTexture.active = null;
                    cam.targetTexture = null;
                    RenderTexture.ReleaseTemporary(rt);
                    File.WriteAllBytes(Path.Combine(headDir, $"{i + 1:00}-{(int)e:00}-{e}.png"), tex.EncodeToPNG());
                    Object.DestroyImmediate(tex);
                }
            }
            camGo.transform.SetPositionAndRotation(camPos, camRot); cam.fieldOfView = fov;
            foreach (var f in faces) f.SetExpression(FaceExpression.Idle);
            exprLabel.text = "1/16  Idle";
            EditorSceneManager.SaveScene(scene, scenePath);
        }

        public static void BuildBatch()
        {
            int code = 0;
            try
            {
                CharacterPrefabBuilder.BuildAll();
                Build();
                BuildDot();
            }
            catch (System.Exception e)
            {
                Debug.LogException(e);
                code = 1;
            }
            EditorApplication.Exit(code);
        }
    }
}
