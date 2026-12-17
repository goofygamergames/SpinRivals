using UnityEngine;

namespace SpinRivals.Characters
{
    /// <summary>
    /// For comparing face atlases side by side (scene Assets/Scenes/Dev/TarnFaceLineup.unity): steps every
    /// FaceController in the list through all sixteen expressions together, so every Tarn shows the same
    /// expression at the same moment. Right-click the component for Pause, Next and Previous.
    /// </summary>
    public class FaceLineupCycler : MonoBehaviour
    {
        [SerializeField] FaceController[] faces;
        [Tooltip("Seconds each expression is shown.")]
        [SerializeField] float secondsPerExpression = 1.5f;
        [Tooltip("Off: everyone stands still in the bind pose. On: everyone walks in place.")]
        [SerializeField] bool walk;
        [SerializeField] bool paused;
        [Tooltip("Shows the current expression's name; optional.")]
        [SerializeField] TextMesh expressionLabel;

        static readonly FaceExpression[] Order = (FaceExpression[])System.Enum.GetValues(typeof(FaceExpression));
        int index;
        float timer;
        bool walkShown;

        void Start()
        {
            ApplyWalk();
            Show();
        }

        void Update()
        {
            if (walk != walkShown) ApplyWalk();
            if (paused) return;
            timer += Time.deltaTime;
            if (timer < secondsPerExpression) return;
            timer = 0f;
            Step(1);
        }

        [ContextMenu("Next expression")] void Next() => Step(1);
        [ContextMenu("Previous expression")] void Previous() => Step(-1);
        [ContextMenu("Pause or resume")] void TogglePause() => paused = !paused;

        void Step(int by)
        {
            index = (index + by + Order.Length) % Order.Length;
            Show();
        }

        void Show()
        {
            var e = Order[index];
            foreach (var f in faces) if (f != null) f.SetExpression(e);
            if (expressionLabel != null) expressionLabel.text = $"{index + 1}/{Order.Length}  {e}";
        }

        void ApplyWalk()
        {
            walkShown = walk;
            foreach (var f in faces)
                if (f != null && f.TryGetComponent(out Animator a)) a.enabled = walk;
        }
    }
}
