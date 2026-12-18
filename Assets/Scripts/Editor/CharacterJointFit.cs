using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;

namespace SpinRivals.EditorTools
{
    /// <summary>
    /// Fits a borrowed rig to a ruler whose body differs from the donor's (Docs/Styleguide/character-pipeline.md,
    /// "Fitting a borrowed rig to another body"). <c>Name_Joints.json</c> gives where the ruler's joints are; the
    /// donor's skeleton is moved onto them in its bind pose: a joint whose parent is a limb bone is reached by
    /// turning that parent and lengthening the bone (so every bone keeps its own direction and the Humanoid T-pose
    /// in the donor's description stays valid); any other joint is moved. Then the donor mesh is posed onto the fitted
    /// skeleton (so the weight copy finds the donor's arm where the ruler's arm is), the bind poses are recomputed,
    /// and the ruler gets its own Humanoid avatar: the donor's description with the new bone lengths.
    /// </summary>
    public static class CharacterJointFit
    {
        [System.Serializable] class Joint { public string bone; public float[] p; public bool scaleSubtree; }
        [System.Serializable] class Config { public Joint[] joints; public Joint[] donorCheck; public bool turnBones = true; }

        public class Result
        {
            public Matrix4x4[] Deform;      // per renderer bone, root space: fitted bind * donor bind inverse
            public Matrix4x4[] BindPoses;   // the new bind poses for the renderer's bones
            public List<(Transform t, Vector3 pos, Quaternion rot)> Pose = new List<(Transform, Vector3, Quaternion)>();

            /// <summary>Puts the fitted bind pose back: an Animator writes its first-seen pose back when it rebinds
            /// (setting its avatar or controller), which would undo the fit in the saved prefab.</summary>
            public void Restore() { foreach (var (t, pos, rot) in Pose) { t.localPosition = pos; t.localRotation = rot; } }
        }

        /// <param name="inst">an unpacked instance of the donor model, at the origin</param>
        /// <param name="donorBounds">the donor mesh's bounds in root space (the model is 1 tall in the JSON's space)</param>
        public static Result Fit(string jsonPath, GameObject inst, SkinnedMeshRenderer renderer, Bounds donorBounds, string label)
        {
            var cfg = JsonUtility.FromJson<Config>(File.ReadAllText(jsonPath));
            var bones = inst.GetComponentsInChildren<Transform>(true).ToDictionary(t => Strip(t.name), t => t);
            Transform B(string n) => bones.TryGetValue(n, out var t) ? t : throw new System.Exception($"{label}: no bone {n}");

            // JSON space (Blender: x = the character's left, y = to the back, z = up) to the model's root space.
            float side = Mathf.Sign(inst.transform.InverseTransformPoint(B("LeftArm").position).x);
            float fwd = Mathf.Sign(inst.transform.InverseTransformPoint(B("LeftToeBase").position).z -
                                   inst.transform.InverseTransformPoint(B("LeftFoot").position).z);
            float s = donorBounds.size.y;
            Vector3 ToRoot(float[] p) => new Vector3(donorBounds.center.x + side * s * p[0], donorBounds.min.y + s * p[2],
                                                     donorBounds.center.z - fwd * s * p[1]);
            Vector3 ToWorld(float[] p) => inst.transform.TransformPoint(ToRoot(p));

            if (cfg.donorCheck != null)
                foreach (var c in cfg.donorCheck)
                {
                    var got = inst.transform.InverseTransformPoint(B(c.bone).position);
                    Debug.Log($"[CharacterJointFit] {label}: donor {c.bone} expected {ToRoot(c.p):F3}, is {got:F3} (off {(ToRoot(c.p) - got).magnitude:F4})");
                }

            var smrBones = renderer.bones;
            var oldWorld = smrBones.Select(b => b ? b.localToWorldMatrix : Matrix4x4.identity).ToArray();

            var fitted = new HashSet<Transform>();
            var all = new List<Joint>(cfg.joints);
            foreach (var j in cfg.joints)
                if (j.bone.StartsWith("Left"))
                    all.Add(new Joint { bone = "Right" + j.bone.Substring(4), p = new[] { -j.p[0], j.p[1], j.p[2] }, scaleSubtree = j.scaleSubtree });
            // Left and right interleaved, parents first: the list order is the chain order on each side.
            var ordered = new List<Joint>();
            foreach (var j in cfg.joints)
            {
                ordered.Add(j);
                var r = all.FirstOrDefault(x => x.bone == "Right" + (j.bone.StartsWith("Left") ? j.bone.Substring(4) : "#"));
                if (r != null) ordered.Add(r);
            }
            foreach (var j in ordered)
            {
                var t = B(j.bone);
                var target = ToWorld(j.p);
                var parent = t.parent;
                if (cfg.turnBones && parent != null && fitted.Contains(parent) && IsLimb(Strip(parent.name)))
                {
                    var cur = t.position - parent.position;
                    var want = target - parent.position;
                    parent.rotation = Quaternion.FromToRotation(cur, want) * parent.rotation;
                    float k = want.magnitude / Mathf.Max(cur.magnitude, 1e-6f);
                    if (j.scaleSubtree)
                        foreach (var d in parent.GetComponentsInChildren<Transform>(true)) { if (d != parent) d.localPosition *= k; }
                    else t.localPosition *= k;
                    Debug.Log($"[CharacterJointFit] {label}: {Strip(parent.name)} turned {Vector3.Angle(cur, want):F1} deg, length x{k:F3}{(j.scaleSubtree ? " (whole hand)" : "")}");
                }
                else
                {
                    Debug.Log($"[CharacterJointFit] {label}: {j.bone} moved {(target - t.position).magnitude:F3}");
                    // Move the joint and everything below it (Hips: the whole skeleton); a chain fitted later starts from here.
                    t.position = target;
                }
                fitted.Add(t);
            }
            foreach (var j in ordered)
            {
                float off = (B(j.bone).position - ToWorld(j.p)).magnitude;
                if (off > 0.002f * s) Debug.LogWarning($"[CharacterJointFit] {label}: {j.bone} ends {off:F4} from its target");
            }

            var meshToWorld = renderer.transform.localToWorldMatrix;
            var toRoot = inst.transform.worldToLocalMatrix;
            var res = new Result { Deform = new Matrix4x4[smrBones.Length], BindPoses = new Matrix4x4[smrBones.Length] };
            for (int b = 0; b < smrBones.Length; b++)
            {
                var w = smrBones[b] ? smrBones[b].localToWorldMatrix : Matrix4x4.identity;
                res.Deform[b] = toRoot * w * oldWorld[b].inverse * toRoot.inverse;
                res.BindPoses[b] = w.inverse * meshToWorld;
            }
            foreach (var t in inst.GetComponentsInChildren<Transform>(true)) res.Pose.Add((t, t.localPosition, t.localRotation));
            return res;
        }

