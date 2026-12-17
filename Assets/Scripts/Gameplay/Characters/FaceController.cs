using UnityEngine;

namespace SpinRivals.Characters
{
    /// <summary>
    /// Shows one cell of the character's face atlas on its face material (shader "SpinRivals/Character Face").
    /// Set an expression from code, a FaceStateBehaviour on an Animator state, or an animation event.
    /// Blinks on its own, and alternates the talk mouth while <see cref="Talking"/> is on.
    /// </summary>
    [DisallowMultipleComponent]
    public class FaceController : MonoBehaviour
    {
        static readonly int FaceCellId = Shader.PropertyToID("_FaceCell");
        static readonly int FaceAtlasId = Shader.PropertyToID("_FaceAtlas");
        static readonly int MouthAtlasId = Shader.PropertyToID("_MouthAtlas");
        static readonly int MouthCellId = Shader.PropertyToID("_MouthCell");
        static readonly int MouthXformId = Shader.PropertyToID("_MouthXform");
        static readonly int MouthPivotId = Shader.PropertyToID("_MouthPivot");

        [Tooltip("The renderer with the face material (the skinned body mesh).")]
        [SerializeField] Renderer faceRenderer;
        [Tooltip("Index of the face material slot on that renderer.")]
        [SerializeField] int faceMaterialIndex = 0;
        [SerializeField] FaceExpression defaultExpression = FaceExpression.Idle;

        [Header("Blink")]
        [SerializeField] bool autoBlink = true;
        [SerializeField] Vector2 blinkInterval = new Vector2(2.5f, 5.5f);
        [SerializeField] float blinkDuration = 0.12f;
        [Tooltip("Blink only over these faces. The blink cell has its own mouth (the idle smile), so blinking " +
                 "over an open-mouthed face would show the wrong mouth.")]
        [SerializeField] FaceExpression[] blinkOver = { FaceExpression.Idle };

        [Header("Talk")]
        [Tooltip("Mouth changes per second while talking.")]
        [SerializeField] float talkRate = 8f;

        [Header("Talking layers")]
        [Tooltip("The face atlas with every mouth removed (Tools/Faces/make_layer_atlases.py): eyes, brows and paint only.")]
        [SerializeField] Texture eyesAtlas;
        [Tooltip("Mouth-only atlases on the same layout, placed on the face's mouth (speech mouths, expressive mouths).")]
        [SerializeField] Texture[] mouthAtlases;
        [Tooltip("Top centre of the face's mouth in cell UV (v up): the point the mouth layer stretches from.")]
        [SerializeField] Vector2 mouthPivot = new Vector2(0.5f, 0.305f);

        [Header("Editor preview")]
        [SerializeField] FaceExpression previewExpression = FaceExpression.Idle;

        MaterialPropertyBlock block;
        FaceExpression current;
        float holdUntil = -1f;
        float nextBlink;
        float blinkEnd = -1f;
        float talkTimer;
        bool mouthOpen;
        int shownCell = -1;
        Texture shownAtlas;
        bool talking;
        int talkEyes, talkAtlasIndex, talkMouth;
        Vector4 talkXform;

        public FaceExpression Current => current;
        public FaceExpression Default => defaultExpression;
        public bool Talking { get; set; }

        /// <summary>Show an expression. With holdSeconds above zero it returns to the default face afterwards.</summary>
        public void SetExpression(FaceExpression expression, float holdSeconds = 0f)
        {
            current = expression;
            holdUntil = holdSeconds > 0f ? Time.time + holdSeconds : -1f;
            blinkEnd = -1f;
            Refresh();
        }

        public void ResetToDefault() => SetExpression(defaultExpression);

        public bool HasTalkLayers => eyesAtlas != null && mouthAtlases != null && mouthAtlases.Length > 0;

        /// <summary>
        /// Talking: the eyes and brows of an expression with a separate mouth (atlas index, cell 0-15), moved by offset and
        /// stretched by scale (cell units, around the mouth's top centre). Holds until ClearTalk.
        /// </summary>
        public void SetTalkFace(FaceExpression eyes, int atlas, int mouthCell, Vector2 offset, Vector2 scale)
        {
            if (!HasTalkLayers) return;
            talking = true;
            talkEyes = (int)eyes;
            talkAtlasIndex = Mathf.Clamp(atlas, 0, mouthAtlases.Length - 1);
            talkMouth = Mathf.Clamp(mouthCell, 0, 15);
            talkXform = new Vector4(offset.x, offset.y, scale.x, scale.y);
            blinkEnd = -1f;
            shownCell = -1;
            Refresh();
        }

