using System.IO;
using SpinRivals.Characters;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;

namespace SpinRivals.EditorTools
{
    /// <summary>
    /// Builds Assets/Scenes/Dev/TarnTalk.unity: a close-up of Tarn (dot face) speaking a short script through a
    /// TalkPerformer (eyes and mouth as separate layers: a mood per line, brows that pop on stressed words, a mouth per sound, mid-line blinks, subtitles typing on; the rig does not move), and
    /// renders the whole script at 12 frames per second, plus each of the 32 mouths, to Logs/CharacterChecks/TarnTalk.
    /// Batch: -executeMethod SpinRivals.EditorTools.TarnTalkSceneBuilder.BuildBatch
    /// </summary>
    public static class TarnTalkSceneBuilder
    {
        public const string ScenePath = "Assets/Scenes/Dev/TarnTalk.unity";
        const string PrefabPath = "Assets/Prefabs/Characters/Tarn_Battle_Nose.prefab";

        public const string ElaraScenePath = "Assets/Scenes/Dev/ElaraTalk.unity";
        const string ElaraPrefabPath = "Assets/Prefabs/Characters/Elara_Battle.prefab";

        // Queen Elara's lines (2026-12-18): the same six moods as Tarn's script.
        static readonly (string text, TalkPerformer.Mood mood)[] ElaraScript =
        {
            ("Oh, how charming. A NEW challenger at my court.", TalkPerformer.Mood.Smug),
            ("Welcome, welcome! The palace loves a little drama.", TalkPerformer.Mood.Happy),
            ("Touch my crown and you will REGRET it!", TalkPerformer.Mood.Angry),
            ("Wait... you won the spin? Against ME?", TalkPerformer.Mood.Surprised),
            ("Perhaps I was a teeny bit hasty.", TalkPerformer.Mood.Worried),
            ("Very well. Shall we play again, darling?", TalkPerformer.Mood.Neutral),
        };

        static readonly (string text, TalkPerformer.Mood mood)[] Script =
        {
            ("Ha! So you're the NEW rival everyone keeps talking about.", TalkPerformer.Mood.Smug),
            ("The wolves of the north bow to no one... but I like your spirit!", TalkPerformer.Mood.Happy),
            ("Spin the wheel, if you dare. Fortune favours the BOLD!", TalkPerformer.Mood.Angry),
            ("Wait. Did you just sit on my THRONE?", TalkPerformer.Mood.Surprised),
            ("I... suppose there's room for two.", TalkPerformer.Mood.Worried),
            ("Fine. Keep it warm for me, rival.", TalkPerformer.Mood.Neutral),
        };

        [MenuItem("Spin Rivals/Characters/Build Tarn Talk Scene")]
        public static void Build() => BuildFor(ScenePath, PrefabPath, Script, "TarnTalk");

        [MenuItem("Spin Rivals/Characters/Build Elara Talk Scene")]
        public static void BuildElara() => BuildFor(ElaraScenePath, ElaraPrefabPath, ElaraScript, "ElaraTalk");

        static void BuildFor(string ScenePath, string PrefabPath, (string text, TalkPerformer.Mood mood)[] Script, string checkName)
        {
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);

            var lightGo = new GameObject("Sun");
            var light = lightGo.AddComponent<Light>();
            light.type = LightType.Directional;
            light.intensity = 1.6f;
            light.shadows = LightShadows.Soft;
            lightGo.transform.rotation = Quaternion.Euler(35f, 160f, 0f);
            RenderSettings.ambientMode = AmbientMode.Trilight;
            RenderSettings.ambientSkyColor = new Color(0.78f, 0.8f, 0.9f);
            RenderSettings.ambientEquatorColor = new Color(0.62f, 0.58f, 0.55f);
            RenderSettings.ambientGroundColor = new Color(0.35f, 0.32f, 0.3f);

            var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(PrefabPath);
            var tarn = (GameObject)PrefabUtility.InstantiatePrefab(prefab);
            tarn.transform.SetPositionAndRotation(Vector3.zero, Quaternion.identity);
            var renderer = tarn.GetComponentInChildren<SkinnedMeshRenderer>();
            float H = renderer.bounds.size.y;

            var camGo = new GameObject("Main Camera") { tag = "MainCamera" };
            var cam = camGo.AddComponent<Camera>();
            cam.clearFlags = CameraClearFlags.SolidColor;
            cam.backgroundColor = new Color(0.55f, 0.7f, 0.85f);
            cam.fieldOfView = 30f;
            cam.nearClipPlane = 0.05f;
            // head and shoulders: the face fills the frame (only the face animates)
            if (tarn.TryGetComponent(out Animator anim)) anim.enabled = false;
            var headBone = tarn.GetComponent<Animator>().GetBoneTransform(HumanBodyBones.Head);
            var faceTarget = new Vector3(0f, headBone.position.y + 0.06f * H, 0f);
            camGo.transform.position = faceTarget + new Vector3(0f, 0.0f * H, 1.15f * H);
            camGo.transform.LookAt(faceTarget + new Vector3(0f, 0.04f * H, 0f));
            camGo.AddComponent<AudioListener>();

            var font = Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf");
            var subGo = new GameObject("Subtitle");
            // subtitle in front of the camera, in the lower part of the frame
            float subDist = 0.6f * H;
            float half = Mathf.Tan(cam.fieldOfView * 0.5f * Mathf.Deg2Rad) * subDist;
            subGo.transform.position = camGo.transform.position + camGo.transform.forward * subDist - camGo.transform.up * half * 0.62f;
            subGo.transform.rotation = camGo.transform.rotation;
            var sub = subGo.AddComponent<TextMesh>();
            sub.font = font;
            sub.fontSize = 64;
            sub.characterSize = 0.0019f * H;
            sub.anchor = TextAnchor.UpperCenter;
            sub.alignment = TextAlignment.Center;
            sub.color = Color.white;
            subGo.GetComponent<MeshRenderer>().sharedMaterial = font.material;

