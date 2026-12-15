using System.IO;
using SpinRivals.Characters;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;

namespace SpinRivals.EditorTools
{
    /// <summary>
    /// Builds an avatar prefab from the files the character pipeline leaves in its folder
    /// (Docs/Styleguide/character-pipeline.md): the rigged, face-UV'd FBX, its albedo and its face atlas.
    /// Menu: Spin Rivals ▸ Characters. Batch mode: -executeMethod SpinRivals.EditorTools.CharacterPrefabBuilder.BuildAllBatch
    /// </summary>
    public static class CharacterPrefabBuilder
    {
        public struct Spec
        {
            public string Name;      // file prefix, e.g. "Tarn_Battle"
            public string Folder;    // folder with <Name>.fbx, <Name>_Albedo.png, <Name>_Faces.png
            public float Smoothness;
        }

        public static readonly Spec[] Characters =
        {
            new Spec { Name = "Tarn_Battle", Folder = "Assets/Art/Characters/Rulers/Tarn", Smoothness = 0.25f },
        };

        const string PrefabFolder = "Assets/Prefabs/Characters";
        const string FaceShader = "SpinRivals/Character Face";
        const string BodyShader = "Universal Render Pipeline/Lit";

        [MenuItem("Spin Rivals/Characters/Build All Character Prefabs")]
        public static void BuildAll()
        {
            foreach (var s in Characters) Build(s);
        }

        [MenuItem("Spin Rivals/Characters/Capture Check Images")]
        public static void CaptureAll()
        {
            foreach (var s in Characters) Capture(s);
        }

        /// <summary>Batch mode entry: build every prefab, render check images to Logs/CharacterChecks, quit.</summary>
        public static void BuildAllBatch()
        {
            int code = 0;
            try
            {
                BuildAll();
                CaptureAll();
            }
            catch (System.Exception e)
            {
                Debug.LogException(e);
                code = 1;
            }
            EditorApplication.Exit(code);
        }

        public static GameObject Build(Spec s)
        {
            string fbx = $"{s.Folder}/{s.Name}.fbx";
            string albedoPath = $"{s.Folder}/{s.Name}_Albedo.png";
            string facesPath = $"{s.Folder}/{s.Name}_Faces.png";

            SetupTexture(albedoPath, false);
            SetupTexture(facesPath, true);
            var albedo = AssetDatabase.LoadAssetAtPath<Texture2D>(albedoPath);
            var faces = AssetDatabase.LoadAssetAtPath<Texture2D>(facesPath);

            var bodyMat = GetOrCreateMaterial($"{s.Folder}/{s.Name}_Body.mat", BodyShader);
            bodyMat.SetTexture("_BaseMap", albedo);
            bodyMat.SetColor("_BaseColor", Color.white);
            bodyMat.SetFloat("_Smoothness", s.Smoothness);
            bodyMat.SetFloat("_Metallic", 0f);
            EditorUtility.SetDirty(bodyMat);

            var faceMat = GetOrCreateMaterial($"{s.Folder}/{s.Name}_Face.mat", FaceShader);
            faceMat.SetTexture("_BaseMap", albedo);
            faceMat.SetTexture("_FaceAtlas", faces);
            faceMat.SetFloat("_Smoothness", s.Smoothness);
            faceMat.SetFloat("_Metallic", 0f);
            EditorUtility.SetDirty(faceMat);
            AssetDatabase.SaveAssets();

            var importer = (ModelImporter)AssetImporter.GetAtPath(fbx);
            importer.animationType = ModelImporterAnimationType.Human;
            importer.avatarSetup = ModelImporterAvatarSetup.CreateFromThisModel;
            importer.importAnimation = false;
            importer.importCameras = false;
            importer.importLights = false;
            importer.materialImportMode = ModelImporterMaterialImportMode.ImportViaMaterialDescription;
            importer.AddRemap(new AssetImporter.SourceAssetIdentifier(typeof(Material), $"{s.Name}_Body"), bodyMat);
            importer.AddRemap(new AssetImporter.SourceAssetIdentifier(typeof(Material), $"{s.Name}_Face"), faceMat);
            importer.SaveAndReimport();

            var model = AssetDatabase.LoadAssetAtPath<GameObject>(fbx);
            var avatar = AssetDatabase.LoadAllAssetsAtPath(fbx);
            foreach (var o in avatar)
                if (o is Avatar a) Debug.Log($"[CharacterPrefabBuilder] {s.Name} avatar: valid={a.isValid} human={a.isHuman}");

            var inst = (GameObject)PrefabUtility.InstantiatePrefab(model);
            var renderer = inst.GetComponentInChildren<SkinnedMeshRenderer>();
            var mats = renderer.sharedMaterials;
            int faceIndex = System.Array.IndexOf(mats, faceMat);
            Debug.Log($"[CharacterPrefabBuilder] {s.Name} materials: {string.Join(", ", System.Array.ConvertAll(mats, m => m ? m.name : "null"))}; face slot {faceIndex}");
            if (faceIndex < 0) throw new System.Exception($"{s.Name}: no face material slot after the remap");

            if (!inst.TryGetComponent(out Animator animator)) animator = inst.AddComponent<Animator>();
            animator.applyRootMotion = false;
            var face = inst.GetComponent<FaceController>() ?? inst.AddComponent<FaceController>();
            var so = new SerializedObject(face);
            so.FindProperty("faceRenderer").objectReferenceValue = renderer;
            so.FindProperty("faceMaterialIndex").intValue = faceIndex;
            so.ApplyModifiedPropertiesWithoutUndo();

            Directory.CreateDirectory(PrefabFolder);
            string prefabPath = $"{PrefabFolder}/{s.Name}.prefab";
            var prefab = PrefabUtility.SaveAsPrefabAsset(inst, prefabPath);
            Object.DestroyImmediate(inst);
            Debug.Log($"[CharacterPrefabBuilder] built {prefabPath}");
            return prefab;
        }

