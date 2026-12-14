# Folder Structure

All of Spin Rivals' own content lives in the folders listed below, directly under `Assets/`.

**Rule:** anything we make goes in these folders. Third-party assets, plugins and Asset Store packages go in their own folders (for example `Assets/Plugins/` or the vendor folder the package creates). That way they can be updated or removed without touching our files. Unity packages installed through the Package Manager live in `Packages/` and are not edited.

## Assets

| Folder | What goes in it |
|---|---|
| `Art/Characters` | Character models, sprites and their source files |
| `Art/Environment` | Arenas, props and backgrounds |
| `Art/UI` | UI sprites, icons and frames |
| `Art/VFX` | Particle systems, VFX Graph assets and effect textures |
| `Art/Textures` | Shared textures not tied to one character or environment |
| `Art/Materials` | Materials |
| `Animation` | Animation clips, Animator Controllers and Timelines |
| `Audio/Music` | Music tracks |
| `Audio/SFX` | Sound effects |
| `Prefabs` | Prefabs (subfolders by feature as they grow) |
| `Scenes` | Game scenes (Boot, MainMenu, Arena, ...) |
| `Scripts/Core` | Bootstrapping, game state, service locator and shared utilities |
| `Scripts/Gameplay` | Spinning, combat, physics and match rules |
| `Scripts/UI` | Menus, HUD and screen controllers |
| `Scripts/Systems` | Save, audio, input and progression systems |
| `Scripts/Editor` | Editor-only tools and inspectors (never in builds) |
| `ScriptableObjects` | Data assets: tops, stats, arenas and balance values |
| `Settings` | Render pipeline, input and quality settings |
| `Shaders` | Shaders and Shader Graphs |
| `Fonts` | Fonts and TextMeshPro font assets |
| `Data` | Other data files (JSON, CSV, localization tables) |

`Scenes` and `Settings` also still hold files from Unity's starter template: the Main and Splash scenes and the URP render pipeline assets.

## Conventions

- Folders that start empty hold a `.gitkeep` so Git keeps them. Delete it once the folder has real content.
- Always commit `.meta` files together with their assets. Create, move and rename assets inside the Unity Editor so their meta files follow them.
- When you add assembly definitions, put one per `Scripts` subfolder (`SpinRivals.Core`, `SpinRivals.Gameplay`, ...) and one for `Editor` that only targets the Editor.

## Template leftovers

`TutorialInfo/`, `Readme.asset` and `InputSystem_Actions.inputactions` also come from the starter template. Move the input actions into `Settings` from inside the Editor if we keep them, and delete the tutorial files when they're no longer needed.
