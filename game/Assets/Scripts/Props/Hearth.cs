using UnityEngine;

namespace Highlands
{
    /// <summary>The Bothy fire: soft additive flame tongues, a few drifting embers and a light that breathes with them.</summary>
    public class Hearth : MonoBehaviour
    {
        public Material flame, ember;
        public Light glow;
        public float width = .55f;
        float baseI, seed;

        void Start()
        {
            seed = Random.value * 100;
            if (glow) baseI = glow.intensity;
            Make("Flames", flame, f =>
                 {
                     var m = f.main;
                     m.startLifetime = new ParticleSystem.MinMaxCurve(.45f, .8f);
                     m.startSpeed = new ParticleSystem.MinMaxCurve(.3f, .6f);
                     m.startSize = new ParticleSystem.MinMaxCurve(.26f, .44f);
                     m.startRotation = new ParticleSystem.MinMaxCurve(-.3f, .3f);
                     m.maxParticles = 100;
                     var e = f.emission;
                     e.rateOverTime = 70;
                     var s = f.shape;
                     s.shapeType = ParticleSystemShapeType.Box;
                     s.scale = new Vector3(width, .02f, .14f);
                     var sz = f.sizeOverLifetime;
                     sz.enabled = true;
                     sz.size = new ParticleSystem.MinMaxCurve(1, new AnimationCurve(new Keyframe(0, .7f), new Keyframe(.25f, 1), new Keyframe(1, .15f)));
                     var col = f.colorOverLifetime;
                     col.enabled = true;
                     var g = new Gradient();
                     g.SetKeys(new[]
                               {
                                   new GradientColorKey(new Color(1, .72f, .34f), 0), new GradientColorKey(new Color(1, .42f, .1f), .3f),
                                   new GradientColorKey(new Color(.85f, .18f, .03f), .7f), new GradientColorKey(new Color(.4f, .05f, .01f), 1)
                               },
                               new[] { new GradientAlphaKey(0, 0), new GradientAlphaKey(.75f, .12f), new GradientAlphaKey(.45f, .6f), new GradientAlphaKey(0, 1) });
                     col.color = g;
                     var n = f.noise;
                     n.enabled = true;
                     n.strength = .35f;
                     n.frequency = 2.2f;
                     n.scrollSpeed = 1.2f;
                     var v = f.velocityOverLifetime;
                     v.enabled = true;
                     v.space = ParticleSystemSimulationSpace.Local;
                     v.x = new ParticleSystem.MinMaxCurve(0);
                     v.y = new ParticleSystem.MinMaxCurve(0);
                     // draw toward the middle so the flame tapers to a point
                     v.orbitalY = new ParticleSystem.MinMaxCurve(0);
                     v.radial = new ParticleSystem.MinMaxCurve(-.35f);
                     v.z = new ParticleSystem.MinMaxCurve(0);
                 });
            Make("Embers", ember, f =>
                 {
                     var m = f.main;
                     m.startLifetime = new ParticleSystem.MinMaxCurve(1.2f, 2.2f);
                     m.startSpeed = new ParticleSystem.MinMaxCurve(.4f, .9f);
                     m.startSize = new ParticleSystem.MinMaxCurve(.02f, .04f);
                     m.startColor = new ParticleSystem.MinMaxGradient(new Color(1, .7f, .25f), new Color(1, .4f, .1f));
                     m.maxParticles = 30;
                     m.gravityModifier = -.05f;
                     var e = f.emission;
                     e.rateOverTime = 5;
                     var s = f.shape;
                     s.shapeType = ParticleSystemShapeType.Box;
                     s.scale = new Vector3(width * .8f, .02f, .1f);
                     var col = f.colorOverLifetime;
                     col.enabled = true;
                     var g = new Gradient();
                     g.SetKeys(new[] { new GradientColorKey(Color.white, 0), new GradientColorKey(Color.white, 1) },
                               new[] { new GradientAlphaKey(1, 0), new GradientAlphaKey(.8f, .7f), new GradientAlphaKey(0, 1) });
                     col.color = g;
                     var n = f.noise;
                     n.enabled = true;
                     n.strength = .5f;
                     n.frequency = 1.4f;
                 });
        }

        void Make(string name, Material mat, System.Action<ParticleSystem> setup)
        {
            var go = new GameObject(name);
            go.transform.SetParent(transform, false);
            // particle systems emit along their local +z: tip it up so the flames rise
            go.transform.localRotation = Quaternion.Euler(-90, 0, 0);
            var ps = go.AddComponent<ParticleSystem>();
            ps.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);
            var m = ps.main;
            m.simulationSpace = ParticleSystemSimulationSpace.World;
            m.playOnAwake = true;
            m.loop = true;
            m.scalingMode = ParticleSystemScalingMode.Hierarchy;
            setup(ps);
            var r = go.GetComponent<ParticleSystemRenderer>();
            r.sharedMaterial = mat;
            r.renderMode = ParticleSystemRenderMode.Billboard;
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            r.receiveShadows = false;
            r.sortingFudge = name == "Embers" ? -1 : 0;
            ps.Play();
        }

        void Update()
        {
            if (!glow) return;
            float t = Time.time + seed;
            glow.intensity = baseI * (.82f + Mathf.PerlinNoise(t * 3.1f, 0) * .3f + Mathf.Sin(t * 17) * .03f);
        }
    }
}
