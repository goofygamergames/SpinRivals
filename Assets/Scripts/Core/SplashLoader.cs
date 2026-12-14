using System.Collections;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

namespace SpinRivals.Core
{
    /// <summary>
    /// Loads the next scene in the background and shows its progress on a slider.
    /// The splash stays up for at least <see cref="minimumSeconds"/>:
    /// a fast load fills the bar evenly over that time, a slow load shows the real progress.
    /// </summary>
    public class SplashLoader : MonoBehaviour
    {
        // Longest frame counted toward the minimum time, so a hitch (entering Play mode,
        // loading the scene) can't eat the minimum time in a single frame.
        private const float MaxCountedFrameTime = 0.1f;

        [SerializeField] private Slider progressBar;
        [SerializeField] private string sceneToLoad = "Main";
        [Tooltip("The splash screen stays up for at least this many seconds, even if loading is done sooner.")]
        [SerializeField] private float minimumSeconds = 3f;

        private void Start()
        {
            StartCoroutine(LoadRoutine());
        }

        private IEnumerator LoadRoutine()
        {
            SetProgress(0f);

            // Let the first frame render so the splash is on screen before we start counting.
            yield return null;

            AsyncOperation operation = SceneManager.LoadSceneAsync(sceneToLoad);
            if (operation == null)
            {
                Debug.LogError($"SplashLoader: scene '{sceneToLoad}' could not be loaded. Is it in the Build Profile scene list?", this);
                yield break;
            }

            operation.allowSceneActivation = false;

            float elapsed = 0f;
            while (true)
            {
                yield return null;
                elapsed += Mathf.Min(Time.unscaledDeltaTime, MaxCountedFrameTime);

                // Unity stops reporting progress at 0.9 until the scene is allowed to activate.
                float loadProgress = Mathf.Clamp01(operation.progress / 0.9f);
                float timeProgress = minimumSeconds > 0f ? Mathf.Clamp01(elapsed / minimumSeconds) : 1f;

                // Whichever is slower drives the bar.
                SetProgress(Mathf.Min(loadProgress, timeProgress));

                if (loadProgress >= 1f && timeProgress >= 1f)
                {
                    break;
                }
            }

            SetProgress(1f);
            yield return null;

            operation.allowSceneActivation = true;
        }

        private void SetProgress(float value)
        {
            if (progressBar != null)
            {
                progressBar.value = value;
            }
        }
    }
}
