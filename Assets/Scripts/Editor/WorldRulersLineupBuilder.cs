using System.Collections.Generic;
using System.IO;
using System.Linq;
using SpinRivals.Characters;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;

namespace SpinRivals.EditorTools
{
    /// <summary>
    /// Builds Assets/Scenes/Dev/WorldRulersLineup.unity: every static (unrigged) world ruler on the base figure in two
    /// rows, with the base dummy at the end, each with its name, and a FaceLineupCycler that steps them all through the
    /// sixteen expressions. Renders check images to Logs/CharacterChecks/WorldRulersLineup.
    /// Batch: CharacterPrefabBuilder.BuildStaticBatch builds the prefabs first, then call BuildBatch.
    /// </summary>
    public static class WorldRulersLineupBuilder
    {
        public const string ScenePath = "Assets/Scenes/Dev/WorldRulersLineup.unity";

        [MenuItem("Spin Rivals/Characters/Build World Rulers Lineup Scene")]
        public static void Build()
        {
            var names = CharacterPrefabBuilder.Characters.Where(s => s.Static && s.Name != "WorldBase_World").Select(s => s.Name).ToList();
            names.Add("WorldBase_World");
            GameObject Load(string prefab) => AssetDatabase.LoadAssetAtPath<GameObject>($"Assets/Prefabs/Characters/{prefab}.prefab");
            names = names.Where(n => { bool ok = Load(n) != null; if (!ok) Debug.LogWarning($"[WorldRulersLineupBuilder] missing prefab {n}, left out"); return ok; }).ToList();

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
                tm.text = text; tm.font = font; tm.fontSize = 96; tm.characterSize = size;
                tm.anchor = TextAnchor.UpperCenter; tm.alignment = TextAlignment.Center;
                tm.color = new Color(0.15f, 0.15f, 0.15f);
                go.GetComponent<MeshRenderer>().sharedMaterial = font.material;
                return tm;
            }

            // Every model is height 1 from its feet to the top of its hat, so the base's height is the body size.
            var probe = (GameObject)PrefabUtility.InstantiatePrefab(Load("WorldBase_World"));
            float H = probe.GetComponentInChildren<Renderer>().bounds.size.y;
            Object.DestroyImmediate(probe);
            int perRow = (names.Count + 1) / 2;
            float spacing = 0.8f * H, rowZ = -1.6f * H;

            var root = new GameObject("Lineup").transform;
            var faces = new List<FaceController>();
            for (int i = 0; i < names.Count; i++)
            {
                int row = i / perRow, col = i % perRow;
                float x = ((perRow - 1) / 2f - col) * spacing;
                var pos = new Vector3(x, 0f, row * rowZ);
                var ch = (GameObject)PrefabUtility.InstantiatePrefab(Load(names[i]), root);
                ch.transform.SetPositionAndRotation(pos, Quaternion.identity);
                var f = ch.GetComponent<FaceController>(); f.SetExpression(FaceExpression.Idle); faces.Add(f);
                string label = names[i] == "WorldBase_World" ? "Base" : names[i].Split('_')[0];
                Label(label, pos + new Vector3(0f, -0.04f * H, 0.3f * H), 0.008f * H, ch.transform);
            }

            var camGo = new GameObject("Main Camera") { tag = "MainCamera" };
            var cam = camGo.AddComponent<Camera>();
            cam.clearFlags = CameraClearFlags.SolidColor; cam.backgroundColor = new Color(0.81f, 0.81f, 0.81f);
            cam.fieldOfView = 24f; cam.nearClipPlane = 0.05f;
            camGo.transform.position = new Vector3(0f, 4.5f * H, 15.5f * H);
            camGo.transform.LookAt(new Vector3(0f, 0.2f * H, rowZ / 2f));
            camGo.AddComponent<AudioListener>();

