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
        }

        public const string MaleFace = "Assets/Art/Characters/Rulers/Tarn/Tarn_Battle_Nose";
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
            // The rest of the roster is added here as each ruler is made (Tools/Rulers, shared faces by sex).
