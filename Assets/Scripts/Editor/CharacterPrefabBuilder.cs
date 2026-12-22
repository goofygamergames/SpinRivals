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
            public string AnimationSet; // folder name under Assets/Art/Characters/Animations, e.g. "RulerBattle"
            public string RigDonor;  // optional: a character built earlier in this list whose Mixamo rig this plain model borrows
            public string FaceVariantOf; // optional: a character built earlier in this list whose prefab this one copies with only its own <Name>_Faces.png
            public string FaceSet;   // optional: path prefix of a shared face set (<prefix>_Faces/_Eyes/_Mouths*.png) used instead of this character's own, e.g. the male or female face
            public bool Static;      // a plain, unrigged model: a MeshRenderer with the face and all its expressions, no Animator (until its rig exists)
        }

        // The shared male face: Tarn's battle dot face with his ochre cheek stripes taken out (Tools/Faces/destripe_male_face.py,
        // 2026-12-21), since King Tarn and the world rulers have no stripes.
        public const string MaleFace = "Assets/Art/Characters/Rulers/Faces/MaleFace";
        public const string FemaleFace = "Assets/Art/Characters/Rulers/Elara/Elara_Battle";

        // Where a character's face textures are: its shared face set, or its own files next to the model.
        static string FacePrefix(Spec s) => string.IsNullOrEmpty(s.FaceSet) ? $"{s.Folder}/{s.Name}" : s.FaceSet;

        public static readonly Spec[] Characters =
        {
            new Spec { Name = "Tarn_Battle", Folder = "Assets/Art/Characters/Rulers/Tarn", Smoothness = 0.25f, AnimationSet = "RulerBattle" },
            // Tarn with the sculpted nose (ruler-tarn/g031) and the chosen dot face (g068, Jelmer 2026-12-17): a plain model that borrows
            // Tarn_Battle's Mixamo rig, avatar and cloak-fixed weights (CharacterRigTransfer).
            new Spec { Name = "Tarn_Battle_Nose", Folder = "Assets/Art/Characters/Rulers/Tarn", Smoothness = 0.25f, AnimationSet = "RulerBattle", RigDonor = "Tarn_Battle" },
            // The nose Tarn with a simpler, flat mouth on the face atlas (ruler-tarn sheet simplemouth-v1): same mesh,
            // rig and animations as Tarn_Battle_Nose, only the face atlas differs.
            new Spec { Name = "Tarn_Battle_SimpleMouth", Folder = "Assets/Art/Characters/Rulers/Tarn", Smoothness = 0.25f, AnimationSet = "RulerBattle", FaceVariantOf = "Tarn_Battle_Nose" },
            // Face-design variants for the face lineup (TarnFaceLineupBuilder): same model and 3D look, one atlas each.
            new Spec { Name = "Tarn_Battle_FaceThinBrows", Folder = "Assets/Art/Characters/Rulers/Tarn", Smoothness = 0.25f, AnimationSet = "RulerBattle", FaceVariantOf = "Tarn_Battle_Nose" },
            new Spec { Name = "Tarn_Battle_FaceBushyBrows", Folder = "Assets/Art/Characters/Rulers/Tarn", Smoothness = 0.25f, AnimationSet = "RulerBattle", FaceVariantOf = "Tarn_Battle_Nose" },
            new Spec { Name = "Tarn_Battle_FaceGlossyRound", Folder = "Assets/Art/Characters/Rulers/Tarn", Smoothness = 0.25f, AnimationSet = "RulerBattle", FaceVariantOf = "Tarn_Battle_Nose" },
            new Spec { Name = "Tarn_Battle_FaceDotFace", Folder = "Assets/Art/Characters/Rulers/Tarn", Smoothness = 0.25f, AnimationSet = "RulerBattle", FaceVariantOf = "Tarn_Battle_Nose" },
            new Spec { Name = "Tarn_Battle_FaceBlushTiny", Folder = "Assets/Art/Characters/Rulers/Tarn", Smoothness = 0.25f, AnimationSet = "RulerBattle", FaceVariantOf = "Tarn_Battle_Nose" },
            new Spec { Name = "Tarn_Battle_FaceSleepy", Folder = "Assets/Art/Characters/Rulers/Tarn", Smoothness = 0.25f, AnimationSet = "RulerBattle", FaceVariantOf = "Tarn_Battle_Nose" },
            new Spec { Name = "Tarn_Battle_FaceSmallIris", Folder = "Assets/Art/Characters/Rulers/Tarn", Smoothness = 0.25f, AnimationSet = "RulerBattle", FaceVariantOf = "Tarn_Battle_Nose" },
            new Spec { Name = "Tarn_Battle_FaceBigIris", Folder = "Assets/Art/Characters/Rulers/Tarn", Smoothness = 0.25f, AnimationSet = "RulerBattle", FaceVariantOf = "Tarn_Battle_Nose" },
            new Spec { Name = "Tarn_Battle_FaceLashes", Folder = "Assets/Art/Characters/Rulers/Tarn", Smoothness = 0.25f, AnimationSet = "RulerBattle", FaceVariantOf = "Tarn_Battle_Nose" },
            new Spec { Name = "Tarn_Battle_FaceSoftMinimal", Folder = "Assets/Art/Characters/Rulers/Tarn", Smoothness = 0.25f, AnimationSet = "RulerBattle", FaceVariantOf = "Tarn_Battle_Nose" },
            new Spec { Name = "Tarn_Battle_FaceCandyEyes", Folder = "Assets/Art/Characters/Rulers/Tarn", Smoothness = 0.25f, AnimationSet = "RulerBattle", FaceVariantOf = "Tarn_Battle_Nose" },
            // Dot-face variations (TarnDotFaceLineup).
            new Spec { Name = "Tarn_Battle_FaceDotBig", Folder = "Assets/Art/Characters/Rulers/Tarn", Smoothness = 0.25f, AnimationSet = "RulerBattle", FaceVariantOf = "Tarn_Battle_Nose" },
            new Spec { Name = "Tarn_Battle_FaceDotThinBrows", Folder = "Assets/Art/Characters/Rulers/Tarn", Smoothness = 0.25f, AnimationSet = "RulerBattle", FaceVariantOf = "Tarn_Battle_Nose" },
            new Spec { Name = "Tarn_Battle_FaceDotBushy", Folder = "Assets/Art/Characters/Rulers/Tarn", Smoothness = 0.25f, AnimationSet = "RulerBattle", FaceVariantOf = "Tarn_Battle_Nose" },
            new Spec { Name = "Tarn_Battle_FaceDotTinyMouth", Folder = "Assets/Art/Characters/Rulers/Tarn", Smoothness = 0.25f, AnimationSet = "RulerBattle", FaceVariantOf = "Tarn_Battle_Nose" },
            new Spec { Name = "Tarn_Battle_FaceDotBlush", Folder = "Assets/Art/Characters/Rulers/Tarn", Smoothness = 0.25f, AnimationSet = "RulerBattle", FaceVariantOf = "Tarn_Battle_Nose" },
            new Spec { Name = "Tarn_Battle_FaceDotBrown", Folder = "Assets/Art/Characters/Rulers/Tarn", Smoothness = 0.25f, AnimationSet = "RulerBattle", FaceVariantOf = "Tarn_Battle_Nose" },
            new Spec { Name = "Tarn_Battle_FaceDotLid", Folder = "Assets/Art/Characters/Rulers/Tarn", Smoothness = 0.25f, AnimationSet = "RulerBattle", FaceVariantOf = "Tarn_Battle_Nose" },
            new Spec { Name = "Tarn_Battle_FaceDotWide", Folder = "Assets/Art/Characters/Rulers/Tarn", Smoothness = 0.25f, AnimationSet = "RulerBattle", FaceVariantOf = "Tarn_Battle_Nose" },
            new Spec { Name = "Tarn_Battle_FaceDotRound", Folder = "Assets/Art/Characters/Rulers/Tarn", Smoothness = 0.25f, AnimationSet = "RulerBattle", FaceVariantOf = "Tarn_Battle_Nose" },
            new Spec { Name = "Tarn_Battle_FaceDotCombo", Folder = "Assets/Art/Characters/Rulers/Tarn", Smoothness = 0.25f, AnimationSet = "RulerBattle", FaceVariantOf = "Tarn_Battle_Nose" },
            // Queen Elara (ruler-elara/g028, sculpted nose): a plain model that borrows Tarn_Battle's rig with the skeleton
            // fitted to her body (Elara_Battle_Joints.json, CharacterJointFit) and her own avatar. Face: the lashes dot face
            // with the pink blush of the plain dot face (ruler-elara g041, Jelmer 2026-12-18: "2 but the pink cheeks from 1").
            new Spec { Name = "Elara_Battle", Folder = "Assets/Art/Characters/Rulers/Elara", Smoothness = 0.25f, AnimationSet = "RulerBattle", RigDonor = "Tarn_Battle" },
            new Spec { Name = "Elara_Battle_FaceDotFace", Folder = "Assets/Art/Characters/Rulers/Elara", Smoothness = 0.25f, AnimationSet = "RulerBattle", FaceVariantOf = "Elara_Battle" },
            // Dot-face variants for Elara's lineup (TarnFaceLineupBuilder.BuildElara).
            new Spec { Name = "Elara_Battle_FaceLashes", Folder = "Assets/Art/Characters/Rulers/Elara", Smoothness = 0.25f, AnimationSet = "RulerBattle", FaceVariantOf = "Elara_Battle" },
            new Spec { Name = "Elara_Battle_FaceThinBrows", Folder = "Assets/Art/Characters/Rulers/Elara", Smoothness = 0.25f, AnimationSet = "RulerBattle", FaceVariantOf = "Elara_Battle" },
            new Spec { Name = "Elara_Battle_FaceRoseLips", Folder = "Assets/Art/Characters/Rulers/Elara", Smoothness = 0.25f, AnimationSet = "RulerBattle", FaceVariantOf = "Elara_Battle" },
            new Spec { Name = "Elara_Battle_FaceEyeshadow", Folder = "Assets/Art/Characters/Rulers/Elara", Smoothness = 0.25f, AnimationSet = "RulerBattle", FaceVariantOf = "Elara_Battle" },
            new Spec { Name = "Elara_Battle_FaceQueen", Folder = "Assets/Art/Characters/Rulers/Elara", Smoothness = 0.25f, AnimationSet = "RulerBattle", FaceVariantOf = "Elara_Battle" },
            // World (overworld) rulers: plain models that borrow Tarn_Battle's rig fitted to their chibi bodies (<Name>_Joints.json)
            // and reuse a shared face set instead of their own sheets (Jelmer 2026-12-18): Tarn's battle face is the male face,
            // Elara's the female face. No face, eye or mouth textures are copied.
            new Spec { Name = "Tarn_World", Folder = "Assets/Art/Characters/Rulers/Tarn", Smoothness = 0.25f, AnimationSet = "RulerBattle", RigDonor = "Tarn_Battle", FaceSet = MaleFace },
            new Spec { Name = "Elara_World", Folder = "Assets/Art/Characters/Rulers/Elara", Smoothness = 0.25f, AnimationSet = "RulerBattle", RigDonor = "Tarn_Battle", FaceSet = FemaleFace },
            new Spec { Name = "Base_World", Folder = "Assets/Art/Characters/Rulers/Base", Smoothness = 0.25f, AnimationSet = "RulerBattle", RigDonor = "Tarn_Battle", FaceSet = MaleFace },
            // The base world figure (ruler-base-world): the faceless dummy every world ruler shares the body of, and the one that
            // goes through Mixamo. Static until its Mixamo rig is back: the face and expressions work without a rig.
            new Spec { Name = "WorldBase_World", Folder = "Assets/Art/Characters/Rulers/WorldBase", Smoothness = 0.25f, FaceSet = MaleFace, Static = true },
            // The 26 world rulers on the base figure (2026-12-21): faceless Tripo models of the approved on-base fronts, face
            // cells from the base (Tools/Rulers/face_cells.py), static until the base's Mixamo rig is fitted to each of them.
            // Tarn and Elara keep their older rigged world models; the new ones are <Name>_World2.
            new Spec { Name = "Aldebert_World", Folder = "Assets/Art/Characters/Rulers/Aldebert", Smoothness = 0.25f, FaceSet = MaleFace, Static = true },
            new Spec { Name = "Altan_World", Folder = "Assets/Art/Characters/Rulers/Altan", Smoothness = 0.25f, FaceSet = FemaleFace, Static = true },
            new Spec { Name = "Amaru_World", Folder = "Assets/Art/Characters/Rulers/Amaru", Smoothness = 0.25f, FaceSet = MaleFace, Static = true },
            new Spec { Name = "Corvin_World", Folder = "Assets/Art/Characters/Rulers/Corvin", Smoothness = 0.25f, FaceSet = MaleFace, Static = true },
            new Spec { Name = "Elara_World2", Folder = "Assets/Art/Characters/Rulers/Elara", Smoothness = 0.25f, FaceSet = FemaleFace, Static = true },
            new Spec { Name = "Fergus_World", Folder = "Assets/Art/Characters/Rulers/Fergus", Smoothness = 0.25f, FaceSet = MaleFace, Static = true },
            new Spec { Name = "Hyeon_World", Folder = "Assets/Art/Characters/Rulers/Hyeon", Smoothness = 0.25f, FaceSet = MaleFace, Static = true },
            new Spec { Name = "Irenya_World", Folder = "Assets/Art/Characters/Rulers/Irenya", Smoothness = 0.25f, FaceSet = FemaleFace, Static = true },
            new Spec { Name = "Isolde_World", Folder = "Assets/Art/Characters/Rulers/Isolde", Smoothness = 0.25f, FaceSet = FemaleFace, Static = true },
            new Spec { Name = "Kallista_World", Folder = "Assets/Art/Characters/Rulers/Kallista", Smoothness = 0.25f, FaceSet = FemaleFace, Static = true },
            new Spec { Name = "Kaveh_World", Folder = "Assets/Art/Characters/Rulers/Kaveh", Smoothness = 0.25f, FaceSet = MaleFace, Static = true },
            new Spec { Name = "Konrad_World", Folder = "Assets/Art/Characters/Rulers/Konrad", Smoothness = 0.25f, FaceSet = MaleFace, Static = true },
            new Spec { Name = "Longwei_World", Folder = "Assets/Art/Characters/Rulers/Longwei", Smoothness = 0.25f, FaceSet = MaleFace, Static = true },
            new Spec { Name = "Margaux_World", Folder = "Assets/Art/Characters/Rulers/Margaux", Smoothness = 0.25f, FaceSet = FemaleFace, Static = true },
            new Spec { Name = "Morwen_World", Folder = "Assets/Art/Characters/Rulers/Morwen", Smoothness = 0.25f, FaceSet = FemaleFace, Static = true },
            new Spec { Name = "Ragnvald_World", Folder = "Assets/Art/Characters/Rulers/Ragnvald", Smoothness = 0.25f, FaceSet = MaleFace, Static = true },
            new Spec { Name = "Rajan_World", Folder = "Assets/Art/Characters/Rulers/Rajan", Smoothness = 0.25f, FaceSet = MaleFace, Static = true },
            new Spec { Name = "Rodrigo_World", Folder = "Assets/Art/Characters/Rulers/Rodrigo", Smoothness = 0.25f, FaceSet = MaleFace, Static = true },
            new Spec { Name = "Sakuya_World", Folder = "Assets/Art/Characters/Rulers/Sakuya", Smoothness = 0.25f, FaceSet = FemaleFace, Static = true },
            new Spec { Name = "Sigrun_World", Folder = "Assets/Art/Characters/Rulers/Sigrun", Smoothness = 0.25f, FaceSet = FemaleFace, Static = true },
            new Spec { Name = "Sundi_World", Folder = "Assets/Art/Characters/Rulers/Sundi", Smoothness = 0.25f, FaceSet = MaleFace, Static = true },
            new Spec { Name = "Tarn_World2", Folder = "Assets/Art/Characters/Rulers/Tarn", Smoothness = 0.25f, FaceSet = MaleFace, Static = true },
            new Spec { Name = "Theron_World", Folder = "Assets/Art/Characters/Rulers/Theron", Smoothness = 0.25f, FaceSet = MaleFace, Static = true },
            new Spec { Name = "Vasilisa_World", Folder = "Assets/Art/Characters/Rulers/Vasilisa", Smoothness = 0.25f, FaceSet = FemaleFace, Static = true },
            new Spec { Name = "Xochitl_World", Folder = "Assets/Art/Characters/Rulers/Xochitl", Smoothness = 0.25f, FaceSet = FemaleFace, Static = true },
            new Spec { Name = "Zahra_World", Folder = "Assets/Art/Characters/Rulers/Zahra", Smoothness = 0.25f, FaceSet = FemaleFace, Static = true },
            // The rest of the roster is added here as each ruler is made (Tools/Rulers, shared faces by sex).
        };

        const string PrefabFolder = "Assets/Prefabs/Characters";
        const string CharacterShader = "SpinRivals/Character";

        [MenuItem("Spin Rivals/Characters/Build All Character Prefabs")]
        public static void BuildAll()
        {
            foreach (var s in Characters) Build(s);
        }

        /// <summary>Builds and captures only the characters whose name starts with <paramref name="prefix"/> (their rig donor must have its FBX imported).</summary>
        public static void BuildOnly(string prefix)
        {
            foreach (var s in Characters) if (s.Name.StartsWith(prefix)) Build(s);
            foreach (var s in Characters) if (s.Name.StartsWith(prefix) && string.IsNullOrEmpty(s.FaceVariantOf)) Capture(s);
        }

        public static void BuildWorldBatch()
        {
            int code = 0;
            try { foreach (var s in Characters) if (s.Name.EndsWith("_World")) { Build(s); Capture(s); } }
            catch (System.Exception e) { Debug.LogException(e); code = 1; }
            EditorApplication.Exit(code);
        }

        /// <summary>The roster rulers made with Tools/Rulers (every <c>_Battle</c> and <c>_World</c> spec with a shared face), then the lineup scene.</summary>
        public static void BuildRulersBatch()
        {
            int code = 0;
            try
            {
                // RULERS_ONLY=Name1,Name2 rebuilds just those (the lineup is always rebuilt).
                var only = System.Environment.GetEnvironmentVariable("RULERS_ONLY");
                var pick = string.IsNullOrEmpty(only) ? null : new HashSet<string>(only.Split(','));
                foreach (var s in Characters)
                    if (!string.IsNullOrEmpty(s.FaceSet) && System.IO.File.Exists($"{s.Folder}/{s.Name}.fbx") && (pick == null || pick.Contains(s.Name))) { Build(s); Capture(s); }
                AllRulersLineupBuilder.Build();
            }
            catch (System.Exception e) { Debug.LogException(e); code = 1; }
            EditorApplication.Exit(code);
        }

        public static void BuildElaraBatch()
        {
            int code = 0;
            try { BuildOnly("Elara_"); }
            catch (System.Exception e) { Debug.LogException(e); code = 1; }
            EditorApplication.Exit(code);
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

        // The avatar must be built from this FBX. A meta left over from an earlier FBX keeps the old bone positions
        // ("Avatar Rig Configuration mis-match"), and writing the bind pose in by hand is wrong too: Unity takes the
        // description's skeleton as the T-pose, so an A-pose bind put every clip's arms 45 degrees too high. So: clear
        // the description and let Unity auto-map the bones and straighten the pose into a T-pose itself.
        static void RebuildAvatar(ModelImporter importer, string fbx)
        {
            var desc = importer.humanDescription;
            desc.human = new HumanBone[0];
            desc.skeleton = new SkeletonBone[0];
            importer.humanDescription = desc;
            importer.animationType = ModelImporterAnimationType.Generic;
            importer.SaveAndReimport();
            importer.animationType = ModelImporterAnimationType.Human;
            importer.avatarSetup = ModelImporterAvatarSetup.CreateFromThisModel;
            importer.SaveAndReimport();
            var d = importer.humanDescription;
            Debug.Log($"[CharacterPrefabBuilder] avatar auto-mapped: {d.human.Length} human bones, {d.skeleton.Length} skeleton bones");
        }

        public static GameObject Build(Spec s)
        {
            if (!string.IsNullOrEmpty(s.FaceVariantOf)) return BuildFaceVariant(s);
            string fbx = $"{s.Folder}/{s.Name}.fbx";
            string albedoPath = $"{s.Folder}/{s.Name}_Albedo.png";
            string facesPath = $"{FacePrefix(s)}_Faces.png";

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

            if (s.Static) return BuildStatic(s, fbx, mat);
            if (!string.IsNullOrEmpty(s.RigDonor)) return BuildWithDonorRig(s, fbx, mat);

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
            if (!string.IsNullOrEmpty(s.AnimationSet))
                animator.runtimeAnimatorController = BuildAnimationSet(s.AnimationSet, fbx);
            var face = inst.GetComponent<FaceController>() ?? inst.AddComponent<FaceController>();
            var so = new SerializedObject(face);
            so.FindProperty("faceRenderer").objectReferenceValue = renderer;
            so.FindProperty("faceMaterialIndex").intValue = faceIndex;
            AssignTalkAtlas(so, s);
            so.ApplyModifiedPropertiesWithoutUndo();

            Directory.CreateDirectory(PrefabFolder);
            string prefabPath = $"{PrefabFolder}/{s.Name}.prefab";
            var prefab = PrefabUtility.SaveAsPrefabAsset(inst, prefabPath);
            Object.DestroyImmediate(inst);
            Debug.Log($"[CharacterPrefabBuilder] built {prefabPath}");
            return prefab;
        }

        // A plain model with no rig at all: CharacterFacePostprocessor still adds the face UVs at import (it only needs
        // <Name>_Face.json and <Name>_FaceMask.png), so the prefab is the mesh, the shared body material and a
        // FaceController on its MeshRenderer. Every expression and the talking layers work; nothing moves.
        static GameObject BuildStatic(Spec s, string fbx, Material mat)
        {
            var importer = (ModelImporter)AssetImporter.GetAtPath(fbx);
            importer.importAnimation = false;
            importer.importCameras = false;
            importer.importLights = false;
            importer.importNormals = ModelImporterNormals.Import;
            importer.materialImportMode = ModelImporterMaterialImportMode.None;
            importer.animationType = ModelImporterAnimationType.None;
            importer.bakeAxisConversion = false;
            importer.SaveAndReimport();

            var model = AssetDatabase.LoadAssetAtPath<GameObject>(fbx);
            var inst = (GameObject)PrefabUtility.InstantiatePrefab(model);
            PrefabUtility.UnpackPrefabInstance(inst, PrefabUnpackMode.Completely, InteractionMode.AutomatedAction);
            inst.name = s.Name;
            inst.transform.SetPositionAndRotation(Vector3.zero, Quaternion.identity);
            var renderer = inst.GetComponentInChildren<MeshRenderer>();
            var mesh = renderer.GetComponent<MeshFilter>().sharedMesh;
            var mats = new Material[mesh.subMeshCount];
            for (int m = 0; m < mats.Length; m++) mats[m] = mat;
            renderer.sharedMaterials = mats;
            renderer.name = $"{s.Name}_Body";

            var face = inst.GetComponent<FaceController>() ?? inst.AddComponent<FaceController>();
            var so = new SerializedObject(face);
            so.FindProperty("faceRenderer").objectReferenceValue = renderer;
            so.FindProperty("faceMaterialIndex").intValue = 0;
            AssignTalkAtlas(so, s);
            so.ApplyModifiedPropertiesWithoutUndo();

            Directory.CreateDirectory(PrefabFolder);
            string prefabPath = $"{PrefabFolder}/{s.Name}.prefab";
            var prefab = PrefabUtility.SaveAsPrefabAsset(inst, prefabPath);
            Object.DestroyImmediate(inst);
            Debug.Log($"[CharacterPrefabBuilder] built {prefabPath} (static, no rig)");
            return prefab;
        }

        /// <summary>Batch: every static (unrigged) spec whose FBX exists, with check images, then the static lineup.</summary>
        public static void BuildStaticBatch()
        {
            int code = 0;
            try
            {
                var only = System.Environment.GetEnvironmentVariable("RULERS_ONLY");
                var pick = string.IsNullOrEmpty(only) ? null : new HashSet<string>(only.Split(','));
                foreach (var s in Characters)
                    if (s.Static && File.Exists($"{s.Folder}/{s.Name}.fbx") && (pick == null || pick.Contains(s.Name))) { Build(s); Capture(s); }
                WorldRulersLineupBuilder.Build();
            }
            catch (System.Exception e) { Debug.LogException(e); code = 1; }
            EditorApplication.Exit(code);
        }

        // A plain model (no rig) that borrows another character's Mixamo rig: the donor FBX stays untouched, its
        // skeleton, avatar and skin weights are reused, and the new mesh gets the weights in CharacterRigTransfer.
        static GameObject BuildWithDonorRig(Spec s, string fbx, Material mat)
        {
            var donor = System.Array.Find(Characters, c => c.Name == s.RigDonor);
            if (string.IsNullOrEmpty(donor.Name)) throw new System.Exception($"{s.Name}: rig donor {s.RigDonor} is not in the list");
            string donorFbx = $"{donor.Folder}/{donor.Name}.fbx";

            var importer = (ModelImporter)AssetImporter.GetAtPath(fbx);
            importer.importAnimation = false;
            importer.importCameras = false;
            importer.importLights = false;
            importer.importNormals = ModelImporterNormals.Import;
            importer.materialImportMode = ModelImporterMaterialImportMode.None;
            importer.animationType = ModelImporterAnimationType.None;
            importer.isReadable = true;
            importer.bakeAxisConversion = false;
            importer.SaveAndReimport();

            var model = AssetDatabase.LoadAssetAtPath<GameObject>(fbx);
            var donorModel = AssetDatabase.LoadAssetAtPath<GameObject>(donorFbx);
            var inst = (GameObject)PrefabUtility.InstantiatePrefab(donorModel);
            PrefabUtility.UnpackPrefabInstance(inst, PrefabUnpackMode.Completely, InteractionMode.AutomatedAction);
            inst.name = s.Name;
            inst.transform.SetPositionAndRotation(Vector3.zero, Quaternion.identity);
            var renderer = inst.GetComponentInChildren<SkinnedMeshRenderer>();

            // The donor's avatar, or (fitted skeleton) the ruler's own one below. Setting an Animator's avatar or controller
            // puts the bones back in the pose it first saw, so a fitted pose is restored before saving.
            Avatar avatar = null;
            foreach (var o in AssetDatabase.LoadAllAssetsAtPath(donorFbx)) if (o is Avatar a) avatar = a;
            if (!inst.TryGetComponent(out Animator animator)) animator = inst.AddComponent<Animator>();
            animator.avatar = avatar;
            animator.applyRootMotion = false;

            // A body unlike the donor's: fit the donor's skeleton to this model's joints first (<Name>_Joints.json).
            string jointsJson = $"{s.Folder}/{s.Name}_Joints.json";
            CharacterJointFit.Result fit = null;
            if (File.Exists(jointsJson))
                fit = CharacterJointFit.Fit(jointsJson, inst, renderer, CharacterRigTransfer.DonorBounds(donorModel), s.Name);

            var mesh = CharacterRigTransfer.Transfer(model, donorModel, $"{s.Folder}/{s.Name}_Skinned.asset", fit);
            if (fit != null)
            {
                avatar = CharacterJointFit.BuildAvatar(donorFbx, inst, fit, $"{s.Folder}/{s.Name}_Avatar.asset");
                animator.avatar = avatar;
            }
            Debug.Log($"[CharacterPrefabBuilder] {s.Name}: rig from {donor.Name}{(fit != null ? ", fitted to its joints" : "")}, avatar valid={(avatar != null && avatar.isValid)} human={(avatar != null && avatar.isHuman)}");
            renderer.sharedMesh = mesh;
            // localBounds stay the donor's: they are measured from the root bone, and the body is the same size.
            renderer.name = $"{s.Name}_Body";
            var mats = new Material[mesh.subMeshCount];
            for (int m = 0; m < mats.Length; m++) mats[m] = mat;
            renderer.sharedMaterials = mats;

            // The donor's skin fixes came along with its weights, but where this model's cloth hangs lower than the
            // donor's, the extra hem took leg weight from the nearest donor vertices: its own _Skin.json fixes that.
            string skinJson = $"{s.Folder}/{s.Name}_Skin.json";
            var hipsBone = renderer.bones.FirstOrDefault(t => t && t.name.EndsWith("Hips"));
            if (File.Exists(skinJson) && hipsBone != null)
            {
                var toRoot = inst.transform.worldToLocalMatrix * renderer.transform.localToWorldMatrix;
                CharacterSkinPostprocessor.ApplyRules(skinJson, $"{s.Folder}/{s.Name}_Albedo.png", mesh, renderer.bones, toRoot,
                    inst.transform.InverseTransformPoint(hipsBone.position), s.Name);
                EditorUtility.SetDirty(mesh);
                AssetDatabase.SaveAssets();
            }

            if (!string.IsNullOrEmpty(s.AnimationSet))
                animator.runtimeAnimatorController = BuildAnimationSet(s.AnimationSet, donorFbx);
            var face = inst.GetComponent<FaceController>() ?? inst.AddComponent<FaceController>();
            var so = new SerializedObject(face);
            so.FindProperty("faceRenderer").objectReferenceValue = renderer;
            so.FindProperty("faceMaterialIndex").intValue = 0;
            AssignTalkAtlas(so, s);
            so.ApplyModifiedPropertiesWithoutUndo();

            Directory.CreateDirectory(PrefabFolder);
            string prefabPath = $"{PrefabFolder}/{s.Name}.prefab";
            if (fit != null)
            {
                fit.Restore();
                var arm = renderer.bones.First(b => b && b.name.EndsWith("LeftArm"));
                Debug.Log($"[CharacterPrefabBuilder] {s.Name}: fitted bind pose kept, LeftArm at {inst.transform.InverseTransformPoint(arm.position):F3}");
            }
            var prefab = PrefabUtility.SaveAsPrefabAsset(inst, prefabPath);
            Object.DestroyImmediate(inst);
            Debug.Log($"[CharacterPrefabBuilder] built {prefabPath} (rig from {donor.Name})");
            return prefab;
        }

        // A copy of another character's prefab with its own face atlas: the base's albedo, mesh, rig, animations
        // and FaceController, and a material <Name>_Body.mat whose _FaceAtlas is <Name>_Faces.png.
        // Talking layers next to the model (Tools/Faces/make_layer_atlases.py), if there are any: <Name>_Eyes.png
        // (the faces without mouths) and <Name>_Mouths.png, <Name>_Mouths2.png ... (mouth-only atlases) become the
        // FaceController's talking layers; otherwise the fields are cleared.
        static void AssignTalkAtlas(SerializedObject faceSo, Spec s)
        {
            Texture2D Load(string path)
            {
                if (!File.Exists(path)) return null;
                SetupTexture(path, true);
                return AssetDatabase.LoadAssetAtPath<Texture2D>(path);
            }
            var eyes = Load($"{FacePrefix(s)}_Eyes.png");
            var mouths = new List<Texture2D>();
            for (int k = 1; eyes != null; k++)
            {
                var m = Load($"{FacePrefix(s)}_Mouths{(k == 1 ? "" : k.ToString())}.png");
                if (m == null) break;
                mouths.Add(m);
            }
            faceSo.FindProperty("eyesAtlas").objectReferenceValue = mouths.Count > 0 ? eyes : null;
            var arr = faceSo.FindProperty("mouthAtlases");
            arr.arraySize = mouths.Count;
            for (int k = 0; k < mouths.Count; k++) arr.GetArrayElementAtIndex(k).objectReferenceValue = mouths[k];
        }

        static GameObject BuildFaceVariant(Spec s)
        {
            var baseSpec = System.Array.Find(Characters, c => c.Name == s.FaceVariantOf);
            if (string.IsNullOrEmpty(baseSpec.Name)) throw new System.Exception($"{s.Name}: face variant base {s.FaceVariantOf} is not in the list");
            var basePrefab = AssetDatabase.LoadAssetAtPath<GameObject>($"{PrefabFolder}/{baseSpec.Name}.prefab");
            if (basePrefab == null) throw new System.Exception($"{s.Name}: build {baseSpec.Name} first");

            string facesPath = $"{s.Folder}/{s.Name}_Faces.png";
            SetupTexture(facesPath, true);
            var baseMat = AssetDatabase.LoadAssetAtPath<Material>($"{baseSpec.Folder}/{baseSpec.Name}_Body.mat");
            var mat = GetOrCreateMaterial($"{s.Folder}/{s.Name}_Body.mat", CharacterShader);
            mat.CopyPropertiesFromMaterial(baseMat);
            mat.SetTexture("_FaceAtlas", AssetDatabase.LoadAssetAtPath<Texture2D>(facesPath));
            mat.SetFloat("_Smoothness", s.Smoothness);
            EditorUtility.SetDirty(mat);
            AssetDatabase.SaveAssets();

            var inst = (GameObject)PrefabUtility.InstantiatePrefab(basePrefab);
            PrefabUtility.UnpackPrefabInstance(inst, PrefabUnpackMode.Completely, InteractionMode.AutomatedAction);
            inst.name = s.Name;
            var variantFace = new SerializedObject(inst.GetComponent<FaceController>());
            AssignTalkAtlas(variantFace, s);
            variantFace.ApplyModifiedPropertiesWithoutUndo();
            foreach (var r in inst.GetComponentsInChildren<Renderer>())
            {
                var mats = r.sharedMaterials;
                for (int m = 0; m < mats.Length; m++) if (mats[m] == baseMat) mats[m] = mat;
                r.sharedMaterials = mats;
            }

            Directory.CreateDirectory(PrefabFolder);
            string prefabPath = $"{PrefabFolder}/{s.Name}.prefab";
            var prefab = PrefabUtility.SaveAsPrefabAsset(inst, prefabPath);
            Object.DestroyImmediate(inst);
            Debug.Log($"[CharacterPrefabBuilder] built {prefabPath} (face variant of {baseSpec.Name}, atlas {facesPath})");
            return prefab;
        }

        const string AnimationRoot = "Assets/Art/Characters/Animations";

        // Mixamo clips (downloaded "without skin") share the 65 mixamorig: bone names, so they use the
        // character's avatar. They loop and play in place: root rotation and height baked into the pose, and
        // forward movement dropped because the Animator has root motion off. Returns <Set>.controller with a
        // Walk state (the default) and one state per clip.
        static RuntimeAnimatorController BuildAnimationSet(string set, string characterFbx)
        {
            string folder = $"{AnimationRoot}/{set}";
            Avatar avatar = null;
            foreach (var o in AssetDatabase.LoadAllAssetsAtPath(characterFbx)) if (o is Avatar a) avatar = a;
            var clips = new List<AnimationClip>();
            foreach (var guid in AssetDatabase.FindAssets("t:Model", new[] { folder }))
            {
                string path = AssetDatabase.GUIDToAssetPath(guid);
                var mi = (ModelImporter)AssetImporter.GetAtPath(path);
                mi.animationType = ModelImporterAnimationType.Human;
                mi.avatarSetup = ModelImporterAvatarSetup.CopyFromOther;
                mi.sourceAvatar = avatar;
                mi.importAnimation = true;
                mi.materialImportMode = ModelImporterMaterialImportMode.None;
                var src = mi.defaultClipAnimations;
                foreach (var c in src)
                {
                    c.name = Path.GetFileNameWithoutExtension(path);
                    c.loopTime = true;
                    c.loopPose = true;
                    c.lockRootRotation = true; c.keepOriginalOrientation = true;
                    c.lockRootHeightY = true; c.keepOriginalPositionY = false; c.heightFromFeet = true;
                    c.lockRootPositionXZ = false;
                }
                mi.clipAnimations = src;
                mi.SaveAndReimport();
                foreach (var o in AssetDatabase.LoadAllAssetsAtPath(path))
                    if (o is AnimationClip clip && !clip.name.StartsWith("__preview__")) clips.Add(clip);
            }
            string ctrlPath = $"{folder}/{set}.controller";
            AssetDatabase.DeleteAsset(ctrlPath);
            var ctrl = UnityEditor.Animations.AnimatorController.CreateAnimatorControllerAtPath(ctrlPath);
            var sm = ctrl.layers[0].stateMachine;
            foreach (var clip in clips.OrderBy(c => c.name == "Walking" ? 0 : 1))
            {
                var st = sm.AddState(clip.name == "Walking" ? "Walk" : clip.name);
                st.motion = clip;
                Debug.Log($"[CharacterPrefabBuilder] {set}: clip {clip.name} {clip.length:0.00}s loop={clip.isLooping} human={clip.isHumanMotion}");
            }
            AssetDatabase.SaveAssets();
            return ctrl;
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
                // A static (unrigged) model has a MeshRenderer and no Animator: only the body and face shots apply.
                var r = ch.GetComponentInChildren<SkinnedMeshRenderer>();
                Renderer anyR = r != null ? (Renderer)r : ch.GetComponentInChildren<MeshRenderer>();
                var b = anyR.bounds;
                var anim = ch.GetComponent<Animator>();
                var head = anim ? anim.GetBoneTransform(HumanBodyBones.Head) : null;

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

                // A camera rendered by hand in the Editor does not re-skin the mesh, so a posed or animated frame
                // would still show the bind pose. Bake the current pose into a plain mesh and render that instead.
                void PosedShot(string file, Vector3 target, float yaw, float dist, int size)
                {
                    var baked = new Mesh();
                    r.BakeMesh(baked, true);
                    var go = new GameObject("BakedPose");
                    SceneManager_Move(go, scene);
                    go.transform.SetPositionAndRotation(r.transform.position, r.transform.rotation);
                    go.AddComponent<MeshFilter>().sharedMesh = baked;
                    var mr = go.AddComponent<MeshRenderer>();
                    mr.sharedMaterials = r.sharedMaterials;
                    var mpb = new MaterialPropertyBlock();
                    r.GetPropertyBlock(mpb, 0);
                    mr.SetPropertyBlock(mpb, 0);
                    r.enabled = false;
                    Shot(file, target, yaw, dist, size);
                    r.enabled = true;
                    Object.DestroyImmediate(go);
                    Object.DestroyImmediate(baked);
                }

                float bodyDist = b.size.y * 2.1f;
                Vector3 headPos = head ? new Vector3(head.position.x, Mathf.Lerp(head.position.y, b.max.y, 0.4f), head.position.z)
                    : r == null ? new Vector3(b.center.x, b.min.y + 0.72f * b.size.y, b.center.z) : b.center;
                float headDist = b.size.y * (r == null ? 1.1f : 0.55f);  // a static model has no head bone: aim at the face from further out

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
                if (anim != null && anim.avatar != null && anim.avatar.isHuman)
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
                    PosedShot("humanoid-pose-front.png", c, 0f, bodyDist, 768);
                    PosedShot("humanoid-pose-side.png", c, 90f, bodyDist, 768);
                    handler.Dispose();
                }

                // Walk check: step the Animator through one loop of the default state, side and front strips,
                // plus the first and last frame from the side to see that the loop closes.
                if (anim != null && anim.runtimeAnimatorController != null && anim.runtimeAnimatorController.animationClips.Length > 0)
                {
                    var clip = anim.runtimeAnimatorController.animationClips[0];
                    var smr2 = ch.GetComponentInChildren<SkinnedMeshRenderer>();
                    smr2.updateWhenOffscreen = true;
                    // Stepping the Animator by hand in the Editor moves the bones but not the skinning, so the clip is
                    // sampled straight onto the bones instead (the controller's default state plays this same clip).
                    const int n = 8;
                    float step = clip.length / n;
                    Vector3[] firstVerts = null;
                    for (int i = 0; i <= n; i++)
                    {
                        clip.SampleAnimation(ch, i * step);
                        var hips = anim.GetBoneTransform(HumanBodyBones.Hips);
                        Vector3 c = new Vector3(ch.transform.position.x, b.center.y, ch.transform.position.z);
                        PosedShot($"walk-side-{i:00}.png", c, 90f, bodyDist, 512);
                        if (i < n) PosedShot($"walk-front-{i:00}.png", c, 0f, bodyDist, 512);
                        if (i < n) PosedShot($"walk-back-{i:00}.png", c, 180f, bodyDist, 512);
                        var probe = new Mesh(); r.BakeMesh(probe, true); var vs = probe.vertices; Object.DestroyImmediate(probe);
                        if (firstVerts == null) firstVerts = vs;
                        float maxMove = 0f; for (int v = 0; v < vs.Length; v++) maxMove = Mathf.Max(maxMove, (vs[v] - firstVerts[v]).magnitude);
                        Debug.Log($"[CharacterPrefabBuilder] walk frame {i}: baked mesh max move from frame 0 = {maxMove:0.000}");
                        Debug.Log($"[CharacterPrefabBuilder] walk t={i * step:0.00}s hips {(hips ? hips.position : Vector3.zero)}");
                    }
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