            var cyclerGo = new GameObject("Face Cycler");
            var cycler = cyclerGo.AddComponent<FaceLineupCycler>();
            var exprLabel = Label("1/16  Idle", new Vector3(0f, 1.6f * H, rowZ - 0.3f * H), 0.012f * H, cyclerGo.transform);
            exprLabel.color = new Color(0.1f, 0.1f, 0.35f);
            var so = new SerializedObject(cycler);
            var arr = so.FindProperty("faces");
            arr.arraySize = faces.Count;
            for (int i = 0; i < faces.Count; i++) arr.GetArrayElementAtIndex(i).objectReferenceValue = faces[i];
            so.FindProperty("expressionLabel").objectReferenceValue = exprLabel;
            so.ApplyModifiedPropertiesWithoutUndo();

            Directory.CreateDirectory(Path.GetDirectoryName(ScenePath));
            EditorSceneManager.SaveScene(scene, ScenePath);
            Debug.Log($"[WorldRulersLineupBuilder] saved {ScenePath} with {faces.Count} rulers");

            string outDir = Path.GetFullPath("Logs/CharacterChecks/WorldRulersLineup");
            Directory.CreateDirectory(Path.Combine(outDir, "heads"));
            void Shot(string file, int w, int h)
            {
                var rt = RenderTexture.GetTemporary(w, h, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB, 4);
                cam.targetTexture = rt; cam.Render(); RenderTexture.active = rt;
                var tex = new Texture2D(w, h, TextureFormat.RGB24, false);
                tex.ReadPixels(new Rect(0, 0, w, h), 0, 0); tex.Apply();
                RenderTexture.active = null; cam.targetTexture = null; RenderTexture.ReleaseTemporary(rt);
                File.WriteAllBytes(Path.Combine(outDir, file), tex.EncodeToPNG());
                Object.DestroyImmediate(tex);
            }
            foreach (var e in new[] { FaceExpression.Idle, FaceExpression.Cheer, FaceExpression.Fury, FaceExpression.Wink, FaceExpression.Talk })
            {
                foreach (var f in faces) f.SetExpression(e);
                exprLabel.text = e.ToString();
                Shot($"lineup-{(int)e:00}-{e}.png", 3200, 1800);
            }
            // Head close-ups: the face cell's height comes from each ruler's _Face.json.
            var camPos = camGo.transform.position; var camRot = camGo.transform.rotation;
            cam.fieldOfView = 20f;
            for (int i = 0; i < faces.Count; i++)
            {
                var spec = CharacterPrefabBuilder.Characters.First(s => s.Name == names[i]);
                var cell = JsonUtility.FromJson<Cell>(File.ReadAllText($"{spec.Folder}/{spec.Name}_Face.json"));
                var b = faces[i].GetComponentInChildren<Renderer>().bounds;
                var target = new Vector3(b.center.x, b.min.y + cell.centreY * b.size.y, b.center.z);
                camGo.transform.position = target + new Vector3(0f, 0.05f * H, 1.9f * H);
                camGo.transform.LookAt(target);
                for (int j = 0; j < faces.Count; j++) faces[j].gameObject.SetActive(j == i); // the back row stands behind the front row
                foreach (var e in new[] { FaceExpression.Idle, FaceExpression.Cheer, FaceExpression.Talk })
                {
                    faces[i].SetExpression(e);
                    Shot($"heads/{i + 1:00}-{names[i]}-{(int)e:00}-{e}.png", 320, 320);
                }
                faces[i].SetExpression(FaceExpression.Idle);
            }
            foreach (var f in faces) f.gameObject.SetActive(true);
            camGo.transform.SetPositionAndRotation(camPos, camRot); cam.fieldOfView = 24f;
            exprLabel.text = "1/16  Idle";
            EditorSceneManager.SaveScene(scene, ScenePath);
        }

        [System.Serializable] class Cell { public float centreX, centreY, size; }

        public static void BuildBatch()
        {
            int code = 0;
            try { Build(); }
            catch (System.Exception e) { Debug.LogException(e); code = 1; }
            EditorApplication.Exit(code);
        }
    }
}
