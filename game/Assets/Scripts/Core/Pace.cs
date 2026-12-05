using UnityEngine;
using UnityEngine.Rendering.Universal;

namespace Highlands
{
    /// <summary>
    /// Keeps the frame rate steady: when frames run late and the graphics chip is the slow part it draws fewer pixels,
    /// and later tries for more again, never above the render scale the player chose. Also counts frames for the FPS readout.
    /// </summary>
    public class Pace : MonoBehaviour
    {
        public static Pace I;
        const float Least = .5f, Step = .05f;
        static UniversalRenderPipelineAsset asset;
        static float cap = 1;
        static readonly FrameTiming[] times = new FrameTiming[1];
        int frames, late, good, wait = 20;
        float gpu, rise, clock;
        int counted;
        /// <summary>Frames per second over the last half second, and the scale the 3D view is drawing at.</summary>
        public static float Fps, GpuMs;
        public static float Scale => asset ? asset.renderScale : 1;

        void Awake() => I = this;

        /// <summary>Start from the sharpest picture the player allowed.</summary>
        public static void Cap(UniversalRenderPipelineAsset a, float scale)
        {
            asset = a;
            a.renderScale = cap = scale;
        }

        static int Target => Settings.Caps[Settings.Cap] > 0 ? Settings.Caps[Settings.Cap] : Mathf.Max(60, (int)Screen.currentResolution.refreshRateRatio.value);

        void Update()
        {
            float dt = Time.unscaledDeltaTime;
            counted++;
            clock += dt;
            if (clock >= .5f)
            {
                Fps = counted / clock;
                counted = 0;
                clock = 0;
            }
            if (!asset) return;
            if (dt > .2f)
            {
                frames = late = 0; // loading, or the window was in the background
                return;
            }
            FrameTimingManager.CaptureFrameTimings();
            if (FrameTimingManager.GetLatestTimings(1, times) > 0)
            {
                gpu += (float)times[0].gpuFrameTime;
                GpuMs = Mathf.Lerp(GpuMs, (float)times[0].gpuFrameTime, .1f);
            }
            if (!Settings.AutoRes || Game.Testing)
            {
                if (asset.renderScale != cap) asset.renderScale = cap;
                return;
            }
            int target = Target;
            if (dt > 1.35f / target) late++;
            if (++frames < target) return;
            // About once a second. Fewer pixels only help when the graphics chip is the slow part.
            bool slow = late > frames * .12f, pixels = gpu <= 0 || gpu / frames > 800f / target;
            frames = late = 0;
            gpu = 0;
            if (slow)
            {
                good = 0;
                if (!pixels || asset.renderScale <= Least + .01f) return;
                // It was too much last time as well, so wait longer before the next try.
                if (Time.unscaledTime - rise < 15) wait = Mathf.Min(wait * 3, 600);
                asset.renderScale = Mathf.Max(Least, asset.renderScale - Step);
            }
            else if (++good > wait && asset.renderScale < cap - .01f)
            {
                good = 0;
                rise = Time.unscaledTime;
                asset.renderScale = Mathf.Min(cap, asset.renderScale + Step);
            }
        }
    }
}
