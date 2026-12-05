using UnityEngine;

namespace Highlands
{
    /// <summary>A grumpy set of bagpipes hiding in the heap. Disturb them and they wheeze, swell up and burst.</summary>
    public class Bagpipes : MonoBehaviour
    {
        public bool Lit, Held;
        Rigidbody rb;
        float fuse;
        Vector3 baseScale;
        const float Fuse = 3.4f, Radius = 3.6f;

        void Awake()
        {
            baseScale = transform.localScale;
            rb = gameObject.AddComponent<Rigidbody>();
            rb.mass = .5f;
            rb.angularDamping = .5f;
            var b = gameObject.AddComponent<BoxCollider>();
            b.size = new Vector3(.22f, .2f, .26f);
            b.center = new Vector3(0, .02f, 0);
            foreach (var t in GetComponentsInChildren<Transform>(true)) t.gameObject.layer = Layers.Coo;
        }
        void OnEnable() => Herd.I?.Pipes.Add(this);
        void OnDisable() => Herd.I?.Pipes.Remove(this);

        public void Light()
        {
            if (Lit) return;
            Lit = true;
            fuse = Fuse;
            baseScale = transform.localScale;
            Sfx.Play("pipes_start", .9f, transform.position);
        }
        public void Grab(Transform hand)
        {
            Held = true;
            Light();
            rb.isKinematic = true;
            GetComponent<Collider>().enabled = false;
            transform.SetParent(hand, false);
            transform.localPosition = new Vector3(-.05f, .02f, .05f);
            transform.localRotation = Quaternion.Euler(0, 160, 0);
            foreach (var t in GetComponentsInChildren<Transform>(true)) t.gameObject.layer = Layers.Held;
        }
        public void Release(Vector3 p, Vector3 v)
        {
            Held = false;
            transform.SetParent(null, true);
            transform.position = p;
            foreach (var t in GetComponentsInChildren<Transform>(true)) t.gameObject.layer = Layers.Coo;
            GetComponent<Collider>().enabled = true;
            rb.isKinematic = false;
            rb.linearVelocity = v;
            rb.angularVelocity = Random.insideUnitSphere * 8;
        }

        void Update()
        {
            if (!Lit || Game.Paused) return;
            fuse -= Time.deltaTime;
            float k = 1 - fuse / Fuse;
            Sfx.Loop("pipes_wheeze", .55f + k * .4f, .8f + k * .7f);
            float swell = 1 + k * k * .55f + Mathf.Sin(Time.time * (10 + k * 30)) * .05f * (.3f + k);
            transform.localScale = baseScale * swell;
            if (Random.value < Time.deltaTime * (4 + k * 14)) Fx.Puff(transform.position + Random.insideUnitSphere * .1f, 1);
            if (fuse <= 0) Burst();
        }

        void Burst()
        {
            var p = transform.position;
            Sfx.Play("pipes_burst", 1, p);
            Fx.Boom(p);
            Hud.I?.Shake(Mathf.Clamp01(1.4f - Vector3.Distance(p, Player.I.transform.position) / 8));
            foreach (var c in Physics.OverlapSphere(p, Radius, 1 << Layers.Coo, QueryTriggerInteraction.Ignore))
            {
                var r = c.attachedRigidbody;
                if (!r || r == rb) continue;
                r.WakeUp();
                r.AddExplosionForce(9, p, Radius, 1.6f, ForceMode.VelocityChange);
                r.angularVelocity = Random.insideUnitSphere * 10;
                if (r.GetComponent<Bagpipes>() is Bagpipes o && o != this && Random.value < .5f) o.Light();
            }
            if (Held) Hands.I.Scatter(p);
            else if (Vector3.Distance(p, Player.I.transform.position + Vector3.up) < 2.2f) Game.I.Achieve("bagpipe");
            Game.I.S.piped++;
            Destroy(gameObject);
        }
    }
}
