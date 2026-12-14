using System.Linq;
using SpinRivals.Core;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

namespace SpinRivals.EditorTools
{
    /// <summary>
    /// Builds the Splash scene: white background, a simple loading bar and a SplashLoader that loads Main.
    /// Safe to run again: it replaces the objects it created before.
    /// </summary>
    public static class SplashSceneBuilder
    {
        private const string SplashScenePath = "Assets/Scenes/Splash.unity";
        private const string MainScenePath = "Assets/Scenes/Main.unity";
        private const string CanvasName = "SplashCanvas";
        private const string LoaderName = "SplashLoader";

        private static readonly Color BarBackgroundColor = new Color(0.85f, 0.85f, 0.85f, 1f);
        private static readonly Color BarFillColor = new Color(0.20f, 0.55f, 0.95f, 1f);

        [MenuItem("Spin Rivals/Build Splash Scene")]
        public static void Build()
        {
            if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo())
            {
                return;
            }

            Scene scene = EditorSceneManager.OpenScene(SplashScenePath, OpenSceneMode.Single);

            foreach (GameObject root in scene.GetRootGameObjects())
            {
                if (root.name == CanvasName || root.name == LoaderName)
                {
                    Object.DestroyImmediate(root);
                }
            }

            Camera camera = Object.FindFirstObjectByType<Camera>();
            if (camera != null)
            {
                camera.clearFlags = CameraClearFlags.SolidColor;
                camera.backgroundColor = Color.white;
            }

            // Canvas
            var canvasObject = new GameObject(CanvasName, typeof(RectTransform), typeof(Canvas), typeof(CanvasScaler), typeof(GraphicRaycaster));
            var canvas = canvasObject.GetComponent<Canvas>();
            canvas.renderMode = RenderMode.ScreenSpaceOverlay;
            var scaler = canvasObject.GetComponent<CanvasScaler>();
            scaler.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
            scaler.referenceResolution = new Vector2(1080f, 1920f);
            scaler.screenMatchMode = CanvasScaler.ScreenMatchMode.MatchWidthOrHeight;
            scaler.matchWidthOrHeight = 0.5f;

            // White full-screen background
            var background = CreateUIObject("Background", canvasObject.transform);
            Stretch(background);
            var backgroundImage = background.gameObject.AddComponent<Image>();
            backgroundImage.color = Color.white;
            backgroundImage.raycastTarget = false;

            // Loading bar
            var barRect = CreateUIObject("LoadingBar", canvasObject.transform);
            barRect.anchorMin = barRect.anchorMax = new Vector2(0.5f, 0.5f);
            barRect.pivot = new Vector2(0.5f, 0.5f);
            barRect.sizeDelta = new Vector2(600f, 30f);
            barRect.anchoredPosition = Vector2.zero;

            var barBackground = CreateUIObject("Background", barRect);
            Stretch(barBackground);
            var barBackgroundImage = barBackground.gameObject.AddComponent<Image>();
            barBackgroundImage.color = BarBackgroundColor;
            barBackgroundImage.raycastTarget = false;

            var fillArea = CreateUIObject("Fill Area", barRect);
            Stretch(fillArea);

            var fill = CreateUIObject("Fill", fillArea);
            Stretch(fill);
            var fillImage = fill.gameObject.AddComponent<Image>();
            fillImage.color = BarFillColor;
            fillImage.raycastTarget = false;

            var slider = barRect.gameObject.AddComponent<Slider>();
            slider.fillRect = fill;
            slider.handleRect = null;
            slider.targetGraphic = null;
            slider.transition = Selectable.Transition.None;
            slider.navigation = new Navigation { mode = Navigation.Mode.None };
            slider.interactable = false;
            slider.direction = Slider.Direction.LeftToRight;
            slider.minValue = 0f;
            slider.maxValue = 1f;
            slider.wholeNumbers = false;
            slider.value = 0f;

            // Loader
            var loaderObject = new GameObject(LoaderName);
            var loader = loaderObject.AddComponent<SplashLoader>();
            var serializedLoader = new SerializedObject(loader);
            serializedLoader.FindProperty("progressBar").objectReferenceValue = slider;
            serializedLoader.FindProperty("sceneToLoad").stringValue = "Main";
            serializedLoader.ApplyModifiedPropertiesWithoutUndo();

            EditorSceneManager.MarkSceneDirty(scene);
            EditorSceneManager.SaveScene(scene);

            EnsureBuildScenes();

            Debug.Log("Spin Rivals: Splash scene built. Press Play in Splash to see it load Main.");
        }

        private static void EnsureBuildScenes()
        {
            var others = EditorBuildSettings.scenes
                .Where(s => s.path != SplashScenePath && s.path != MainScenePath);

            EditorBuildSettings.scenes = new[]
                {
                    new EditorBuildSettingsScene(SplashScenePath, true),
                    new EditorBuildSettingsScene(MainScenePath, true),
                }
                .Concat(others)
                .ToArray();
        }

        private static RectTransform CreateUIObject(string name, Transform parent)
        {
            var go = new GameObject(name, typeof(RectTransform));
            go.layer = LayerMask.NameToLayer("UI");
            var rect = (RectTransform)go.transform;
            rect.SetParent(parent, false);
            return rect;
        }

        private static void Stretch(RectTransform rect)
        {
            rect.anchorMin = Vector2.zero;
            rect.anchorMax = Vector2.one;
            rect.pivot = new Vector2(0.5f, 0.5f);
            rect.offsetMin = Vector2.zero;
            rect.offsetMax = Vector2.zero;
        }
    }
}
