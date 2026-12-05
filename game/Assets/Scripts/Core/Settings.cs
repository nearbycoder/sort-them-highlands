using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.UIElements;

namespace Highlands
{
    /// <summary>Player preferences, kept apart from the save so a new game keeps them.</summary>
    public static class Settings
    {
        public static float Master = .8f, Music = .55f, Effects = .9f, Voice = 1, Sens = 1, Fov = 72;
        public static bool InvertY, Bob = true;
        /// <summary>Lessons and a guiding beam for the first few coos of a new game.</summary>
        public static bool Tutorial = true;

        // ---- graphics ----------------------------------------------------------------------------
        public static readonly string[] Presets = { "Low", "Medium", "High", "Ultra" };
        public static readonly int[] Caps = { 30, 60, 120, -1 };
        public static readonly string[] CapNames = { "30", "60", "120", "No limit" };
        public static readonly string[] Sizes = { "Small", "Normal", "Large" };
        /// <summary>0 low, 1 medium, 2 high, 3 ultra.</summary>
        public static int Quality = 2;
        /// <summary>How much of the screen's pixels the 3D view draws (the interface is always sharp).</summary>
        public static float RenderScale = 1;
        /// <summary>How far away coos keep their full model: a multiplier on the level-of-detail distances.</summary>
        public static float Detail = 1;
        /// <summary>Lower the render scale for a while when frames run late, then creep back up.</summary>
        public static bool AutoRes = true;
        public static int Cap = 1;
        public static bool VSync = true, ShowFps;
        public static int UiSize = 1;
        /// <summary>The interface's size: the player's choice, times however much bigger a small touch screen needs it (see <see cref="Screens"/>).</summary>
        public static float UiScale => new[] { .88f, 1, 1.15f }[UiSize] * Screens.Boost;
        /// <summary>Only a player's own choice makes it a window: test runs and stale engine prefs never do.</summary>
        public static bool Windowed;

        /// <summary>What this machine should start on.</summary>
        public static int Detect()
        {
            if (Application.isMobilePlatform) return SystemInfo.systemMemorySize > 7000 ? 1 : 0;
            if (Game.Web) return 0;   // a browser runs the game on one thread and can't tell us what graphics card it has
            int vram = SystemInfo.graphicsMemorySize;
            string gpu = SystemInfo.graphicsDeviceName.ToLowerInvariant();
            bool integrated = gpu.Contains("intel") && !gpu.Contains("arc") || gpu.Contains("vega") && !gpu.Contains("rx") || gpu.Contains("radeon graphics");
            if (integrated || vram < 2500) return 0;
            if (gpu.Contains("apple"))
                // Apple chips share memory with the system; the bigger ones have the GPU cores to match.
                return gpu.Contains("max") || gpu.Contains("ultra") ? 3 : gpu.Contains("pro") ? 2 : 1;
            if (vram < 5000) return 1;
            return vram >= 10000 ? 3 : 2;
        }
        /// <summary>The render scale and detail each preset starts from.</summary>
        public static void Preset(int q)
        {
            Quality = q;
            // a phone packs ~460 pixels into an inch: drawing every one of them (four times, for MSAA) spends battery on
            // detail nobody can see. The interface is drawn separately at full sharpness either way.
            RenderScale = Application.isMobilePlatform && Screen.dpi > 380 ? new[] { .6f, .75f, .85f, 1 }[q] : new[] { .67f, .85f, 1, 1 }[q];
            Detail = new[] { .55f, .8f, 1, 1.6f }[q];
        }

        public static void Load()
        {
            Master = PlayerPrefs.GetFloat("master", Master);
            Music = PlayerPrefs.GetFloat("music", Music);
            Effects = PlayerPrefs.GetFloat("fx", Effects);
            Voice = PlayerPrefs.GetFloat("voice", Voice);
            Sens = PlayerPrefs.GetFloat("sens", Sens);
            Fov = PlayerPrefs.GetFloat("fov", Application.isMobilePlatform ? 62 : Fov);   // a phone is wide and small: a tighter view makes the shelves bigger
            InvertY = PlayerPrefs.GetInt("invert", 0) == 1;
            Bob = PlayerPrefs.GetInt("bob", 1) == 1;
            Tutorial = PlayerPrefs.GetInt("tutorial", 1) == 1;
            // version 2 of the graphics settings: four presets instead of three
            if (PlayerPrefs.GetInt("gfx", 0) == 2)
            {
                Quality = Mathf.Clamp(PlayerPrefs.GetInt("quality", 2), 0, 3);
                RenderScale = PlayerPrefs.GetFloat("scale", 1);
                Detail = PlayerPrefs.GetFloat("detail", 1);
            }
            else Preset(Detect());
            AutoRes = PlayerPrefs.GetInt("autores", 1) == 1;
            Cap = Mathf.Clamp(PlayerPrefs.GetInt("cap", 1), 0, Caps.Length - 1);
            VSync = PlayerPrefs.GetInt("vsync", 1) == 1;
            ShowFps = PlayerPrefs.GetInt("showfps", 0) == 1;
            UiSize = Mathf.Clamp(PlayerPrefs.GetInt("uisize", 1), 0, 2);
            Windowed = PlayerPrefs.GetInt("windowed", 0) == 1;
            Window();
            Apply();
        }
        public static void Save()
        {
            PlayerPrefs.SetFloat("master", Master);
            PlayerPrefs.SetFloat("music", Music);
            PlayerPrefs.SetFloat("fx", Effects);
            PlayerPrefs.SetFloat("voice", Voice);
            PlayerPrefs.SetFloat("sens", Sens);
            PlayerPrefs.SetFloat("fov", Fov);
            PlayerPrefs.SetInt("invert", InvertY ? 1 : 0);
            PlayerPrefs.SetInt("bob", Bob ? 1 : 0);
            PlayerPrefs.SetInt("tutorial", Tutorial ? 1 : 0);
            PlayerPrefs.SetInt("gfx", 2);
            PlayerPrefs.SetInt("quality", Quality);
            PlayerPrefs.SetFloat("scale", RenderScale);
            PlayerPrefs.SetFloat("detail", Detail);
            PlayerPrefs.SetInt("autores", AutoRes ? 1 : 0);
            PlayerPrefs.SetInt("cap", Cap);
            PlayerPrefs.SetInt("vsync", VSync ? 1 : 0);
            PlayerPrefs.SetInt("showfps", ShowFps ? 1 : 0);
            PlayerPrefs.SetInt("uisize", UiSize);
            PlayerPrefs.SetInt("windowed", Windowed ? 1 : 0);
            PlayerPrefs.Save();
            Apply();
        }