        static bool IsLimb(string n) => n.Contains("Shoulder") || n.Contains("Arm") || n.Contains("Hand") || n.Contains("Leg") || n.Contains("Foot");

        static string Strip(string n) { int i = n.IndexOf(':'); return i >= 0 ? n.Substring(i + 1) : n; }

        /// <summary>
        /// The ruler's own Humanoid avatar: the donor's description with this skeleton's bone lengths. Humanoid
        /// retargeting writes bone positions from the avatar, so the donor's avatar would stretch the limbs back to
        /// the donor's lengths. The rotations stay the donor's T-pose: no fitted bone changed its own direction.
        /// </summary>
        public static Avatar BuildAvatar(string donorFbx, GameObject inst, Result fit, string avatarPath)
        {
            var desc = ((ModelImporter)AssetImporter.GetAtPath(donorFbx)).humanDescription;
            fit.Restore();
            var byName = inst.GetComponentsInChildren<Transform>(true).GroupBy(t => t.name).ToDictionary(g => g.Key, g => g.First());
            var skel = desc.skeleton;
            // The description names the donor's root (e.g. "Tarn_Battle(Clone)"): the instance takes that name while the avatar is built.
            string rootName = skel.Select(b => b.name).FirstOrDefault(n => !byName.ContainsKey(n)) ?? inst.name;
            for (int i = 0; i < skel.Length; i++)
                if (byName.TryGetValue(skel[i].name, out var t) && t != inst.transform)
                    skel[i].position = t.localPosition;
            desc.skeleton = skel;
            string keep = inst.name;
            inst.name = rootName;
            var avatar = AvatarBuilder.BuildHumanAvatar(inst, desc);
            inst.name = keep;
            avatar.name = Path.GetFileNameWithoutExtension(avatarPath);
            Debug.Log($"[CharacterJointFit] {keep}: own avatar valid={avatar.isValid} human={avatar.isHuman}");
            AssetDatabase.DeleteAsset(avatarPath);
            AssetDatabase.CreateAsset(avatar, avatarPath);
            AssetDatabase.SaveAssets();
            return avatar;
        }
    }
}
