using System;
using UnityEditor;
using UnityEditor.Build;
using UnityEngine;
#if UNITY_IOS
using System.IO;
using UnityEditor.Callbacks;
using UnityEditor.iOS.Xcode;
#endif

namespace Highlands.EditorTools
{
    /// <summary>What an iPhone and an iPad need to know about the game. Build.IOS and Build.Simulator call this first.</summary>
    public static class Phone
    {
        public const string Id = "com.nearbycoder.sortthemhighlands";
        public const string Team = "4F2YLTHL8T";

        /// <summary>The Xcode post-processing below only exists when the editor compiled for iOS: switch to it first
        /// (File > Build Profiles, or -buildTarget iOS on the command line), or the app ships without its Info.plist settings.</summary>
        public static bool Ready()
        {
#if UNITY_IOS
            return true;
#else
            Debug.LogError("HIGHLANDS switch the editor to iOS before building for iPhone (File > Build Profiles, or -buildTarget iOS)");
            if (Application.isBatchMode) EditorApplication.Exit(4);
            return false;
#endif
        }

        public static void Settings()
        {
            PlayerSettings.SetApplicationIdentifier(NamedBuildTarget.iOS, Id);
            PlayerSettings.SetScriptingBackend(NamedBuildTarget.iOS, ScriptingImplementation.IL2CPP);
            PlayerSettings.iOS.appleDeveloperTeamID = Team;
            PlayerSettings.iOS.appleEnableAutomaticSigning = true;
            PlayerSettings.iOS.targetDevice = iOSTargetDevice.iPhoneAndiPad;
            PlayerSettings.iOS.targetOSVersionString = "16.0";
            PlayerSettings.iOS.buildNumber = Environment.GetEnvironmentVariable("HIGHLANDS_BUILD") ?? "1";
            PlayerSettings.iOS.requiresFullScreen = true;   // always sideways, so an iPad runs it full screen
            PlayerSettings.iOS.hideHomeButton = false;
            PlayerSettings.iOS.deferSystemGesturesMode = UnityEngine.iOS.SystemGestureDeferMode.All;   // thumbs live near the edges
            PlayerSettings.iOS.statusBarStyle = iOSStatusBarStyle.LightContent;
            PlayerSettings.iOS.appInBackgroundBehavior = iOSAppInBackgroundBehavior.Suspend;
            PlayerSettings.statusBarHidden = true;
            PlayerSettings.defaultInterfaceOrientation = UIOrientation.AutoRotation;
            PlayerSettings.allowedAutorotateToLandscapeLeft = PlayerSettings.allowedAutorotateToLandscapeRight = true;
            PlayerSettings.allowedAutorotateToPortrait = PlayerSettings.allowedAutorotateToPortraitUpsideDown = false;
            PlayerSettings.accelerometerFrequency = 0;
            PlayerSettings.enableFrameTimingStats = true;   // Pace watches these
            PlayerSettings.SetUseDefaultGraphicsAPIs(BuildTarget.iOS, true);
            int level = QualitySettings.GetQualityLevel();
            for (int i = 0; i < QualitySettings.names.Length; i++)
            {
                QualitySettings.SetQualityLevel(i, false);
                QualitySettings.antiAliasing = 4;   // the same as the pipeline, or the first frame fails
            }
            QualitySettings.SetQualityLevel(level, false);

            // the launch screen: the logo on the shop's dark red
            var logo = AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Resources/Icons/logo.png");
            PlayerSettings.iOS.SetiPhoneLaunchScreenType(iOSLaunchScreenType.ImageAndBackgroundRelative);
            PlayerSettings.iOS.SetiPadLaunchScreenType(iOSLaunchScreenType.ImageAndBackgroundRelative);
            foreach (iOSLaunchScreenImageType t in Enum.GetValues(typeof(iOSLaunchScreenImageType))) PlayerSettings.iOS.SetLaunchScreenImage(logo, t);
            var so = new SerializedObject(AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/ProjectSettings.asset")[0]);
            foreach (string n in new[] { "iOSLaunchScreen", "iOSLaunchScreeniPad" })
            {
                if (so.FindProperty(n + "BackgroundColor") is SerializedProperty c) c.colorValue = new Color32(58, 36, 24, 255);
                if (so.FindProperty(n + "FillPct") is SerializedProperty f) f.floatValue = 46;
            }
            // the GPU Resident Drawer draws the shop on a phone too, and it passes over anything statically batched
            var batching = so.FindProperty("m_BuildTargetBatching");
            for (int i = 0; batching != null && i < batching.arraySize; i++)
            {
                var e = batching.GetArrayElementAtIndex(i);
                if (e.FindPropertyRelative("m_BuildTarget").stringValue == "iPhone") e.FindPropertyRelative("m_StaticBatching").intValue = 0;
            }
            so.ApplyModifiedPropertiesWithoutUndo();
        }
#if UNITY_IOS
        [PostProcessBuild(50)]
        static void Plist(BuildTarget target, string path)
        {
            if (target != BuildTarget.iOS) return;
            string file = Path.Combine(path, "Info.plist");
            var doc = new PlistDocument();
            doc.ReadFromFile(file);
            var p = doc.root;
            p.SetBoolean("GCSupportsControllerUserInteraction", true);
            p.CreateArray("GCSupportedGameControllers").AddDict().SetString("ProfileName", "ExtendedGamepad");
            p.SetBoolean("GCSupportsGameMode", true);
            p.SetString("LSApplicationCategoryType", "public.app-category.casual-games");
            p.SetBoolean("UIApplicationSupportsIndirectInputEvents", true);   // a mouse or trackpad on an iPad
            p.SetBoolean("ITSAppUsesNonExemptEncryption", false);
            p.SetBoolean("CADisableMinimumFrameDurationOnPhone", true);   // allows 120 frames a second
            p.SetBoolean("UIRequiresFullScreen", true);
            p.SetBoolean("UIStatusBarHidden", true);
            p.SetBoolean("UIViewControllerBasedStatusBarAppearance", false);
            void Turns(string key)
            {
                var a = p.CreateArray(key);
                foreach (string w in new[] { "LandscapeRight", "LandscapeLeft" }) a.AddString("UIInterfaceOrientation" + w);
            }
            Turns("UISupportedInterfaceOrientations");
            Turns("UISupportedInterfaceOrientations~ipad");
            doc.WriteToFile(file);

            // GameController is linked so a pad is picked up; the project builds with automatic signing for the team
            var proj = new PBXProject();
            string pp = PBXProject.GetPBXProjectPath(path);
            proj.ReadFromFile(pp);
            string main = proj.GetUnityMainTargetGuid(), fw = proj.GetUnityFrameworkTargetGuid();
            proj.AddFrameworkToProject(fw, "GameController.framework", false);
            foreach (string t in new[] { main, fw })
            {
                proj.SetBuildProperty(t, "DEVELOPMENT_TEAM", Team);
                proj.SetBuildProperty(t, "ENABLE_BITCODE", "NO");
            }
            proj.SetBuildProperty(main, "CODE_SIGN_STYLE", "Automatic");
            proj.SetBuildProperty(main, "TARGETED_DEVICE_FAMILY", "1,2");
            proj.WriteToFile(pp);
        }
#endif
    }
}
