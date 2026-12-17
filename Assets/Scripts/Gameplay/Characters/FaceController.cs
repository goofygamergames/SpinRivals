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

        [Header("Talk mouths")]
        [Tooltip("Optional: an atlas of the idle face with sixteen different mouths (Tools/Faces/make_talk_atlas.py). " +
                 "SetTalkMouth shows one of its cells; TalkPerformer picks them per letter.")]
        [SerializeField] Texture talkAtlas;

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
        int talkCell = -1;
        Texture shownAtlas;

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

        public bool HasTalkAtlas => talkAtlas != null;

        /// <summary>Show cell 0-15 of the talk atlas (the idle face with one of sixteen mouths) until ClearTalkMouth.</summary>
        public void SetTalkMouth(int cell)
        {
            talkCell = talkAtlas != null ? Mathf.Clamp(cell, 0, 15) : -1;
            blinkEnd = -1f;
            Refresh();
        }

        public void ClearTalkMouth()
        {
            talkCell = -1;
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
                if (CanBlinkOver(current) && !mouthOpen && talkCell < 0) blinkEnd = t + blinkDuration;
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
            if (talkCell >= 0) { Apply(talkCell, talkAtlas); return; }
            var shown = current;
            if (mouthOpen) shown = FaceExpression.Talk;
            else if (Time.time < blinkEnd) shown = FaceExpression.Blink;
            Apply((int)shown);
        }

        void Apply(int cell, Texture atlas = null)
        {
            if (faceRenderer == null) return;
            if (atlas == null)
            {
                var mats = faceRenderer.sharedMaterials;
                if (faceMaterialIndex < mats.Length && mats[faceMaterialIndex] != null) atlas = mats[faceMaterialIndex].GetTexture(FaceAtlasId);
            }
            if (cell == shownCell && atlas == shownAtlas) return;
            block ??= new MaterialPropertyBlock();
            faceRenderer.GetPropertyBlock(block, faceMaterialIndex);
            block.SetFloat(FaceCellId, cell);
            if (atlas != null) block.SetTexture(FaceAtlasId, atlas);
            faceRenderer.SetPropertyBlock(block, faceMaterialIndex);
            shownCell = cell;
            shownAtlas = atlas;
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