        static void SetupTexture(string path, bool isFaceAtlas)
        {
            var ti = (TextureImporter)AssetImporter.GetAtPath(path);
            if (ti == null) throw new FileNotFoundException(path);
            ti.textureType = TextureImporterType.Default;
            ti.sRGBTexture = true;
            ti.mipmapEnabled = true;
            ti.maxTextureSize = 2048;
            ti.alphaSource = isFaceAtlas ? TextureImporterAlphaSource.FromInput : TextureImporterAlphaSource.None;
            ti.alphaIsTransparency = isFaceAtlas;
            ti.wrapMode = isFaceAtlas ? TextureWrapMode.Clamp : TextureWrapMode.Repeat;
            ti.filterMode = FilterMode.Bilinear;
            ti.textureCompression = TextureImporterCompression.CompressedHQ;
            ti.SaveAndReimport();
        }

        static Material GetOrCreateMaterial(string path, string shaderName)
        {
            var shader = Shader.Find(shaderName);
            if (shader == null) throw new System.Exception($"Shader not found: {shaderName}");
            var mat = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (mat == null)
            {
                mat = new Material(shader);
                AssetDatabase.CreateAsset(mat, path);
            }
            else if (mat.shader != shader) mat.shader = shader;
            return mat;
        }

        /// <summary>Renders the prefab from the front, three-quarter and side, and a sheet of all sixteen faces.</summary>
        public static void Capture(Spec s)
        {
            var prefab = AssetDatabase.LoadAssetAtPath<GameObject>($"{PrefabFolder}/{s.Name}.prefab");
            if (prefab == null) { Debug.LogError($"No prefab for {s.Name}"); return; }
            string outDir = Path.GetFullPath($"Logs/CharacterChecks/{s.Name}");
            Directory.CreateDirectory(outDir);

            // An untitled scene can't have another scene added next to it (always the case in batch mode):
            // then the check scene replaces it. Otherwise it is added and closed again, leaving the user's scenes.
            var active = UnityEngine.SceneManagement.SceneManager.GetActiveScene();
            bool single = string.IsNullOrEmpty(active.path);
            if (!single && !EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, single ? NewSceneMode.Single : NewSceneMode.Additive);
            try
            {
                var lightGo = new GameObject("Sun");
                SceneManager_Move(lightGo, scene);
                var light = lightGo.AddComponent<Light>();
                light.type = LightType.Directional;
                light.intensity = 1.6f;
                light.shadows = LightShadows.Soft;
                lightGo.transform.rotation = Quaternion.Euler(40f, 150f, 0f);
                RenderSettings.ambientMode = AmbientMode.Trilight;
                RenderSettings.ambientSkyColor = new Color(0.75f, 0.78f, 0.85f);
                RenderSettings.ambientEquatorColor = new Color(0.6f, 0.58f, 0.55f);
                RenderSettings.ambientGroundColor = new Color(0.35f, 0.32f, 0.3f);

                var ch = (GameObject)PrefabUtility.InstantiatePrefab(prefab);
                SceneManager_Move(ch, scene);
                var face = ch.GetComponent<FaceController>();
                var r = ch.GetComponentInChildren<SkinnedMeshRenderer>();
                var b = r.bounds;
                var head = ch.GetComponent<Animator>().GetBoneTransform(HumanBodyBones.Head);

                var camGo = new GameObject("CheckCamera");
                SceneManager_Move(camGo, scene);
                var cam = camGo.AddComponent<Camera>();
                cam.clearFlags = CameraClearFlags.SolidColor;
                cam.backgroundColor = new Color(0.81f, 0.81f, 0.81f);
                cam.fieldOfView = 30f;
                cam.nearClipPlane = 0.01f;

                void Shot(string file, Vector3 target, float yaw, float dist, int size)
                {
                    var dir = Quaternion.Euler(5f, yaw, 0f) * Vector3.forward;
                    // the model faces +Z, so the camera stands in front of it on +Z looking back
                    camGo.transform.position = target + dir * dist;
                    camGo.transform.LookAt(target);
                    var rt = RenderTexture.GetTemporary(size, size, 24, RenderTextureFormat.ARGB32);
                    cam.targetTexture = rt;
                    cam.Render();
                    var prev = RenderTexture.active;
                    RenderTexture.active = rt;
                    var tex = new Texture2D(size, size, TextureFormat.RGB24, false);
                    tex.ReadPixels(new Rect(0, 0, size, size), 0, 0);
                    tex.Apply();
                    RenderTexture.active = prev;
                    cam.targetTexture = null;
                    RenderTexture.ReleaseTemporary(rt);
                    File.WriteAllBytes(Path.Combine(outDir, file), tex.EncodeToPNG());
                    Object.DestroyImmediate(tex);
                }

                float bodyDist = b.size.y * 2.1f;
                Vector3 headPos = head ? new Vector3(head.position.x, Mathf.Lerp(head.position.y, b.max.y, 0.4f), head.position.z) : b.center;
                float headDist = b.size.y * 0.55f;

                face.SetExpression(FaceExpression.Idle);
                Shot("body-front.png", b.center, 0f, bodyDist, 768);
                Shot("body-three-quarter.png", b.center, 40f, bodyDist, 768);
                Shot("body-side.png", b.center, 90f, bodyDist, 768);
                Shot("body-back.png", b.center, 180f, bodyDist, 768);
                for (int i = 0; i < 16; i++)
                {
                    face.SetExpression((FaceExpression)i);
                    Shot($"face-{i:00}-{(FaceExpression)i}.png", headPos, 20f, headDist, 320);
                }
                Debug.Log($"[CharacterPrefabBuilder] check images in {outDir}");
            }
            finally
            {
                if (!single) EditorSceneManager.CloseScene(scene, true);
            }
        }

        static void SceneManager_Move(GameObject go, UnityEngine.SceneManagement.Scene scene) =>
            UnityEngine.SceneManagement.SceneManager.MoveGameObjectToScene(go, scene);
    }
}
