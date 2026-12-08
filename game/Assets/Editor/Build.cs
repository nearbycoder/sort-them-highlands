using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.UIElements;
using Object = UnityEngine.Object;

namespace Highlands.EditorTools
{
    /// <summary>
    /// Turns the Blender exports into the shop: import settings, materials, the coo library, the scene and the
    /// pre-settled heap. Run from the Highlands menu, or headless with -executeMethod Highlands.EditorTools.Build.All.
    /// </summary>
    public static class Build
    {
        const string ScenePath = "Assets/Scenes/Shop.unity";
        static readonly Dictionary<string, Material> mats = new Dictionary<string, Material>();

        [MenuItem("Highlands/1. Import assets")]
        public static void Assets()
        {
            Layers();
            Textures();
            Audio();
            Materials();
            Models();
            Library();
            Pipeline();
            Debug.Log("HIGHLANDS assets done");
        }
        /// <summary>Just the coo library and its merged meshes (Editor/CooMerge.cs).</summary>
        [MenuItem("Highlands/1b. Merge coo meshes")]
        public static void Coos()
        {
            Library();
            Debug.Log("HIGHLANDS coos done");
        }
        [MenuItem("Highlands/2. Build shop scene")]
        public static void Scene()
        {
            Layers();
            Textures();
            Materials();
            Library();
            BuildScene();
            Debug.Log("HIGHLANDS scene done");
        }
        public static void All()
        {
            Assets();
            BuildScene();
            Debug.Log("HIGHLANDS all done");
        }
        [MenuItem("Highlands/3. Build Mac app")]
        public static void Mac() => Player(BuildTarget.StandaloneOSX, "Sort Them Highlands.app");
        [MenuItem("Highlands/3. Build Windows")]
        public static void Windows() => Player(BuildTarget.StandaloneWindows64, "Windows/Sort Them Highlands.exe");
        /// <summary>The browser version, for the website's play/ folder.</summary>
        [MenuItem("Highlands/3. Build Web")]
        public static void Web()
        {
            Audio();
            PlayerSettings.WebGL.template = "PROJECT:Highlands";
            PlayerSettings.WebGL.compressionFormat = WebGLCompressionFormat.Gzip;
            PlayerSettings.WebGL.decompressionFallback = true; // plain file hosts such as GitHub Pages send no headers for it
            PlayerSettings.WebGL.threadsSupport = false;
            PlayerSettings.WebGL.dataCaching = true;
            PlayerSettings.WebGL.initialMemorySize = 256;
            PlayerSettings.WebGL.powerPreference = WebGLPowerPreference.HighPerformance;
            PlayerSettings.WebGL.nameFilesAsHashes = false;
            Player(BuildTarget.WebGL, "Web");
        }
        [MenuItem("Highlands/3. Build Android APK")]
        public static void Android()
        {
            string keystore = Environment.GetEnvironmentVariable("HIGHLANDS_ANDROID_KEYSTORE");
            string passwordFile = Environment.GetEnvironmentVariable("HIGHLANDS_ANDROID_PASSWORD_FILE");
            if (!File.Exists(keystore) || !File.Exists(passwordFile))
                throw new InvalidOperationException("Set HIGHLANDS_ANDROID_KEYSTORE and HIGHLANDS_ANDROID_PASSWORD_FILE to the release signing files.");

            string password = File.ReadAllText(passwordFile).TrimEnd('\r', '\n');
            var signing = (PlayerSettings.Android.useCustomKeystore, PlayerSettings.Android.keystoreName,
                           PlayerSettings.Android.keyaliasName, PlayerSettings.Android.keystorePass, PlayerSettings.Android.keyaliasPass);
            bool bundle = EditorUserBuildSettings.buildAppBundle;
            bool export = EditorUserBuildSettings.exportAsGoogleAndroidProject;
            try
            {
                PlayerSettings.Android.useCustomKeystore = true;
                PlayerSettings.Android.keystoreName = Path.GetFullPath(keystore);
                PlayerSettings.Android.keyaliasName = "highlands";
                PlayerSettings.Android.keystorePass = PlayerSettings.Android.keyaliasPass = password;
                EditorUserBuildSettings.buildAppBundle = false;
                EditorUserBuildSettings.exportAsGoogleAndroidProject = false;
                WithoutResidentDrawer(() => Player(BuildTarget.Android, "SortThemHighlands-Android.apk"));
            }
            finally
            {
                (PlayerSettings.Android.useCustomKeystore, PlayerSettings.Android.keystoreName,
                 PlayerSettings.Android.keyaliasName, PlayerSettings.Android.keystorePass, PlayerSettings.Android.keyaliasPass) = signing;
                EditorUserBuildSettings.buildAppBundle = bundle;
                EditorUserBuildSettings.exportAsGoogleAndroidProject = export;
            }
        }
        /// <summary>The Xcode project for iPhone and iPad, in build/iOS. ios/release.sh archives it and sends it to TestFlight.</summary>
        [MenuItem("Highlands/3. Build iPhone and iPad (Xcode project)")]
        public static void IOS()
        {
            if (!Phone.Ready()) return;
            Textures();
            Phone.Settings();
            PlayerSettings.iOS.sdkVersion = iOSSdkVersion.DeviceSDK;
            // phones draw the way the Simulator tests them: one material a coo with the SRP batcher, no GPU Resident Drawer
            WithoutResidentDrawer(() => Player(BuildTarget.iOS, "iOS"));
        }
        /// <summary>The same Xcode project for the iOS Simulator on an Apple silicon Mac, in build/iOS-Sim.</summary>
        public static void Simulator()
        {
            if (!Phone.Ready()) return;
            Textures();
            Phone.Settings();
            PlayerSettings.iOS.sdkVersion = iOSSdkVersion.SimulatorSDK;
            PlayerSettings.iOS.simulatorSdkArchitecture = AppleMobileArchitectureSimulator.ARM64;
            // the Simulator's Metal has no indirect draws, which the GPU Resident Drawer needs
            try { WithoutResidentDrawer(() => Player(BuildTarget.iOS, "iOS-Sim")); }
            finally { PlayerSettings.iOS.sdkVersion = iOSSdkVersion.DeviceSDK; }
        }
        /// <summary>Builds with the GPU Resident Drawer off, then puts it back on for the desktop builds.</summary>
        static void WithoutResidentDrawer(System.Action build)
        {
            var a = AssetDatabase.LoadAssetAtPath<UniversalRenderPipelineAsset>("Assets/Settings/PC_RPAsset.asset");
            a.gpuResidentDrawerMode = GPUResidentDrawerMode.Disabled;
            try { build(); }
            finally
            {
                // always back to on, rather than to whatever it was: a build that stopped halfway can't leave it off
                a.gpuResidentDrawerMode = GPUResidentDrawerMode.InstancedDrawing;
                EditorUtility.SetDirty(a);
                AssetDatabase.SaveAssets();
            }
        }
        [MenuItem("Highlands/3. Build Linux")]
        public static void Linux() => Player(BuildTarget.StandaloneLinux64, "Linux/SortThemHighlands/SortThemHighlands.x86_64");
        /// <summary>Every download, then the Windows and web zips and the Linux tarball ready to upload.</summary>
        public static void Release()
        {
            Mac();
            Windows();
            Linux();
            Web();
            Zip("Windows", "SortThemHighlands-Windows.zip", "Sort Them Highlands/");
            Zip("Web", "SortThemHighlands-Web.zip", "");
            // tar keeps the Linux game's executable bit, which a zip made here would lose
            string tgz = Out("SortThemHighlands-Linux.tar.gz");
            var psi = new System.Diagnostics.ProcessStartInfo("tar",
                $"-czf \"{tgz}\" --exclude=*DoNotShip* -C \"{Out("Linux")}\" SortThemHighlands") { UseShellExecute = false };
            psi.EnvironmentVariables["COPYFILE_DISABLE"] = "1";   // no macOS ._ files in the tarball
            var tar = System.Diagnostics.Process.Start(psi);
            tar.WaitForExit();
            Debug.Log($"HIGHLANDS packed {tgz}, tar exit {tar.ExitCode}");
        }
        static void Zip(string folder, string name, string inside)
        {
            string zip = Out(name);
            File.Delete(zip);
            var dir = new DirectoryInfo(Out(folder));
            using var a = System.IO.Compression.ZipFile.Open(zip, System.IO.Compression.ZipArchiveMode.Create);
            foreach (var f in dir.GetFiles("*", SearchOption.AllDirectories))
            {
                string rel = Path.GetRelativePath(dir.FullName, f.FullName);
                if (rel.Contains("DoNotShip")) continue;
                using var to = a.CreateEntry(inside + rel.Replace('\\', '/')).Open();
                using var from = f.OpenRead();
                from.CopyTo(to);
            }
            Debug.Log($"HIGHLANDS zipped {zip}");
        }
        static string Out(string name) => Path.Combine(Path.GetFullPath(Path.Combine(Application.dataPath, "../../build")), name);
        static void Player(BuildTarget t, string name)
        {
            PlayerSettings.SetScriptingBackend(NamedBuildTarget.Standalone, ScriptingImplementation.Mono2x);
            EditorUserBuildSettings.development = false;
            // the merged coo meshes aren't kept in git: make them if this copy of the project doesn't have them yet
            var lib = AssetDatabase.LoadAssetAtPath<CooLibrary>("Assets/Resources/CooLibrary.asset");
            if (!lib || !lib.cooMaterial || lib.lod0 == null || lib.lod0.Length == 0 || System.Array.Exists(lib.lod0, m => !m)) Library();
            string path = Out(name);
            Directory.CreateDirectory(Path.GetDirectoryName(path));
            var r = BuildPipeline.BuildPlayer(new BuildPlayerOptions { scenes = new[] { ScenePath }, locationPathName = path, target = t, targetGroup = BuildPipeline.GetBuildTargetGroup(t) });
            Debug.Log($"HIGHLANDS build {t} {r.summary.result} {r.summary.totalSize / 1048576} MB, {r.summary.totalErrors} errors");
            if (r.summary.result != BuildResult.Succeeded && Application.isBatchMode) EditorApplication.Exit(3);
        }

