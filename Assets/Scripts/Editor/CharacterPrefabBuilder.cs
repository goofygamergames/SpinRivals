using System.Collections.Generic;
using System.Linq;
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
        const string CharacterShader = "SpinRivals/Character";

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

        // Mixamo bone -> Unity human bone. Used when the meta has no mapping yet.
        static readonly (string human, string bone)[] MixamoMap =
        {
            ("Hips","Hips"),("Spine","Spine"),("Chest","Spine1"),("UpperChest","Spine2"),("Neck","Neck"),("Head","Head"),
            ("LeftShoulder","LeftShoulder"),("LeftUpperArm","LeftArm"),("LeftLowerArm","LeftForeArm"),("LeftHand","LeftHand"),
            ("RightShoulder","RightShoulder"),("RightUpperArm","RightArm"),("RightLowerArm","RightForeArm"),("RightHand","RightHand"),
            ("LeftUpperLeg","LeftUpLeg"),("LeftLowerLeg","LeftLeg"),("LeftFoot","LeftFoot"),("LeftToes","LeftToeBase"),
            ("RightUpperLeg","RightUpLeg"),("RightLowerLeg","RightLeg"),("RightFoot","RightFoot"),("RightToes","RightToeBase"),
        };

        // The avatar's skeleton must be the FBX's own bind pose. A meta left over from an earlier FBX keeps the old
        // bone positions and Unity then builds a broken avatar ("Avatar Rig Configuration mis-match"). So: import as
        // Generic, read the bind pose from the model, and write it into the human description before going Human.
        static void RebuildAvatar(ModelImporter importer, string fbx)
        {
            var desc = importer.humanDescription;
            importer.animationType = ModelImporterAnimationType.Generic;
            importer.SaveAndReimport();

            var model = AssetDatabase.LoadAssetAtPath<GameObject>(fbx);
            var all = model.GetComponentsInChildren<Transform>(true);
            var names = new HashSet<string>(all.Select(t => t.name));

            var skeleton = new List<SkeletonBone>();
            foreach (var t in all)
                skeleton.Add(new SkeletonBone { name = t.name, position = t.localPosition, rotation = t.localRotation, scale = t.localScale });

            var human = (desc.human ?? new HumanBone[0]).Where(h => names.Contains(h.boneName)).ToList();
            if (human.Count < MixamoMap.Length)
            {
                human.Clear();
                foreach (var (h, b) in MixamoMap)
                {
                    string bone = "mixamorig:" + b;
                    if (!names.Contains(bone)) continue;
                    var hb = new HumanBone { humanName = h, boneName = bone };
                    hb.limit.useDefaultValues = true;
                    human.Add(hb);
                }
            }

            desc.human = human.ToArray();
            desc.skeleton = skeleton.ToArray();
            importer.humanDescription = desc;
            importer.animationType = ModelImporterAnimationType.Human;
            importer.avatarSetup = ModelImporterAvatarSetup.CreateFromThisModel;
            importer.SaveAndReimport();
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

            // One material for body and face (shader SpinRivals/Character): no material boundary, so no seam.
            var mat = GetOrCreateMaterial($"{s.Folder}/{s.Name}_Body.mat", CharacterShader);
            mat.SetTexture("_BaseMap", albedo);
            mat.SetColor("_BaseColor", Color.white);
            mat.SetTexture("_FaceAtlas", faces);
            mat.SetFloat("_Smoothness", s.Smoothness);
            mat.SetFloat("_Metallic", 0f);
            EditorUtility.SetDirty(mat);
            string oldFace = $"{s.Folder}/{s.Name}_Face.mat";
            if (AssetDatabase.LoadAssetAtPath<Material>(oldFace) != null) AssetDatabase.DeleteAsset(oldFace);
            AssetDatabase.SaveAssets();

            // The FBX is the rigged file exactly as Mixamo exported it; CharacterFacePostprocessor adds the face UVs.
            var importer = (ModelImporter)AssetImporter.GetAtPath(fbx);
            importer.importAnimation = false;
            importer.importCameras = false;
            importer.importLights = false;
            importer.importNormals = ModelImporterNormals.Import;
            importer.materialImportMode = ModelImporterMaterialImportMode.None;
            RebuildAvatar(importer, fbx);

            var model = AssetDatabase.LoadAssetAtPath<GameObject>(fbx);
            foreach (var o in AssetDatabase.LoadAllAssetsAtPath(fbx))
                if (o is Avatar a) Debug.Log($"[CharacterPrefabBuilder] {s.Name} avatar: valid={a.isValid} human={a.isHuman}");

            var inst = (GameObject)PrefabUtility.InstantiatePrefab(model);
            var renderer = inst.GetComponentInChildren<SkinnedMeshRenderer>();
            var mats = new Material[renderer.sharedMesh.subMeshCount];
            for (int m = 0; m < mats.Length; m++) mats[m] = mat;
            renderer.sharedMaterials = mats;
            int faceIndex = 0;
            Debug.Log($"[CharacterPrefabBuilder] {s.Name}: {mats.Length} submesh(es), material {mat.name} ({mat.shader.name})");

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
                face.SetExpression(FaceExpression.Idle);
                Shot("closeup-left.png", headPos, 35f, headDist * 0.8f, 1024);
                Shot("closeup-right.png", headPos, -35f, headDist * 0.8f, 1024);

                // The Humanoid default pose (all muscles at zero) is what every retargeted animation starts from:
                // a broken avatar shows here as a tipped head, shrugged shoulders or twisted arms.
                var anim = ch.GetComponent<Animator>();
                if (anim.avatar != null && anim.avatar.isHuman)
                {
                    var handler = new HumanPoseHandler(anim.avatar, ch.transform);
                    var pose = new HumanPose();
                    handler.GetHumanPose(ref pose);
                    pose.bodyRotation = Quaternion.identity;
                    for (int m = 0; m < pose.muscles.Length; m++) pose.muscles[m] = 0f;
                    handler.SetHumanPose(ref pose);
                    var hips = anim.GetBoneTransform(HumanBodyBones.Hips);
                    var smr = ch.GetComponentInChildren<SkinnedMeshRenderer>();
                    smr.updateWhenOffscreen = true;
                    var headBone = anim.GetBoneTransform(HumanBodyBones.Head);
                    Debug.Log($"[CharacterPrefabBuilder] humanoid pose: hips {(hips ? hips.position : Vector3.zero)} head {(headBone ? headBone.position : Vector3.zero)} bounds {smr.bounds}");
                    Vector3 c = hips ? new Vector3(hips.position.x, b.center.y, hips.position.z) : b.center;
                    Shot("humanoid-pose-front.png", c, 0f, bodyDist, 768);
                    Shot("humanoid-pose-side.png", c, 90f, bodyDist, 768);
                    handler.Dispose();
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