        public void ClearTalk()
        {
            if (!talking) return;
            talking = false;
            shownCell = -1;
            Refresh();
        }

        /// <summary>For animation events: the expression's name or cell number.</summary>
        public void SetExpressionByName(string expression)
        {
            if (System.Enum.TryParse(expression, true, out FaceExpression e)) SetExpression(e);
            else Debug.LogWarning($"FaceController: unknown expression '{expression}'", this);
        }

        void Reset()
        {
            faceRenderer = GetComponentInChildren<SkinnedMeshRenderer>();
        }

        void Awake()
        {
            current = defaultExpression;
            ScheduleBlink();
        }

        void OnEnable() => Refresh();

        void Update()
        {
            float t = Time.time;
            if (holdUntil > 0f && t >= holdUntil)
            {
                holdUntil = -1f;
                current = defaultExpression;
            }

            if (Talking)
            {
                talkTimer += Time.deltaTime * talkRate;
                if (talkTimer >= 1f)
                {
                    talkTimer -= Mathf.Floor(talkTimer);
                    mouthOpen = !mouthOpen;
                }
            }
            else
            {
                mouthOpen = false;
                talkTimer = 0f;
            }

            if (autoBlink && t >= nextBlink)
            {
                if (CanBlinkOver(current) && !mouthOpen && !talking) blinkEnd = t + blinkDuration;
                ScheduleBlink();
            }

            Refresh();
        }

        bool CanBlinkOver(FaceExpression e)
        {
            foreach (var b in blinkOver) if (b == e) return true;
            return false;
        }

        void ScheduleBlink() => nextBlink = Time.time + Random.Range(blinkInterval.x, blinkInterval.y);

        void Refresh()
        {
            if (talking) { ApplyTalk(); return; }
            var shown = current;
            if (mouthOpen) shown = FaceExpression.Talk;
            else if (Time.time < blinkEnd) shown = FaceExpression.Blink;
            Apply((int)shown);
        }

        Texture BaseAtlas()
        {
            var mats = faceRenderer.sharedMaterials;
            return faceMaterialIndex < mats.Length && mats[faceMaterialIndex] != null ? mats[faceMaterialIndex].GetTexture(FaceAtlasId) : null;
        }

        void Apply(int cell)
        {
            if (faceRenderer == null) return;
            var atlas = BaseAtlas();
            if (cell == shownCell && atlas == shownAtlas) return;
            block ??= new MaterialPropertyBlock();
            faceRenderer.GetPropertyBlock(block, faceMaterialIndex);
            block.SetFloat(FaceCellId, cell);
            if (atlas != null) block.SetTexture(FaceAtlasId, atlas);
            block.SetFloat(MouthCellId, -1f);
            faceRenderer.SetPropertyBlock(block, faceMaterialIndex);
            shownCell = cell;
            shownAtlas = atlas;
        }

        void ApplyTalk()
        {
            if (faceRenderer == null) return;
            block ??= new MaterialPropertyBlock();
            faceRenderer.GetPropertyBlock(block, faceMaterialIndex);
            block.SetTexture(FaceAtlasId, eyesAtlas);
            block.SetFloat(FaceCellId, talkEyes);
            block.SetTexture(MouthAtlasId, mouthAtlases[talkAtlasIndex]);
            block.SetFloat(MouthCellId, talkMouth);
            block.SetVector(MouthXformId, talkXform);
            block.SetVector(MouthPivotId, new Vector4(mouthPivot.x, mouthPivot.y, 0f, 0f));
            faceRenderer.SetPropertyBlock(block, faceMaterialIndex);
            shownCell = -1;
            shownAtlas = eyesAtlas;
        }

        void OnValidate()
        {
            if (Application.isPlaying || faceRenderer == null) return;
            shownCell = -1;
            shownAtlas = null;
            Apply((int)previewExpression);
        }
    }
}