        // ---- project ------------------------------------------------------------------------------
        static void Layers()
        {
            var tm = new SerializedObject(AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/TagManager.asset")[0]);
            var layers = tm.FindProperty("layers");
            void L(int i, string n) => layers.GetArrayElementAtIndex(i).stringValue = n;
            L(Highlands.Layers.Coo, "Coo");
            L(Highlands.Layers.Slot, "Slot");
            L(Highlands.Layers.Interact, "Interact");
            L(Highlands.Layers.Held, "Held");
            L(Highlands.Layers.Player, "Player");
            L(Highlands.Layers.Shelved, "Shelved");
            tm.ApplyModifiedProperties();
            for (int i = 0; i < 32; i++)
            {
                Physics.IgnoreLayerCollision(Highlands.Layers.Held, i, true);
                Physics.IgnoreLayerCollision(Highlands.Layers.Shelved, i, true);
                Physics.IgnoreLayerCollision(Highlands.Layers.Slot, i, i != Highlands.Layers.Coo);
            }
            Physics.IgnoreLayerCollision(Highlands.Layers.Player, Highlands.Layers.Coo, true);
            Physics.IgnoreLayerCollision(Highlands.Layers.Player, Highlands.Layers.Interact, false);
            Physics.defaultSolverIterations = 6;
            Physics.sleepThreshold = .02f;
            Physics.bounceThreshold = 1.5f;
            Time.fixedDeltaTime = 1 / 60f;
        }

        /// <summary>Music streams; effects load whole and play at once.</summary>
        static void Audio()
        {
            var roots = new System.Collections.Generic.List<string> { "Assets/Resources" };
            if (AssetDatabase.IsValidFolder("Assets/Score")) roots.Add("Assets/Score");
            foreach (var g in AssetDatabase.FindAssets("t:AudioClip", roots.ToArray()))
            {
                string p = AssetDatabase.GUIDToAssetPath(g);
                var ai = (AudioImporter)AssetImporter.GetAtPath(p);
                bool music = p.Contains("/Music/") || p.Contains("/Score/"), amb = p.Contains("amb_shop");
                var s = ai.defaultSampleSettings;
                string was = EditorJsonUtility.ToJson(ai) + s.loadType + s.quality + Web(ai);
                s.loadType = music ? AudioClipLoadType.Streaming : amb ? AudioClipLoadType.CompressedInMemory : AudioClipLoadType.DecompressOnLoad;
                s.compressionFormat = AudioCompressionFormat.Vorbis;
                s.quality = music ? .55f : .7f;
                ai.defaultSampleSettings = s;
                ai.forceToMono = !music;
                ai.loadInBackground = music;
                // Browsers can't stream: a tune is held compressed, loaded when the record player reaches it, and let go after.
                if (music)
                {
                    var w = s;
                    w.loadType = AudioClipLoadType.CompressedInMemory;
                    w.compressionFormat = AudioCompressionFormat.AAC;
                    w.preloadAudioData = false;
                    ai.SetOverrideSampleSettings("WebGL", w);
                }
                if (EditorJsonUtility.ToJson(ai) + s.loadType + s.quality + Web(ai) != was) ai.SaveAndReimport();
            }
        }
        static string Web(AudioImporter ai)
        {
            if (!ai.ContainsSampleSettingsOverride("WebGL")) return "";
            var w = ai.GetOverrideSampleSettings("WebGL");
            return $"{w.loadType}{w.compressionFormat}{w.preloadAudioData}";
        }
        static void Textures()
        {
            void T(string p, Action<TextureImporter> f)
            {
                var t = (TextureImporter)AssetImporter.GetAtPath(p);
                if (t == null)
                {
                    Debug.LogWarning("HIGHLANDS missing " + p);
                    return;
                }
                string Now() => EditorJsonUtility.ToJson(t) + EditorJsonUtility.ToJson(t.GetPlatformTextureSettings("WebGL"));
                string was = Now();
                f(t);
                if (Now() != was) t.SaveAndReimport();
            }
            foreach (var f in Directory.GetFiles("Assets/Textures", "*.png"))
                T(f, t =>
                     {
                         string n = Path.GetFileNameWithoutExtension(f);
                         bool colour = n.StartsWith("P_") || n is "Labels" or "Signs" or "Backdrop" or "Reels" or "CrofterPortrait" or "Paintings" ||
                                       n.StartsWith("Tartan") || n.StartsWith("Art_") || n == "Knit";
                         t.sRGBTexture = colour;
                         t.alphaIsTransparency = n.StartsWith("P_");
                         t.wrapMode = n.StartsWith("P_") || n is "Labels" or "Signs" or "Reels" || n.StartsWith("Art_") ? TextureWrapMode.Clamp : TextureWrapMode.Repeat;
                         if (n == "Reels") t.wrapModeV = TextureWrapMode.Repeat;
                         t.mipmapEnabled = true;
                         t.anisoLevel = n is "Labels" or "Signs" ? 16 : 8;
                         t.maxTextureSize = n is "Labels" or "Signs" or "Backdrop" ? 4096 : 2048;
                         t.textureCompression = n is "Labels" or "Signs" ? TextureImporterCompression.CompressedHQ : TextureImporterCompression.Compressed;
                     });
            foreach (var dir in new[] { "Assets/Resources/Icons", "Assets/Resources/CooIcons" })
                foreach (var f in Directory.GetFiles(dir, "*.png", SearchOption.AllDirectories))
                    T(f, t =>
                         {
                             t.mipmapEnabled = true;
                             t.alphaIsTransparency = true;
                             t.wrapMode = TextureWrapMode.Clamp;
                             t.npotScale = TextureImporterNPOTScale.None;
                             t.maxTextureSize = 1024;
                             t.textureCompression = TextureImporterCompression.CompressedHQ;
                             // drawn at a hundred pixels or so: the browser version downloads them smaller
                             var w = t.GetPlatformTextureSettings("WebGL");
                             w.overridden = true;
                             w.maxTextureSize = dir.EndsWith("CooIcons") ? 128 : 256;
                             w.textureCompression = TextureImporterCompression.CompressedHQ;
                             w.format = TextureImporterFormat.Automatic;
                             t.SetPlatformTextureSettings(w);
                         });
            // UI frames and key glyphs: crisp, uncompressed, no mips (they're drawn at about their own size)
            foreach (var dir in new[] { "Assets/UI/Art", "Assets/Resources/Keys" })
                if (Directory.Exists(dir))
                    foreach (var f in Directory.GetFiles(dir, "*.png"))
                        T(f, t =>
                             {
                                 t.textureType = TextureImporterType.Default;
                                 t.mipmapEnabled = false;
                                 t.alphaIsTransparency = true;
                                 t.wrapMode = f.EndsWith("pattern.png") ? TextureWrapMode.Repeat : TextureWrapMode.Clamp;
                                 t.npotScale = TextureImporterNPOTScale.None;
                                 t.filterMode = FilterMode.Bilinear;
                                 t.textureCompression = TextureImporterCompression.Uncompressed;
                             });
            T("Assets/UI/appicon.png", t => t.alphaIsTransparency = true);
        }

        // ---- materials ----------------------------------------------------------------------------
        static Texture2D Tex(string n) => AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/" + n + ".png");
        static Material M(string name, string shader, Action<Material> f = null)
        {
            string p = $"Assets/Materials/{name}.mat";
            var sh = Shader.Find(shader);
            if (!sh) throw new Exception("HIGHLANDS no shader " + shader);
            var m = AssetDatabase.LoadAssetAtPath<Material>(p);
            if (!m)
            {
                Directory.CreateDirectory("Assets/Materials");
                m = new Material(sh);
                AssetDatabase.CreateAsset(m, p);
            }
            m.shader = sh;
            m.shaderKeywords = new string[0];
            m.enableInstancing = true;
            f?.Invoke(m);
            EditorUtility.SetDirty(m);
            mats[name] = m;
            return m;
        }
        static Material Prop(string name, string detail, float amt, float scale, float spec = 0, float metal = 0, float emit = 0, bool two = false,
                             string tex = null, float texScale = 1, bool tri = false, bool objTri = false, float sheen = 0, Color? tint = null) =>
            M(name, "Highlands/Prop", m =>
                                      {
                                          m.SetTexture("_Detail", Tex("Textures/" + detail));
                                          m.SetFloat("_DetailAmt", amt);
                                          m.SetFloat("_DetailScale", scale);
                                          m.SetFloat("_Spec", spec);
                                          m.SetFloat("_Metal", metal);
                                          m.SetFloat("_Emit", emit);
                                          m.SetFloat("_Moss", 0);
                                          m.SetFloat("_Sheen", sheen);
                                          m.SetColor("_Tint", tint ?? Color.white);
                                          m.SetColor("_Flash", Color.clear);
                                          m.SetFloat("_Cull", two ? 0 : 2);
                                          m.SetFloat("_Tri", tri ? 1 : 0);
                                          m.SetFloat("_ObjTri", objTri ? 1 : 0);
                                          m.SetFloat("_Textured", tex != null ? 1 : 0);
                                          if (tri) m.EnableKeyword("_TRIPLANAR");
                                          if (objTri) m.EnableKeyword("_OBJTRI");
                                          if (tex != null)
                                          {
                                              m.EnableKeyword("_TEXTURED");
                                              m.SetTexture("_MainTex", AssetDatabase.LoadAssetAtPath<Texture2D>(tex));
                                              m.SetTextureScale("_MainTex", Vector2.one * texScale);
                                          }
                                      });
        static void Materials()
        {
            CopyArt();
            Prop("Paint", "PaintBrush", .5f, 1, spec: .12f);
            Prop("Plastic", "PaintBrush", .2f, 1, spec: .35f);
            Prop("Wood", "WoodGrain", .8f, 1, spec: .06f);
            Prop("Metal", "PaintBrush", .35f, 1, spec: .6f, metal: 1);
            Prop("Cloth", "Cloth", .6f, 3);
            Prop("Fur", "Fur", .6f, 30, tri: true, objTri: true, sheen: .5f);
            Prop("Leaves", "Paint", .3f, 1, two: true);
            Prop("Rock", "Stone", .7f, .5f, tri: true);
            Prop("Stone", "Plaster", 1.0f, 1);
            Prop("Emit", "Paint", .1f, 1, emit: 1.6f);
            Prop("Glass", "Paint", .05f, 1, spec: .9f, tint: new Color(.85f, .95f, 1));
            Prop("TartanRed", "Twill", .4f, 3, tex: "Assets/Textures/TartanRed.png");
            Prop("TartanGreen", "Twill", .4f, 3, tex: "Assets/Textures/TartanGreen.png");
            Prop("TartanPurple", "Twill", .4f, 3, tex: "Assets/Textures/TartanPurple.png");
            Prop("Knit", "Cloth", .2f, 3, tex: "Assets/Textures/Knit.png", tri: false);
            Prop("Gold", "Fur", .5f, 22, spec: .85f, metal: 1, tri: true, objTri: true, sheen: .2f, tint: new Color(1.15f, 1.05f, .9f));
            Prop("Crystal", "Fur", .4f, 22, spec: .95f, emit: .25f, tri: true, objTri: true, sheen: .9f);
            Prop("Bronze", "Fur", .6f, 22, spec: .7f, metal: 1, tri: true, objTri: true, sheen: .2f);
            Prop("Moon", "Fur", .5f, 22, emit: .7f, tri: true, objTri: true, sheen: .7f);
            Prop("Grass", "Grass", .9f, 40, tint: new Color(.42f, .55f, .3f));
            Prop("Screen", "Paint", .05f, 1, emit: .0f, tex: "Assets/Textures/Art_poster_moove_up.png");
            Prop("Label", "Paint", .1f, 1, tex: "Assets/Textures/Labels.png");
            Prop("SignFace", "Paint", .15f, 1, tex: "Assets/Textures/Signs.png");
            Prop("Reels", "Paint", .05f, 1, spec: .3f, emit: 0, tex: "Assets/Textures/Reels.png");
            Prop("Portrait", "Cloth", .2f, 4, tex: "Assets/Textures/CrofterPortrait.png");
            foreach (var art in Directory.GetFiles("Assets/Textures", "Art_*.png"))
                Prop(Path.GetFileNameWithoutExtension(art), "Cloth", .15f, 4, tex: art);
            M("Floor", "Highlands/Floor", m =>
                                          {
                                              m.SetTexture("_Detail", Tex("Textures/FloorTile"));
                                              m.SetFloat("_Size", .6f);
                                          });
            M("Planks", "Highlands/Floor", m =>
                                           {
                                               m.SetTexture("_Detail", Tex("Textures/Wood"));
                                               m.SetColor("_A", new Color(.46f, .29f, .16f));
                                               m.SetColor("_B", new Color(.54f, .35f, .2f));
                                               m.SetColor("_Grout", new Color(.3f, .18f, .1f));
                                               m.SetFloat("_Size", .25f);
                                           });
            M("Backdrop", "Highlands/Backdrop", m => m.SetTexture("_MainTex", Tex("Textures/Backdrop")));
            M("Sky", "Highlands/Sky");
            void Fx(string n, string tex, bool add, float boost)
            {
                M(n, "Highlands/FX", m =>
                                     {
                                         m.SetTexture("_MainTex", Tex("Textures/" + tex));
                                         m.SetFloat("_Boost", boost);
                                         m.SetFloat("_Src", 5);
                                         m.SetFloat("_Dst", add ? 1 : 10);
                                         m.SetFloat("_Soft", 0);
                                         m.SetColor("_Tint", Color.white);
                                     });
            }
            Fx("FX_Soft", "P_Soft", true, 1.4f);
            Fx("FX_Puff", "P_Puff", false, 1);
            Fx("FX_Star", "P_Star", true, 1.8f);
            Fx("FX_Heart", "P_Heart", false, 1);
            Fx("FX_Confetti", "P_Confetti", false, 1);
            Fx("FX_Coin", "P_Disc", false, 1);
            Fx("FX_Note", "P_Note", false, 1);
            Fx("FX_Beam", "P_Beam", true, 1.6f);
            Fx("FX_Glow", "P_Soft", true, 1.2f);
            Fx("FX_Fire", "P_Soft", true, 1.9f);
            mats["FX_Coin"].SetColor("_Tint", new Color(1, .8f, .25f));
            AssetDatabase.SaveAssets();
        }
        /// <summary>Generated art the game uses as textures, copied in from art/gen.</summary>
        static void CopyArt()
        {
            string gen = Path.GetFullPath(Path.Combine(Application.dataPath, "../../art/gen"));
            void C(string src, string dst)
            {
                string s = Path.Combine(gen, src), d = "Assets/Textures/" + dst;
                if (!File.Exists(s)) return;
                if (File.Exists(d) && File.GetLastWriteTimeUtc(d) >= File.GetLastWriteTimeUtc(s)) return;
                File.Copy(s, d, true);
                AssetDatabase.ImportAsset(d);
            }
            C("tartan_red.png", "TartanRed.png");
            C("tartan_green.png", "TartanGreen.png");
            C("tartan_purple.png", "TartanPurple.png");
            C("wool_knit.png", "Knit.png");
            C("backdrop_loch.png", "Backdrop.png");
            C("crofter_portrait.png", "CrofterPortrait.png");
            foreach (var p in new[] { "painting_glen", "painting_portrait", "painting_bothy", "painting_herd", "painting_nessie", "painting_lighthouse",
                                      "poster_moove_up", "poster_haggis_pot", "poster_crofter", "poster_sale" })
                C(p + ".png", "Art_" + p + ".png");
            Textures();
        }

        static void Models()
        {
            foreach (var f in Directory.GetFiles("Assets/Models", "*.fbx", SearchOption.AllDirectories))
            {
                var im = (ModelImporter)AssetImporter.GetAtPath(f);
                im.importAnimation = false;
                im.animationType = ModelImporterAnimationType.None;
                im.importCameras = im.importLights = false;
                im.importNormals = ModelImporterNormals.Import;
                im.importTangents = ModelImporterTangents.None;
                im.isReadable = false;
                im.materialImportMode = ModelImporterMaterialImportMode.ImportStandard;
                im.meshCompression = ModelImporterMeshCompression.Low;   // a fraction of a millimetre on a coo, and a much smaller download
                im.importBlendShapes = false;
                foreach (var m in mats)
                    if (!m.Key.StartsWith("FX_"))
                        im.AddRemap(new AssetImporter.SourceAssetIdentifier(typeof(Material), m.Key), m.Value);
                im.SaveAndReimport();
            }
        }

        // ---- the coo library ------------------------------------------------------------------------
        static CooLibrary Library()
        {
            Catalogue.Cats = null;
            Catalogue.Load();
            const string p = "Assets/Resources/CooLibrary.asset";
            var lib = AssetDatabase.LoadAssetAtPath<CooLibrary>(p);
            if (!lib)
            {
                lib = ScriptableObject.CreateInstance<CooLibrary>();
                AssetDatabase.CreateAsset(lib, p);
            }
            var keys = new List<string>();
            var models = new List<GameObject>();
            var sizes = new List<Vector3>();
            var centres = new List<Vector3>();
            foreach (var t in Catalogue.Types)
            {
                var g = AssetDatabase.LoadAssetAtPath<GameObject>($"Assets/Models/Coos/{t.cat.folder}/{t.id}.fbx");
                if (!g)
                {
                    Debug.LogWarning("HIGHLANDS missing coo model " + t.Key);
                    continue;
                }
                keys.Add(t.Key);
                models.Add(g);
                var b = LocalBounds(g, true);
                sizes.Add(b.size);
                centres.Add(b.center);
            }
            lib.keys = keys.ToArray();
            lib.models = models.ToArray();
            lib.sizes = sizes.ToArray();
            lib.centres = centres.ToArray();
            lib.legends = Legends.Ids.Select(id => AssetDatabase.LoadAssetAtPath<GameObject>($"Assets/Models/Coos/Legends/{id}.fbx")).ToArray();
            lib.weeYou = AssetDatabase.LoadAssetAtPath<GameObject>("Assets/Models/Coos/Legends/WeeYou.fbx");
            lib.hamish = AssetDatabase.LoadAssetAtPath<GameObject>("Assets/Models/Coos/Legends/Hamish.fbx");
            lib.bagpipes = Shop("Bagpipes");
            lib.bell = Shop("GoldenBell");
            lib.coin = Shop("Coin");
            EditorUtility.SetDirty(lib);
            AssetDatabase.SaveAssets();
            CooMerge.Run(lib);
            Debug.Log($"HIGHLANDS library {keys.Count} coo types");
            return lib;
        }
        static GameObject Shop(string n) => AssetDatabase.LoadAssetAtPath<GameObject>($"Assets/Models/Shop/{n}.fbx");
        /// <summary>Bounds of a model in its own space; for coos only the detailed mesh counts.</summary>
        static Bounds LocalBounds(GameObject g, bool lod0 = false)
        {
            var b = new Bounds();
            bool first = true;
            foreach (var mf in g.GetComponentsInChildren<MeshFilter>(true))
            {
                if (lod0 && mf.name.EndsWith("_LOD1")) continue;
                var m = mf.sharedMesh;
                if (!m) continue;
                var mb = m.bounds;
                var tr = mf.transform;
                for (int i = 0; i < 8; i++)
                {
                    var c = mb.center + Vector3.Scale(mb.extents, new Vector3((i & 1) * 2 - 1, (i >> 1 & 1) * 2 - 1, (i >> 2 & 1) * 2 - 1));
                    var w = g.transform.InverseTransformPoint(tr.TransformPoint(c));
                    if (first)
                    {
                        b = new Bounds(w, Vector3.zero);
                        first = false;
                    }
                    else b.Encapsulate(w);
                }
            }
            return b;
        }

        static void Pipeline()
        {
            var a = AssetDatabase.LoadAssetAtPath<UniversalRenderPipelineAsset>("Assets/Settings/PC_RPAsset.asset");
            a.supportsCameraDepthTexture = true;
            a.supportsCameraOpaqueTexture = false;
            a.supportsHDR = true;
            a.msaaSampleCount = 4;
            a.shadowDistance = 40;
            a.shadowCascadeCount = 2;
            a.cascade2Split = .3f;
            // thousands of coos share ~300 meshes: let the GPU Resident Drawer instance them instead of one draw call each
            a.gpuResidentDrawerMode = GPUResidentDrawerMode.InstancedDrawing;
            a.gpuResidentDrawerEnableOcclusionCullingInCameras = true;
            a.useSRPBatcher = true;
            {
                // Project Settings > Graphics > BatchRendererGroup Variants: Keep All (2), which the GPU Resident Drawer needs
                var gs = new SerializedObject(AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/GraphicsSettings.asset")[0]);
                var brg = gs.FindProperty("m_BrgStripping");
                if (brg != null && brg.intValue != 2)
                {
                    brg.intValue = 2;
                    gs.ApplyModifiedPropertiesWithoutUndo();
                }
            }
            var so = new SerializedObject(a);
            void S(string n, Action<SerializedProperty> f)
            {
                var p = so.FindProperty(n);
                if (p != null) f(p);
            }
            S("m_SoftShadowsSupported", p => p.boolValue = true);
            S("m_MainLightShadowmapResolution", p => p.intValue = 4096);
            S("m_AdditionalLightShadowsSupported", p => p.boolValue = false);
            S("m_AdditionalLightsPerObjectLimit", p => p.intValue = 8);
            S("m_ShadowDepthBias", p => p.floatValue = .5f);
            S("m_ShadowNormalBias", p => p.floatValue = .5f);
            so.ApplyModifiedProperties();
            EditorUtility.SetDirty(a);
            GraphicsSettings.defaultRenderPipeline = a;
            for (int i = 0; i < QualitySettings.names.Length; i++)
            {
                QualitySettings.SetQualityLevel(i, false);
                QualitySettings.renderPipeline = a;
            }
            QualitySettings.SetQualityLevel(QualitySettings.names.Length - 1);
            PlayerSettings.companyName = "Wee Fold Studio";
            PlayerSettings.productName = "Sort Them Highlands";
            PlayerSettings.bundleVersion = "1.1";
            PlayerSettings.SetApplicationIdentifier(NamedBuildTarget.Standalone, "com.weefold.sortthemhighlands");
            PlayerSettings.colorSpace = ColorSpace.Linear;
            PlayerSettings.runInBackground = true;
            PlayerSettings.enableFrameTimingStats = true;
            PlayerSettings.defaultScreenWidth = 1920;
            PlayerSettings.defaultScreenHeight = 1080;
            PlayerSettings.SplashScreen.show = false;
            var icon = Tex("UI/appicon");
            if (icon) PlayerSettings.SetIcons(NamedBuildTarget.Unknown, new[] { icon }, IconKind.Any);
            AssetDatabase.SaveAssets();
        }

        // ---- scene helpers ------------------------------------------------------------------------
        static Transform root;
        static GameObject Put(string model, Transform par, Vector3 p, float yaw = 0, float scale = 1, string name = null)
        {
            var src = Shop(model);
            if (!src)
            {
                Debug.LogWarning("HIGHLANDS no shop model " + model);
                return new GameObject(model);
            }
            var g = (GameObject)PrefabUtility.InstantiatePrefab(src, par ? par : root);
            g.name = name ?? model;
            g.transform.SetPositionAndRotation(p, Quaternion.Euler(0, yaw, 0));
            g.transform.localScale = Vector3.one * scale;
            return g;
        }
        /// <summary>A solid box collider fitted to the model.</summary>
        static BoxCollider Solid(GameObject g, float shrink = 1)
        {
            var b = LocalBounds(g);
            var c = g.AddComponent<BoxCollider>();
            c.center = b.center;
            c.size = b.size * shrink;
            return c;
        }
        static GameObject Box(string name, Vector3 centre, Vector3 size, Transform par = null, float yaw = 0)
        {
            var g = new GameObject(name);
            g.transform.SetParent(par ? par : root, false);
            g.transform.SetPositionAndRotation(centre, Quaternion.Euler(0, yaw, 0));
            g.AddComponent<BoxCollider>().size = size;
            return g;
        }
        static void Static(GameObject g)
        {
            foreach (var t in g.GetComponentsInChildren<Transform>(true))
                GameObjectUtility.SetStaticEditorFlags(t.gameObject, StaticEditorFlags.BatchingStatic | StaticEditorFlags.OccluderStatic | StaticEditorFlags.OccludeeStatic);
        }
        /// <summary>A flat textured rectangle facing +z in local space, with the given UV rectangle.</summary>
        static GameObject Quad(string name, Transform par, Vector3 localPos, Vector2 size, Material m, Vector4? uv = null, float localYaw = 0)
        {
            var g = new GameObject(name);
            g.transform.SetParent(par, false);
            g.transform.localPosition = localPos;
            g.transform.localRotation = Quaternion.Euler(0, localYaw, 0);
            var u = uv ?? new Vector4(0, 0, 1, 1);
            var mesh = new Mesh { name = name };
            float x = size.x / 2, y = size.y / 2;
            mesh.vertices = new[] { new Vector3(-x, -y, 0), new Vector3(x, -y, 0), new Vector3(x, y, 0), new Vector3(-x, y, 0) };
            // seen from +z, so the quad's right is -x
            mesh.uv = new[] { new Vector2(u.z, u.y), new Vector2(u.x, u.y), new Vector2(u.x, u.w), new Vector2(u.z, u.w) };
            mesh.colors = new[] { Color.white, Color.white, Color.white, Color.white };
            mesh.normals = new[] { Vector3.forward, Vector3.forward, Vector3.forward, Vector3.forward };
            mesh.triangles = new[] { 0, 1, 2, 0, 2, 3 };
            mesh.RecalculateBounds();
            SaveMesh(mesh);
            g.AddComponent<MeshFilter>().sharedMesh = mesh;
            var r = g.AddComponent<MeshRenderer>();
            r.sharedMaterial = m;
            r.shadowCastingMode = ShadowCastingMode.Off;
            return g;
        }
        static readonly List<Mesh> made = new List<Mesh>();
        static void SaveMesh(Mesh m) => made.Add(m);

        [Serializable]
        class Rect4
        {
            public float[] v;
        }
        static Dictionary<string, Vector4> atlas;
        static Vector4 Atlas(string key)
        {
            if (atlas == null)
            {
                atlas = new Dictionary<string, Vector4>();
                var txt = File.ReadAllText("Assets/Textures/atlas.json");
                // a flat {"key": [a, b, c, d], ...} object
                foreach (var line in txt.Split(new[] { "],", "]\n", "]}" }, StringSplitOptions.RemoveEmptyEntries))
                {
                    int q0 = line.IndexOf('"'), q1 = line.IndexOf('"', q0 + 1), br = line.IndexOf('[');
                    if (q0 < 0 || q1 < 0 || br < 0) continue;
                    var k = line.Substring(q0 + 1, q1 - q0 - 1);
                    var n = line.Substring(br + 1).Split(',').Select(s => float.Parse(s.Trim(), System.Globalization.CultureInfo.InvariantCulture)).ToArray();
                    if (n.Length == 4) atlas[k] = new Vector4(n[0], n[1], n[2], n[3]);
                }
            }
            return atlas.TryGetValue(key, out var r) ? r : new Vector4(0, 0, .01f, .01f);
        }

        // ---- the shop -------------------------------------------------------------------------------
        const float X0 = -18, X1 = 18, Z0 = -12, Z1 = 12, WallH = 6, Rise = 3.2f;
        const float UW = 1.00f, UD = .46f;
        static readonly float[] Levels = { .10f, .52f, .94f, 1.36f, 1.78f };

        static void BuildScene()
        {
            made.Clear();
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            root = new GameObject("Shop").transform;
            Catalogue.Cats = null;
            Catalogue.Load();
            var lib = CooLibrary.I ? CooLibrary.I : AssetDatabase.LoadAssetAtPath<CooLibrary>("Assets/Resources/CooLibrary.asset");

            // ---- light and air
            RenderSettings.ambientMode = AmbientMode.Trilight;
            RenderSettings.ambientSkyColor = new Color(.9f, .87f, .8f);
            RenderSettings.ambientEquatorColor = new Color(.74f, .67f, .57f);
            RenderSettings.ambientGroundColor = new Color(.46f, .4f, .32f);
            RenderSettings.skybox = mats["Sky"];
            RenderSettings.fog = false;
            var sun = new GameObject("Sun").AddComponent<Light>();
            sun.type = LightType.Directional;
            sun.color = new Color(1, .93f, .8f);
            sun.intensity = 1.7f;
            sun.shadows = LightShadows.Soft;
            sun.shadowStrength = .85f;
            sun.transform.rotation = Quaternion.Euler(48, 160, 0);   // morning light through the north windows
            var vol = new GameObject("Post").AddComponent<Volume>();
            vol.isGlobal = true;
            vol.sharedProfile = Profile();

            // ---- floor, walls, roof
            var hallFloor = Quad("Floor", root, Vector3.zero, new Vector2(X1 - X0, Z1 - Z0), mats["Floor"]);
            hallFloor.transform.rotation = Quaternion.Euler(-90, 0, 0);
            hallFloor.GetComponent<MeshRenderer>().shadowCastingMode = ShadowCastingMode.Off;
            Box("Floor collider", new Vector3(4, -.5f, 0), new Vector3(60, 1, 40));
            var yard = Quad("Yard", root, new Vector3(0, -.02f, 0), new Vector2(160, 160), mats["Grass"]);
            yard.transform.rotation = Quaternion.Euler(-90, 0, 0);
            var walls = new GameObject("Walls").transform;
            walls.SetParent(root);
            // north: windows; south: entrance in the middle; west: loading door to the lorry; east: door to the Bothy
            for (int i = 0; i < 9; i++)
            {
                float x = X0 + 2 + i * 4;
                Put(i % 2 == 1 ? "WallWindow" : "WallPlain", walls, new Vector3(x, 0, Z1), 180);
                Put(i == 4 ? "WallDoor" : "WallPlain", walls, new Vector3(x, 0, Z0), 0);
            }
            for (int i = 0; i < 6; i++)
            {
                float z = Z0 + 2 + i * 4;
                Put(i == 3 ? "WallDoor" : i == 1 || i == 5 ? "WallWindow" : "WallPlain", walls, new Vector3(X0, 0, z), 90);
                Put(i == 3 ? "WallDoor" : "WallPlain", walls, new Vector3(X1, 0, z), -90);
            }
            Box("Wall N", new Vector3(0, 3, Z1 + .15f), new Vector3(40, 8, .3f), walls);
            Box("Wall S", new Vector3(0, 3, Z0 - .15f), new Vector3(40, 8, .3f), walls);
            Box("Wall W a", new Vector3(X0 - .15f, 3, -4.5f), new Vector3(.3f, 8, 15), walls);
            Box("Wall W b", new Vector3(X0 - .15f, 3, 8.5f), new Vector3(.3f, 8, 7), walls);
            Box("Wall W top", new Vector3(X0 - .15f, 5.5f, 2), new Vector3(.3f, 5, 2), walls);
            Box("Wall E a", new Vector3(X1 + .15f, 3, -4.5f), new Vector3(.3f, 8, 15), walls);
            Box("Wall E b", new Vector3(X1 + .15f, 3, 8.5f), new Vector3(.3f, 8, 7), walls);
            Box("Wall E top", new Vector3(X1 + .15f, 5.5f, 2), new Vector3(.3f, 5, 2), walls);
            Box("Lorry stop", new Vector3(X0 - 3.2f, 2, 2), new Vector3(.3f, 4, 4), walls);   // can't wander out past the lorry
            Box("Ceiling", new Vector3(0, WallH + Rise + .5f, 0), new Vector3(40, 1, 30), walls);
            // the front doors stay shut
            Put("DoorLeaf", walls, new Vector3(-1, 0, Z0 - .12f), 0);
            Put("DoorLeaf", walls, new Vector3(1, 0, Z0 - .12f), 0).transform.localScale = new Vector3(-1, 1, 1);
            Box("Front doors", new Vector3(0, 1.5f, Z0 - .15f), new Vector3(2, 3, .3f), walls);
            Gables(walls);
            var roof = new GameObject("Roof").transform;
            roof.SetParent(root);
            for (int i = 0; i < 9; i++)
            {
                float x = X0 + 2 + i * 4;
                Put("RoofBay", roof, new Vector3(x, 0, 0), 90);
                Put("Truss", roof, new Vector3(x - 2, 0, 0), 90);
            }
            Put("Truss", roof, new Vector3(X1, 0, 0), 90);
            for (int i = 0; i < 9; i++)
                foreach (float z in new[] { -3.5f, 3.5f })
                        Put("Bunting", roof, new Vector3(X0 + i * 4, 5.4f, z));
            Put("RugRunner", root, new Vector3(0, .004f, -9.8f), 90);
            // the glen outside the windows
            var bd = Cylinder("Backdrop", new Vector3(0, -6, 0), 60, 34, mats["Backdrop"]);
            bd.transform.SetParent(root);
            Static(walls.gameObject);
            Static(roof.gameObject);

            // ---- lamps
            var lamps = new GameObject("Lamps").transform;
            lamps.SetParent(root);
            for (int i = 0; i < 5; i++)
                for (int k = 0; k < 3; k++)
                {
                    var p = new Vector3(-14 + i * 7, 4.6f, -7 + k * 7);
                    Put("PendantLamp", lamps, p);
                    var l = new GameObject("Light").AddComponent<Light>();
                    l.transform.SetParent(lamps);
                    l.transform.position = p + Vector3.down * .35f;
                    l.type = LightType.Point;
                    l.range = 10;
                    l.intensity = 2.2f;
                    l.color = new Color(1, .82f, .6f);
                    l.shadows = LightShadows.None;
                }

            // ---- shelving round the walls, one block of units per category
            var shelves = new GameObject("Shelves").transform;
            shelves.SetParent(root);
            var runs = new List<(Vector3 a, Vector3 dir, float len, float yaw)>
            {
                (new Vector3(X0 + .7f, 0, Z1 - UD / 2 - .02f), Vector3.right, 34.6f, 180),          // north wall, west to east
                (new Vector3(X1 - UD / 2 - .02f, 0, 11.3f), Vector3.back, 11.3f - 4.2f, -90),       // east wall, north part
                (new Vector3(X1 - UD / 2 - .02f, 0, -.2f), Vector3.back, 11.2f, -90),               // east wall, south part
                (new Vector3(X1 - .7f, 0, Z0 + UD / 2 + .02f), Vector3.left, 13.2f, 0),             // south wall, east part
                (new Vector3(-4.5f, 0, Z0 + UD / 2 + .02f), Vector3.left, 13.0f, 0),                // south wall, west part
                (new Vector3(X0 + UD / 2 + .02f, 0, -11.3f), Vector3.forward, 10.5f, 90),           // west wall, south part
                (new Vector3(X0 + UD / 2 + .02f, 0, 4.4f), Vector3.forward, 6.9f, 90),              // west wall, north part
            };
            int run = 0;
            float used = 0;
            var cats = Catalogue.Cats.Where(c => c.id != "tower").ToList();
            var bottomDecor = new List<Vector3>();
            foreach (var c in cats)
            {
                int units = Mathf.CeilToInt(c.types.Length / 4f);
                float need = units * UW;
                while (run < runs.Count && used + need > runs[run].len + .01f)
                {
                    run++;
                    used = 0;
                }
                if (run >= runs.Count)
                {
                    Debug.LogError("HIGHLANDS ran out of wall for " + c.name);
                    break;
                }
                var r = runs[run];
                var block = new GameObject(c.name).transform;
                block.SetParent(shelves);
                var start = r.a + r.dir * used;
                var rot = Quaternion.Euler(0, r.yaw, 0);
                // types fill the four upper shelves of each unit first; any extra go on the bottom shelves
                int perUnit = 4, extra = c.types.Length - units * perUnit;
                int ti = 0;
                for (int u = 0; u < units; u++)
                {
                    var centre = start + r.dir * (u * UW + UW / 2);
                    var unit = Put("ShelfUnit", block, centre, r.yaw);
                    ShelfColliders(unit);
                    Static(unit);
                    var levels = new List<int> { 4, 3, 2, 1 };
                    if (extra > 0)
                    {
                        levels.Add(0);
                        extra--;
                    }
                    else bottomDecor.Add(centre + rot * new Vector3(0, Levels[0], 0));
                    foreach (int lv in levels)
                    {
                        if (ti >= c.types.Length) break;
                        MakeSlot(c.types[ti++], unit.transform, lv);
                    }
                }
                // the category board above the middle of the block
                var mid = start + r.dir * (need / 2);
                var sg = Put("CategorySign", block, mid + Vector3.up * 2.72f + rot * Vector3.forward * .05f, r.yaw, 1.55f, "Sign " + c.name);
                var face = Quad("Face", sg.transform, new Vector3(0, 0, .026f), new Vector2(1.27f, .41f), mats["SignFace"], Atlas("sign:" + c.id));
                var sign = sg.AddComponent<Sign>();
                sign.cat = c.id;
                sign.face = face.GetComponent<Renderer>();
                used += need + .4f;
            }
            // wee bits of stock on the empty bottom shelves
            var deco = new[] { "WoolBale", "Crate", "HeatherPot", "Barrel" };
            for (int i = 0; i < bottomDecor.Count; i++)
            {
                if (i % 3 == 2) continue;
                var g = Put(deco[i % deco.Length], shelves, bottomDecor[i] + Vector3.up * .001f, UnityEngine.Random.Range(-15f, 15f), .42f);
                Static(g);
            }

            // ---- the Tartan Tower
            var tc = new Vector3(7, 0, 1);
            var tower = Put("TartanTower", root, tc);
            TowerColliders(tower, tc);
            Static(tower);
            var tcat = Catalogue.Cats.FirstOrDefault(c => c.id == "tower");
            if (tcat != null)
            {
                for (int i = 0; i < tcat.types.Length; i++)
                {
                    var t = tcat.types[i];
                    var g = new GameObject("Tier " + t.name);
                    g.transform.SetParent(tower.transform, false);
                    var s = g.AddComponent<Slot>();
                    s.key = t.Key;
                    s.ring = true;
                    bool top = t.count == 1;
                    float R = 2.1f - i * .3f;
                    g.transform.localPosition = new Vector3(0, top ? .45f + 6 * .5f + .13f : .45f + i * .5f, 0);
                    s.radius = top ? 0 : R - .15f;
                    g.layer = Highlands.Layers.Slot;
                    if (top)
                    {
                        var b = g.AddComponent<BoxCollider>();
                        b.isTrigger = true;
                        b.center = new Vector3(0, .5f, 0);
                        b.size = new Vector3(1.3f, 1.2f, 1.3f);
                    }
                    else
                        for (int k = 0; k < 3; k++)
                        {
                            var b = new GameObject("ring");
                            b.layer = Highlands.Layers.Slot;
                            b.transform.SetParent(g.transform, false);
                            b.transform.localRotation = Quaternion.Euler(0, k * 60, 0);
                            var bc = b.AddComponent<BoxCollider>();
                            bc.isTrigger = true;
                            bc.center = new Vector3(0, .17f, 0);
                            bc.size = new Vector3(R * 1.75f, .34f, R * 1.75f);
                        }
                }
                var sign = Put("CategorySign", root, tc + new Vector3(0, 4.9f, 0), 180, 1.3f, "Sign Tartan Tower");
                var face = Quad("Face", sign.transform, new Vector3(0, 0, .026f), new Vector2(1.27f, .41f), mats["SignFace"], Atlas("sign:tower"));
                var sg = sign.AddComponent<Sign>();
                sg.cat = "tower";
                sg.face = face.GetComponent<Renderer>();
                var back = Quad("Back", sign.transform, new Vector3(0, 0, -.045f), new Vector2(1.27f, .41f), mats["SignFace"], Atlas("sign:tower"), 180);
            }

            // ---- machines, counter and odds and ends
            var props = new GameObject("Props").transform;
            props.SetParent(root);
            var up = Put("UpgradeMachine", props, new Vector3(-1.7f, 0, -6.4f), 180);
            Solid(up);
            Interact(up);
            up.AddComponent<UpgradeMachine>();
            var scr = Quad("Screen", up.transform, new Vector3(0, 1.46f, .172f), new Vector2(.62f, .44f), mats["Screen"]);
            scr.transform.localRotation = Quaternion.Euler(-8, 0, 0);
            var slotM = Put("SlotMachine", props, new Vector3(1.7f, 0, -6.4f), 180);
            Solid(slotM);
            Interact(slotM);
            var hp = slotM.AddComponent<HaggisPot>();
            hp.reels = new Renderer[3];
            for (int i = 0; i < 3; i++)
                hp.reels[i] = Quad("Reel" + i, slotM.transform, new Vector3((i - 1) * .21f, 1.38f, .172f), new Vector2(.19f, .26f), mats["Reels"]).GetComponent<Renderer>();
            hp.lever = Put("SlotLever", slotM.transform, slotM.transform.TransformPoint(new Vector3(.47f, 1.15f, 0)), 180).transform;
            var lamp = new GameObject("Lamp").AddComponent<Light>();
            lamp.transform.SetParent(slotM.transform, false);
            lamp.transform.localPosition = new Vector3(0, 2.1f, .3f);
            lamp.type = LightType.Point;
            lamp.range = 3;
            lamp.intensity = 2;
            lamp.color = new Color(1, .7f, .3f);
            hp.lamp = lamp;
            var poster1 = Frame("Art_poster_moove_up", props, new Vector3(-1.7f, 3.0f, -6.5f), 180, false, .7f);
            var poster2 = Frame("Art_poster_haggis_pot", props, new Vector3(1.7f, 3.0f, -6.5f), 180, false, .7f);
            var counter = Put("Counter", props, new Vector3(-3.25f, 0, -10.0f), 90);
            Solid(counter);
            Put("HeatherPot", props, new Vector3(-3.25f, 1.06f, -11.1f), 0, .5f);
            Put("NeonCoo", props, new Vector3(0, 4.3f, Z0 + .1f), 0, .9f);
            foreach (var (m, p, y, s) in new[] { ("FernPot", new Vector3(-2.2f, 0, -11.3f), 0f, 1f), ("FernPot", new Vector3(2.2f, 0, -11.3f), 0f, 1f),
                                                 ("Bench", new Vector3(5, 0, -9), 0f, 1f), ("Barrel", new Vector3(X0 + .6f, 0, -.3f), 0f, 1f),
                                                 ("Barrel", new Vector3(X0 + .6f, 0, 4.0f), 0f, 1f), ("WoolBale", new Vector3(X0 + 1, 0, 3.4f), 90f, 1f),
                                                 ("Crate", new Vector3(X0 + 1.0f, 0, .3f), 80f, 1f), ("HeatherPot", new Vector3(X1 - .6f, 0, .3f), 0f, 1f),
                                                 ("HeatherPot", new Vector3(X1 - .6f, 0, 3.7f), 0f, 1f) })
            {
                var g = Put(m, props, p, y, s);
                Solid(g, .9f);
            }
            Frame("Art_painting_glen", props, new Vector3(-10, 4.2f, Z0 + .03f), 0, false, 1.6f);
            Frame("Art_painting_herd", props, new Vector3(10, 4.2f, Z0 + .03f), 0, false, 1.6f);
            Frame("Art_poster_sale", props, new Vector3(X0 + .03f, 4.0f, -2), 90, true, 1.2f);
            Frame("Art_painting_lighthouse", props, new Vector3(X1 - .03f, 4.0f, -6), -90, false, 1.4f);
            Frame("Art_painting_nessie", props, new Vector3(X1 - .03f, 4.0f, 8), -90, false, 1.4f);
            Frame("Art_poster_crofter", props, new Vector3(X0 + .03f, 4.0f, 6), 90, true, 1.2f);
            // the lorry backed up to the loading door
            var lorry = Put("Lorry", root, new Vector3(X0 - 2.45f, 0, 2), 90);
            Solid(lorry);
            var lorryDoor = new GameObject("Lorry door").transform;
            lorryDoor.SetParent(root);
            lorryDoor.position = new Vector3(X0 - .2f, 1.2f, 2);
            lorryDoor.rotation = Quaternion.Euler(0, 90, 0);

            // ---- the Bothy: Hamish's office and the Hall of Hooves
            var bothy = Bothy(lib, out var hamish);

            // ---- golden bells
            var bells = new GameObject("Bells").transform;
            bells.SetParent(root);
            var spots = new[]
            {
                new Vector3(-12.5f, 2.27f, Z1 - .25f),        // on top of the shelving, north wall
                new Vector3(-3.85f, .02f, -10.9f),            // behind the counter
                new Vector3(-1.7f, 2.25f, -6.4f),             // on top of MOO-VE UP
                new Vector3(X0 - .7f, 1.1f, 2.6f),            // just inside the lorry
                new Vector3(25.2f, .2f, .2f),                 // in the Bothy fireplace
                new Vector3(7, .02f, 3.6f),                   // behind the Tartan Tower
                new Vector3(X1 - .4f, 2.27f, -9f),            // top of the east shelving
                new Vector3(-6, .03f, 2),                     // under the heap
                new Vector3(2.2f, .55f, -11.3f),              // in the fern by the door
                new Vector3(23.6f, .5f, -1.85f),              // tucked in the armchair
            };
            for (int i = 0; i < spots.Length; i++)
            {
                var b = Put("GoldenBell", bells, spots[i], i * 37, 1.3f, "Bell " + i);
                b.AddComponent<SphereCollider>().radius = .14f;
                b.GetComponent<SphereCollider>().center = new Vector3(0, .08f, 0);
                Interact(b);
                b.AddComponent<GoldenBell>().index = i;
            }

            // ---- the player
            var pl = new GameObject("Player");
            pl.layer = Highlands.Layers.Player;
            pl.transform.position = new Vector3(0, .05f, -9.6f);
            var cc = pl.AddComponent<CharacterController>();
            cc.height = 1.8f;
            cc.radius = .32f;
            cc.center = new Vector3(0, .92f, 0);
            cc.stepOffset = .4f;
            cc.slopeLimit = 50;
            cc.skinWidth = .04f;
            var player = pl.AddComponent<Player>();
            var cam = new GameObject("Camera") { tag = "MainCamera" }.AddComponent<Camera>();
            cam.transform.SetParent(pl.transform, false);
            cam.transform.localPosition = Vector3.up * 1.62f;
            cam.nearClipPlane = .05f;
            cam.farClipPlane = 200;
            cam.fieldOfView = 72;
            cam.cullingMask = ~(1 << Highlands.Layers.Held);
            cam.gameObject.AddComponent<AudioListener>();
            var ud = cam.GetUniversalAdditionalCameraData();
            ud.renderPostProcessing = true;
            ud.antialiasing = AntialiasingMode.None;
            ud.requiresDepthTexture = true;
            player.cam = cam;
            var held = new GameObject("Held camera").AddComponent<Camera>();
            held.transform.SetParent(cam.transform, false);
            held.cullingMask = 1 << Highlands.Layers.Held;
            held.nearClipPlane = .02f;
            held.farClipPlane = 4;
            held.fieldOfView = 60;
            var hd = held.GetUniversalAdditionalCameraData();
            hd.renderType = CameraRenderType.Overlay;
            hd.renderShadows = false;
            ud.cameraStack.Add(held);
            var view = new GameObject("Hands view").transform;
            view.SetParent(cam.transform, false);
            var hands = pl.AddComponent<Hands>();
            hands.view = view;
            hands.cam = cam;

            // ---- systems
            var sys = new GameObject("Systems");
            sys.AddComponent<Game>();
            var herd = sys.AddComponent<Herd>();
            herd.pileCentre = new Vector3(-6, 0, 2);
            herd.pileRadius = 4.6f;
            herd.hall = new Bounds(new Vector3(4, 3, -2), new Vector3(46, 14, 30));
            sys.AddComponent<Sfx>();
            var fx = sys.AddComponent<Fx>();
            fx.soft = mats["FX_Soft"];
            fx.puff = mats["FX_Puff"];
            fx.star = mats["FX_Star"];
            fx.heart = mats["FX_Heart"];
            fx.confetti = mats["FX_Confetti"];
            fx.coin = mats["FX_Coin"];
            fx.note = mats["FX_Note"];
            fx.beam = mats["FX_Beam"];
            var shop = sys.AddComponent<Highlands.Shop>();
            var spawn = new GameObject("Spawn").transform;
            spawn.SetParent(root);
            spawn.SetPositionAndRotation(new Vector3(0, .05f, -9.6f), Quaternion.identity);
            shop.spawn = spawn;
            shop.lorryDoor = lorryDoor;
            shop.bothy = bothy;
            var flow = sys.AddComponent<Flow>();
            var tcam = new GameObject("Title view").transform;
            tcam.SetParent(root);
            tcam.position = new Vector3(0, 0, 1);
            flow.titleCam = tcam;
            var end = sys.AddComponent<Ending>();
            end.hamish = hamish.transform;
            var flood = new GameObject("Flood").transform;
            flood.SetParent(root);
            flood.SetPositionAndRotation(new Vector3(X1 + .9f, 1.2f, 2), Quaternion.Euler(0, 90, 0));    // tumbling in at the Bothy door
            end.flood = flood;
            var flood2 = new GameObject("Flood (lorry)").transform;
            flood2.SetParent(root);
            flood2.SetPositionAndRotation(new Vector3(X0 + .6f, 1.4f, 2), Quaternion.Euler(0, 90, 0));
            end.flood2 = flood2;
            sys.AddComponent<AutoTest>();

            // ---- UI
            var ps = AssetDatabase.LoadAssetAtPath<PanelSettings>("Assets/UI/Panel.asset");
            if (!ps)
            {
                ps = ScriptableObject.CreateInstance<PanelSettings>();
                AssetDatabase.CreateAsset(ps, "Assets/UI/Panel.asset");
            }
            ps.themeStyleSheet = AssetDatabase.LoadAssetAtPath<ThemeStyleSheet>("Assets/UI/Theme.tss");
            ps.scaleMode = PanelScaleMode.ScaleWithScreenSize;
            ps.referenceResolution = new Vector2Int(1920, 1080);
            ps.screenMatchMode = PanelScreenMatchMode.MatchWidthOrHeight;
            ps.match = .5f;
            EditorUtility.SetDirty(ps);
            var ui = new GameObject("UI");
            ui.AddComponent<UIDocument>().panelSettings = ps;
            ui.AddComponent<Hud>();
            ui.AddComponent<Menus>();

            // meshes made here live in their own asset so the scene stays small
            const string mp = "Assets/Scenes/ShopMeshes.asset";
            Directory.CreateDirectory("Assets/Scenes");
            AssetDatabase.DeleteAsset(mp);
            var holder = ScriptableObject.CreateInstance<MeshHolder>();
            AssetDatabase.CreateAsset(holder, mp);
            foreach (var m in made) AssetDatabase.AddObjectToAsset(m, holder);
            AssetDatabase.SaveAssets();

            Pile(lib, herd);

            EditorSceneManager.SaveScene(scene, ScenePath);
            EditorBuildSettings.scenes = new[] { new EditorBuildSettingsScene(ScenePath, true) };
            AssetDatabase.SaveAssets();
        }

        static void Interact(GameObject g)
        {
            g.layer = Highlands.Layers.Interact;
            foreach (var c in g.GetComponentsInChildren<Collider>()) c.gameObject.layer = Highlands.Layers.Interact;
        }

        /// <summary>Boards, sides and back of a shelving unit, so loose coos can sit on the shelves.</summary>
        static void ShelfColliders(GameObject u)
        {
            void B(Vector3 c, Vector3 s)
            {
                var b = u.AddComponent<BoxCollider>();
                b.center = c;
                b.size = s;
            }
            B(new Vector3(0, 1.08f, -UD / 2 + .01f), new Vector3(UW, 2.16f, .03f));
            B(new Vector3(-UW / 2 + .025f, 1.08f, 0), new Vector3(.05f, 2.16f, UD));
            B(new Vector3(UW / 2 - .025f, 1.08f, 0), new Vector3(.05f, 2.16f, UD));
            foreach (var y in Levels) B(new Vector3(0, y - .015f, 0), new Vector3(UW, .03f, UD));
            B(new Vector3(0, 2.2f, .02f), new Vector3(UW + .06f, .1f, UD + .06f));
            B(new Vector3(0, .04f, UD / 2 - .01f), new Vector3(UW, .08f, .02f));
        }
        static void MakeSlot(TypeData t, Transform unit, int level)
        {
            var g = new GameObject(t.name);
            g.transform.SetParent(unit, false);
            g.transform.localPosition = new Vector3(0, Levels[level], 0);
            g.layer = Highlands.Layers.Slot;
            var s = g.AddComponent<Slot>();
            s.key = t.Key;
            s.width = UW - .1f;
            s.depth = UD - .06f;
            var bc = g.AddComponent<BoxCollider>();
            bc.isTrigger = true;
            bc.center = new Vector3(0, .19f, .02f);
            bc.size = new Vector3(UW - .1f, .38f, UD - .02f);
            // the brass label on the shelf lip, with the name painted on
            var plate = Put("LabelPlate", g.transform, Vector3.zero, 0, 1.45f);
            plate.transform.localPosition = new Vector3(0, -.03f, UD / 2 + .006f);
            plate.transform.localRotation = Quaternion.identity;
            var face = Quad("Label", plate.transform, new Vector3(0, 0, .0062f), new Vector2(.186f, .040f), mats["Label"], Atlas(t.Key));
            s.label = face.GetComponent<Renderer>();
            // a soft glow at the back of the shelf for Shelf Sense
            var glow = Quad("Glow", g.transform, new Vector3(0, .2f, -UD / 2 + .04f), new Vector2(UW - .08f, .42f), mats["FX_Glow"]);
            s.glow = glow.GetComponent<Renderer>();
            s.glow.enabled = false;
        }
        static void TowerColliders(GameObject t, Vector3 c)
        {
            for (int i = 0; i < 6; i++)
            {
                float R = 2.1f - i * .3f, y = .45f + i * .5f;
                for (int k = 0; k < 3; k++)
                {
                    var g = new GameObject("tier");
                    g.transform.SetParent(t.transform, false);
                    g.transform.localPosition = new Vector3(0, y / 2, 0);
                    g.transform.localRotation = Quaternion.Euler(0, k * 60, 0);
                    g.AddComponent<BoxCollider>().size = new Vector3(R * 1.73f, y, R * 1.73f) * (k == 0 ? 1 : 1);
                }
            }
            var top = new GameObject("core");
            top.transform.SetParent(t.transform, false);
            top.transform.localPosition = new Vector3(0, 1.9f, 0);
            top.AddComponent<BoxCollider>().size = new Vector3(1.1f, 3.8f, 1.1f);
        }
        static GameObject Frame(string art, Transform par, Vector3 p, float yaw, bool tall, float scale)
        {
            var f = Put(tall ? "FrameTall" : "Frame", par, p, yaw, scale, art);
            if (mats.TryGetValue(art, out var m))
                Quad("Picture", f.transform, new Vector3(0, 0, .0f), tall ? new Vector2(.75f, 1.0f) : new Vector2(1.0f, .75f), m);
            Static(f);
            return f;
        }

        static Transform Bothy(CooLibrary lib, out GameObject hamish)
        {
            var b = new GameObject("Bothy").transform;
            b.SetParent(root);
            const float bx0 = X1, bx1 = 26, bz0 = -4, bz1 = 8;
            Box("Bothy floor", new Vector3(22, -.05f, 2), new Vector3(bx1 - bx0, .1f, bz1 - bz0), b);
            Put("BothyFloor", b, new Vector3(22, 0, 2));
            for (int i = 0; i < 2; i++)
            {
                Put(i == 0 ? "WallWindow" : "WallPlain", b, new Vector3(bx0 + 2 + i * 4, 0, bz1), 180);
                Put("WallPlain", b, new Vector3(bx0 + 2 + i * 4, 0, bz0), 0);
            }
            for (int i = 0; i < 3; i++) Put(i == 1 ? "WallPlain" : "WallWindow", b, new Vector3(bx1, 0, bz0 + 2 + i * 4), -90);
            Box("B wall N", new Vector3(22, 3, bz1 + .15f), new Vector3(9, 8, .3f), b);
            Box("B wall S", new Vector3(22, 3, bz0 - .15f), new Vector3(9, 8, .3f), b);
            Box("B wall E", new Vector3(bx1 + .15f, 3, 2), new Vector3(.3f, 8, 13), b);
            Put("BothyCeiling", b, new Vector3(22, 4.5f, 2));
            var l = new GameObject("Bothy light").AddComponent<Light>();
            l.transform.SetParent(b);
            l.transform.position = new Vector3(22, 3.6f, 2);
            l.type = LightType.Point;
            l.range = 11;
            l.intensity = 2.6f;
            l.color = new Color(1, .8f, .55f);
            Put("Rug", b, new Vector3(22, .003f, 2), 90);
            var desk = Put("Desk", b, new Vector3(21.6f, 0, 4.2f), -90);
            Solid(desk);
            Put("Chair", b, new Vector3(22.9f, 0, 4.2f), -90);
            hamish = (GameObject)PrefabUtility.InstantiatePrefab(lib.hamish, b);
            hamish.name = "Hamish";
            hamish.transform.SetPositionAndRotation(new Vector3(22.75f, .42f, 4.2f), Quaternion.Euler(0, -90, 0));
            hamish.transform.localScale = Vector3.one * 3.4f;
            var hc = hamish.AddComponent<BoxCollider>();
            hc.center = new Vector3(0, .17f, 0);
            hc.size = new Vector3(.3f, .36f, .4f);
            Interact(hamish);
            var hm = hamish.AddComponent<Hamish>();
            hm.head = hamish.transform;
            var fire = Put("Fireplace", b, new Vector3(bx1 - .3f, 0, .2f), -90);
            Solid(fire, .95f);
            // the modelled flames become a low glowing bed; particle tongues and embers rise out of it
            Put("Flames", b, new Vector3(bx1 - .3f, .13f, .2f), -90).transform.localScale = new Vector3(1, .32f, 1);
            var fl = new GameObject("Fire light").AddComponent<Light>();
            fl.transform.SetParent(b);
            fl.transform.position = new Vector3(bx1 - .9f, .6f, .2f);
            fl.type = LightType.Point;
            fl.range = 5;
            fl.intensity = 2.2f;
            fl.color = new Color(1, .55f, .2f);
            var hearth = new GameObject("Hearth").AddComponent<Hearth>();
            hearth.transform.SetParent(b);
            hearth.transform.SetPositionAndRotation(new Vector3(bx1 - .4f, .2f, .2f), Quaternion.Euler(0, -90, 0));
            hearth.flame = mats["FX_Fire"];
            hearth.ember = mats["FX_Fire"];
            hearth.glow = fl;
            Put("Armchair", b, new Vector3(23.6f, 0, -1.8f), 20);
            Solid(Put("Bookcase", b, new Vector3(19, 0, -3.8f)));
            Solid(Put("SideTable", b, new Vector3(24.4f, 0, -2.6f)));
            Put("LogBasket", b, new Vector3(25.45f, 0, 1.75f), -90);
            Solid(Put("CoatStand", b, new Vector3(25.4f, 0, 7.4f), 200));
            var rp = Put("RecordPlayer", b, new Vector3(19.2f, 0, 7.3f), 180);
            Solid(rp);
            Interact(rp);
            rp.AddComponent<RecordPlayer>();
            Frame("Portrait", b, new Vector3(22, 2.6f, bz0 + .03f), 0, true, 1.6f);
            Frame("Art_painting_portrait", b, new Vector3(bx1 - .03f, 2.8f, 5.6f), -90, true, 1.1f);
            Frame("Art_painting_bothy", b, new Vector3(bx1 - .03f, 2.8f, -2.8f), -90, false, 1.1f);
            // the Hall of Hooves: five legends and the Wee You
            for (int i = 0; i <= Legends.Ids.Length; i++)
            {
                var p = new Vector3(20.3f + i * 1.05f, 0, bz1 - .7f);
                var pl = Put("Plinth", b, p, 180);
                Solid(pl);
                Interact(pl);
                var top = new GameObject("Top").transform;
                top.SetParent(pl.transform, false);
                top.localPosition = new Vector3(0, .96f, 0);
                var c = pl.AddComponent<Plinth>();
                c.index = i;
                c.top = top;
            }
            return b;
        }

        static void Gables(Transform par)
        {
            foreach (float x in new[] { X0, X1 })
            {
                var g = new GameObject("Gable");
                g.transform.SetParent(par);
                var m = new Mesh { name = "Gable" };
                float s = x < 0 ? 1 : -1;
                var v = new[] { new Vector3(x, WallH, Z0 - .3f), new Vector3(x, WallH, Z1 + .3f), new Vector3(x, WallH + Rise + .4f, 0) };
                m.vertices = v;
                m.uv = v.Select(p => new Vector2(p.z * .5f, p.y * .5f)).ToArray();
                m.colors = new[] { new Color(.9f, .86f, .78f), new Color(.9f, .86f, .78f), new Color(.9f, .86f, .78f) };
                m.triangles = s > 0 ? new[] { 0, 2, 1 } : new[] { 0, 1, 2 };
                m.RecalculateNormals();
                m.RecalculateBounds();
                SaveMesh(m);
                g.AddComponent<MeshFilter>().sharedMesh = m;
                g.AddComponent<MeshRenderer>().sharedMaterial = mats["Stone"];
            }
        }
        static GameObject Cylinder(string name, Vector3 c, float r, float h, Material mat)
        {
            var g = new GameObject(name);
            var m = new Mesh { name = name };
            int n = 64;
            var vs = new List<Vector3>();
            var uv = new List<Vector2>();
            var tr = new List<int>();
            for (int i = 0; i <= n; i++)
            {
                float a = i / (float)n * Mathf.PI * 2;
                var d = new Vector3(Mathf.Sin(a), 0, Mathf.Cos(a));
                vs.Add(c + d * r);
                vs.Add(c + d * r + Vector3.up * h);
                uv.Add(new Vector2(i / (float)n * 3, 0));
                uv.Add(new Vector2(i / (float)n * 3, 1));
                if (i < n)
                {
                    int k = i * 2;
                    tr.AddRange(new[] { k, k + 1, k + 2, k + 1, k + 3, k + 2 });
                }
            }
            m.SetVertices(vs);
            m.SetUVs(0, uv);
            m.SetTriangles(tr, 0);
            m.RecalculateNormals();
            m.RecalculateBounds();
            SaveMesh(m);
            g.AddComponent<MeshFilter>().sharedMesh = m;
            var mr = g.AddComponent<MeshRenderer>();
            mr.sharedMaterial = mat;
            mr.shadowCastingMode = ShadowCastingMode.Off;
            mr.receiveShadows = false;
            return g;
        }

        static VolumeProfile Profile()
        {
            const string path = "Assets/Settings/Shop.asset";
            var p = AssetDatabase.LoadAssetAtPath<VolumeProfile>(path);
            if (!p)
            {
                p = ScriptableObject.CreateInstance<VolumeProfile>();
                AssetDatabase.CreateAsset(p, path);
            }
            T Get<T>()
                where T : VolumeComponent
            {
                if (!p.TryGet(out T c))
                {
                    c = p.Add<T>();
                    AssetDatabase.AddObjectToAsset(c, p);
                }
                return c;
            }
            var b = Get<Bloom>();
            b.threshold.Override(1.1f);
            b.intensity.Override(.45f);
            b.scatter.Override(.6f);
            Get<Tonemapping>().mode.Override(TonemappingMode.Neutral);
            var c = Get<ColorAdjustments>();
            c.postExposure.Override(.15f);
            c.contrast.Override(8);
            c.saturation.Override(10);
            var v = Get<Vignette>();
            v.intensity.Override(.22f);
            v.smoothness.Override(.5f);
            EditorUtility.SetDirty(p);
            return p;
        }

        // ---- the heap -------------------------------------------------------------------------------
        /// <summary>
        /// Drops every coo (plus the legends and a few sets of bagpipes) onto the floor and lets physics settle them,
        /// then writes where each came to rest into Resources/Data/pile.bytes.
        /// </summary>
        static void Pile(CooLibrary lib, Herd herd)
        {
            var rnd = new System.Random(7);
            float R() => (float)rnd.NextDouble();
            var codes = new List<int>();
            foreach (var t in Catalogue.Types)
            {
                int k = Array.IndexOf(lib.keys, t.Key);
                if (k < 0) continue;
                for (int i = 0; i < t.count; i++) codes.Add(k);
            }
            for (int i = 0; i < Legends.Ids.Length; i++) codes.Add(-i - 1);
            for (int i = 0; i < 14; i++) codes.Add(Herd.PipesCode);
            for (int i = codes.Count - 1; i > 0; i--)
            {
                int j = rnd.Next(i + 1);
                (codes[i], codes[j]) = (codes[j], codes[i]);
            }
            var temp = new GameObject("TEMP heap").transform;
            var bodies = new List<(int code, Rigidbody rb)>();
            float sp = .26f;
            int per = 0;
            for (float x = -herd.pileRadius; x <= herd.pileRadius; x += sp)
                for (float z = -herd.pileRadius; z <= herd.pileRadius; z += sp)
                    if (x * x + z * z <= herd.pileRadius * herd.pileRadius) per++;
            int idx = 0;
            for (int layer = 0; idx < codes.Count; layer++)
                for (float x = -herd.pileRadius; x <= herd.pileRadius && idx < codes.Count; x += sp)
                    for (float z = -herd.pileRadius; z <= herd.pileRadius && idx < codes.Count; z += sp)
                    {
                        float d2 = x * x + z * z;
                        // a dome: higher layers keep nearer the middle
                        float lim = herd.pileRadius * Mathf.Max(.25f, 1 - layer * .09f);
                        if (d2 > lim * lim) continue;
                        int code = codes[idx++];
                        var p = herd.pileCentre + new Vector3(x + (R() - .5f) * .08f, .2f + layer * .27f, z + (R() - .5f) * .08f);
                        var rot = Quaternion.Euler(R() * 40 - 20, R() * 360, R() * 40 - 20);
                        GameObject g;
                        Vector3 size, centre;
                        if (code >= 0)
                        {
                            g = (GameObject)Object.Instantiate(lib.models[code], p, rot, temp);
                            size = lib.sizes[code];
                            centre = lib.centres[code];
                        }
                        else if (code == Herd.PipesCode)
                        {
                            g = (GameObject)Object.Instantiate(lib.bagpipes, p, rot, temp);
                            size = new Vector3(.22f, .2f, .26f) / .9f;
                            centre = new Vector3(0, .02f, 0);
                        }
                        else
                        {
                            g = (GameObject)Object.Instantiate(lib.legends[-code - 1], p, rot, temp);
                            size = new Vector3(.24f, .3f, .32f);
                            centre = new Vector3(0, .15f, 0);
                        }
                        float sc = code == Herd.PipesCode ? .9f : Herd.Scale;
                        if (code >= 0 && lib.keys[code].EndsWith("/BigRedBull")) sc *= 4.2f;
                        g.transform.localScale = Vector3.one * sc;
                        g.layer = Highlands.Layers.Coo;
                        var bc = g.AddComponent<BoxCollider>();
                        bc.size = code == Herd.PipesCode ? size : new Vector3(size.x * .72f, size.y * .9f, size.z * .9f);
                        bc.center = centre;
                        var rb = g.AddComponent<Rigidbody>();
                        rb.mass = .35f;
                        rb.angularDamping = .6f;
                        bodies.Add((code, rb));
                    }
            var mode = Physics.simulationMode;
            Physics.simulationMode = SimulationMode.Script;
            for (int s = 0; s < 900; s++) Physics.Simulate(1 / 60f);
            Physics.simulationMode = mode;
            using (var bw = new BinaryWriter(File.Open("Assets/Resources/Data/pile.bytes", FileMode.Create)))
            {
                bw.Write(bodies.Count);
                bw.Write(lib.keys.Length);
                foreach (var k in lib.keys) bw.Write(k);
                int lost = 0;
                foreach (var (code, rb) in bodies)
                {
                    var p = rb.position;
                    var q = rb.rotation;
                    if (p.y < -1 || float.IsNaN(p.x))
                    {
                        lost++;
                        p = herd.pileCentre + new Vector3(R() * 2 - 1, 1.5f, R() * 2 - 1);
                    }
                    bw.Write((short)code);
                    bw.Write(p.x);
                    bw.Write(p.y);
                    bw.Write(p.z);
                    bw.Write(q.x);
                    bw.Write(q.y);
                    bw.Write(q.z);
                    bw.Write(q.w);
                }
                Debug.Log($"HIGHLANDS heap {bodies.Count} bodies, {lost} fell through, top {bodies.Max(b => b.rb.position.y):0.00} m");
            }
            Object.DestroyImmediate(temp.gameObject);
            AssetDatabase.ImportAsset("Assets/Resources/Data/pile.bytes");
        }
    }

}
