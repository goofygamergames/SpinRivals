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
        [SerializeField] private float minimumDisplayTime = 0.5f;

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
            while (operation.progress < 0.9f)
            {
                SetProgress(Mathf.Clamp01(operation.progress / 0.9f));
                yield return null;
            }

            SetProgress(1f);

            while (Time.unscaledTime - startTime < minimumDisplayTime)
            {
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
