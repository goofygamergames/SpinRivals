using System.Collections;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

namespace SpinRivals.Core
{
    /// <summary>
    /// Loads the next scene in the background and shows its progress on a slider.
    /// </summary>
    public class SplashLoader : MonoBehaviour
    {
        [SerializeField] private Slider progressBar;
        [SerializeField] private string sceneToLoad = "Main";
        [Tooltip("Keep the splash screen up for at least this many seconds.")]
        [SerializeField] private float minimumDisplayTime = 3f;

        private void Start()
        {
            StartCoroutine(LoadRoutine());
        }

        private IEnumerator LoadRoutine()
        {
            SetProgress(0f);
            float startTime = Time.unscaledTime;

            AsyncOperation operation = SceneManager.LoadSceneAsync(sceneToLoad);
            if (operation == null)
            {
                Debug.LogError($"SplashLoader: scene '{sceneToLoad}' could not be loaded. Is it in the Build Profile scene list?", this);
                yield break;
            }

            operation.allowSceneActivation = false;

            // Unity stops reporting progress at 0.9 until the scene is allowed to activate.
            // The bar follows whichever is slower: the real loading or the minimum display time,
            // so it fills smoothly instead of jumping to full and then waiting.
            while (true)
            {
                float loadProgress = Mathf.Clamp01(operation.progress / 0.9f);
                float elapsed = Time.unscaledTime - startTime;
                float timeProgress = minimumDisplayTime > 0f ? Mathf.Clamp01(elapsed / minimumDisplayTime) : 1f;

                SetProgress(Mathf.Min(loadProgress, timeProgress));

                if (loadProgress >= 1f && timeProgress >= 1f)
                {
                    break;
                }

                yield return null;
            }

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