            var perf = tarn.AddComponent<TalkPerformer>();
            var so = new SerializedObject(perf);
            so.FindProperty("face").objectReferenceValue = tarn.GetComponent<FaceController>();
            so.FindProperty("subtitle").objectReferenceValue = sub;
            var arr = so.FindProperty("lines");
            arr.arraySize = Script.Length;
            for (int i = 0; i < Script.Length; i++)
            {
                var e = arr.GetArrayElementAtIndex(i);
                e.FindPropertyRelative("text").stringValue = Script[i].text;
                e.FindPropertyRelative("mood").enumValueIndex = (int)Script[i].mood;
            }
            so.ApplyModifiedPropertiesWithoutUndo();
            if (!tarn.GetComponent<FaceController>().HasTalkLayers) Debug.LogWarning("[TarnTalkSceneBuilder] the prefab has no talking layers: build the character prefabs first");

            Directory.CreateDirectory(Path.GetDirectoryName(ScenePath));
            EditorSceneManager.SaveScene(scene, ScenePath);
            Debug.Log($"[TarnTalkSceneBuilder] saved {ScenePath}, script {perf.Length:0.0} s");

            // Frames: pose at each time, bake the skinned mesh (a hand-rendered camera does not re-skin), render.
            string outDir = Path.GetFullPath($"Logs/CharacterChecks/{checkName}");
            if (Directory.Exists(outDir)) Directory.Delete(outDir, true);
            Directory.CreateDirectory(outDir);
            const int w = 800, h = 450;
            var rt = new RenderTexture(w, h, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 4 };
            var tex = new Texture2D(w, h, TextureFormat.RGB24, false);
            var bakedGo = new GameObject("BakedPose");
            var mf = bakedGo.AddComponent<MeshFilter>();
            var mr = bakedGo.AddComponent<MeshRenderer>();
            mr.sharedMaterials = renderer.sharedMaterials;
            var baked = new Mesh();
            var mpb = new MaterialPropertyBlock();
            int frames = Mathf.CeilToInt(perf.Length * 12f);
            for (int f = 0; f < frames; f++)
            {
                perf.Evaluate(f / 12f);
                renderer.BakeMesh(baked, true);
                mf.sharedMesh = baked;
                bakedGo.transform.SetPositionAndRotation(renderer.transform.position, renderer.transform.rotation);
                renderer.GetPropertyBlock(mpb, 0);
                mr.SetPropertyBlock(mpb, 0);
                renderer.enabled = false;
                cam.targetTexture = rt;
                cam.Render();
                RenderTexture.active = rt;
                tex.ReadPixels(new Rect(0, 0, w, h), 0, 0);
                tex.Apply();
                RenderTexture.active = null;
                cam.targetTexture = null;
                renderer.enabled = true;
                File.WriteAllBytes(Path.Combine(outDir, $"talk-{f:000}.png"), tex.EncodeToPNG());
            }
            // all 32 mouths (speech and expressive) on the model, with the idle eyes
            var fc = tarn.GetComponent<FaceController>();
            for (int m = 0; m < 32; m++)
            {
                fc.SetTalkFace(FaceExpression.Idle, m / 16, m % 16, Vector2.zero, Vector2.one);
                renderer.BakeMesh(baked, true);
                mf.sharedMesh = baked;
                renderer.GetPropertyBlock(mpb, 0);
                mr.SetPropertyBlock(mpb, 0);
                renderer.enabled = false;
                sub.text = $"mouth {m / 16}:{m % 16}";
                cam.targetTexture = rt;
                cam.Render();
                RenderTexture.active = rt;
                tex.ReadPixels(new Rect(0, 0, w, h), 0, 0);
                tex.Apply();
                RenderTexture.active = null;
                cam.targetTexture = null;
                renderer.enabled = true;
                File.WriteAllBytes(Path.Combine(outDir, $"mouth-{m:00}.png"), tex.EncodeToPNG());
            }
            fc.ClearTalk();
            Object.DestroyImmediate(bakedGo);
            Object.DestroyImmediate(tex);
            rt.Release();
            Debug.Log($"[TarnTalkSceneBuilder] rendered {frames} frames to {outDir}");
            // The scene was saved before the frames, so it keeps the rest pose.
        }

        /// <summary>Batch: the scene and its frames only, when the prefabs are already built.</summary>
        public static void BuildSceneBatch()
        {
            int code = 0;
            try { Build(); }
            catch (System.Exception e) { Debug.LogException(e); code = 1; }
            EditorApplication.Exit(code);
        }

        /// <summary>Batch: Elara's prefabs, then her talk scene and frames.</summary>
        public static void BuildElaraBatch()
        {
            int code = 0;
            try { CharacterPrefabBuilder.BuildOnly("Elara_"); BuildElara(); }
            catch (System.Exception e) { Debug.LogException(e); code = 1; }
            EditorApplication.Exit(code);
        }

        public static void BuildBatch()
        {
            int code = 0;
            try { CharacterPrefabBuilder.BuildAll(); Build(); }
            catch (System.Exception e) { Debug.LogException(e); code = 1; }
            EditorApplication.Exit(code);
        }
    }
}