        /// <summary>Start fullscreen at the display's own resolution unless the player picked a window
        /// (a -screen-fullscreen on the command line, as the tests use, still wins).</summary>
        static void Window()
        {
            if (Application.isMobilePlatform || Application.isEditor || Application.isBatchMode || Game.Web) return;   // the page decides the size in a browser
            if (System.Array.Exists(System.Environment.GetCommandLineArgs(), a => a.StartsWith("-screen-"))) return;
            if (Windowed)
            {
                if (Screen.fullScreen) Screen.fullScreenMode = FullScreenMode.Windowed;
                return;
            }
            if (Screen.fullScreenMode != FullScreenMode.FullScreenWindow)
                Screen.SetResolution(Display.main.systemWidth, Display.main.systemHeight, FullScreenMode.FullScreenWindow);
        }

        public static void Apply()
        {
            AudioListener.volume = Master;
            var cam = Camera.main;
            if (cam) cam.fieldOfView = Fov;
            Graphics();
        }

        /// <summary>Everything the graphics settings touch, so a change shows straight away.</summary>
        public static void Graphics()
        {
            int q = Quality;
            var cam = Camera.main;
            QualitySettings.lodBias = Detail * 1.4f;
            QualitySettings.vSyncCount = VSync && !Game.Testing ? 1 : 0;
            Application.targetFrameRate = Game.Testing || Game.Web ? -1 : Caps[Cap];   // a browser draws when the screen is ready
            QualitySettings.shadows = UnityEngine.ShadowQuality.All;
            // a slow machine runs the heap in slow motion rather than piling up physics steps it can't catch up on
            Time.maximumDeltaTime = q == 0 ? .1f : .15f;
            Physics.defaultSolverIterations = q == 0 ? 4 : 6;
            if (UniversalRenderPipeline.asset is UniversalRenderPipelineAsset a)
            {
                Pace.Cap(a, RenderScale);
                a.upscalingFilter = UpscalingFilterSelection.FSR;
                a.fsrOverrideSharpness = true;
                a.fsrSharpness = .6f;
                // A phone's GPU resolves 4x MSAA in its tile memory almost for free, and its screen was made with 4 samples:
                // asking for another count later leaves the first pass drawing into the wrong kind of target.
                a.msaaSampleCount = Application.isMobilePlatform ? 4 : new[] { 1, 2, 4, 4 }[q];
                a.shadowDistance = new[] { 14, 24, 40, 60 }[q];
                a.shadowCascadeCount = q == 0 ? 1 : 2;
                a.mainLightShadowmapResolution = new[] { 1024, 2048, 4096, 4096 }[q];
                a.maxAdditionalLightsCount = new[] { 2, 4, 8, 8 }[q];
                foreach (var d in a.rendererDataList)
                    if (d)
                        foreach (var f in d.rendererFeatures)
                            if (f && f.name.Contains("AmbientOcclusion"))
                                f.SetActive(q >= 2);
            }
            if (Object.FindAnyObjectByType<Volume>() is Volume v && v.sharedProfile)
            {
                if (v.sharedProfile.TryGet(out Bloom b))
                {
                    b.active = q > 0;
                    b.highQualityFiltering.Override(q >= 3);
                }
            }
            // soft shadows are a per-light setting
            if (RenderSettings.sun) RenderSettings.sun.shadows = q == 0 ? LightShadows.Hard : LightShadows.Soft;
            if (cam && cam.GetComponent<UniversalAdditionalCameraData>() is UniversalAdditionalCameraData cd)
                cd.antialiasing = q == 0 && !Application.isMobilePlatform ? AntialiasingMode.FastApproximateAntialiasing : AntialiasingMode.None;
            foreach (var doc in Object.FindObjectsByType<UIDocument>(FindObjectsSortMode.None))
                if (doc.panelSettings) doc.panelSettings.scale = UiScale;
        }
    }
}
