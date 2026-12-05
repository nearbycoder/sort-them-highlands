using UnityEngine;

namespace Highlands
{
    /// <summary>One wee coo: loose in the heap, in your arms, flying, or settled on its shelf.</summary>
    public class Coo : MonoBehaviour
    {
        public enum St
        {
            Loose,
            Held,
            Flying,
            Shelved
        }
        public TypeData type;
        public int legend = -1;           // one of the Hall of Hooves coos
        public bool weeYou;
        public St state;
        public Rigidbody rb;
        public BoxCollider box;
        public Renderer[] rends;
        public float thrownAt = -99;
        public Vector3 thrownFrom;
        static MaterialPropertyBlock mpb;
        Color flash;

        public string Name => legend >= 0 ? Legends.Names[legend] : weeYou ? "Wee You" : type?.name ?? "Coo";
        public bool Special => legend >= 0 || weeYou;
        public bool Same(Coo o) => o && o.type == type && o.legend == legend && o.weeYou == weeYou;

        public void Setup()
        {
            rends = GetComponentsInChildren<Renderer>(true);
        }

        /// <summary>Loose coos cast shadows; one tucked into a cubby doesn't need to, which saves drawing thousands of them again for the shadows.</summary>
        public void Shadows(bool on)
        {
            var m = on ? UnityEngine.Rendering.ShadowCastingMode.On : UnityEngine.Rendering.ShadowCastingMode.Off;
            foreach (var r in rends)
                if (r) r.shadowCastingMode = m;
        }

        public void Physics(bool on)
        {
            if (on)
            {
                if (!rb)
                {
                    rb = gameObject.AddComponent<Rigidbody>();
                    rb.mass = .35f;
                    rb.linearDamping = .05f;
                    rb.angularDamping = .6f;
                    rb.collisionDetectionMode = CollisionDetectionMode.Discrete;
                    rb.maxDepenetrationVelocity = 2;
                }
                box.enabled = true;
                gameObject.layer = Layers.Coo;
            }
            else
            {
                if (rb) Destroy(rb);
                rb = null;
                box.enabled = false;
            }
        }

        /// <summary>A glow drawn over the coo's own colours: the Spot ability, completed shelves, the finale.</summary>
        public void Flash(Color c)
        {
            if (c == flash) return;
            flash = c;
            mpb ??= new MaterialPropertyBlock();
            foreach (var r in rends)
            {
                if (!r) continue;
                if (c.a <= 0)
                {
                    // no block at all, so the GPU Resident Drawer can instance it again
                    r.SetPropertyBlock(null);
                    continue;
                }
                r.GetPropertyBlock(mpb);
                mpb.SetColor("_Flash", c);
                r.SetPropertyBlock(mpb);
            }
        }

        void OnTriggerEnter(Collider c)
        {
            if (state != St.Loose || Time.time - thrownAt > 3.5f || c.gameObject.layer != Layers.Slot) return;
            var s = c.GetComponentInParent<Slot>();
            if (!s) return;
            if (s.Accepts(this) && Game.I.Has(Upgrade.AutoShelf))
            {
                float d = Vector3.Distance(thrownFrom, transform.position);
                if (d > 10) Game.I.Achieve("thrower");
                s.Take(this, true);
            }
        }
        void OnCollisionEnter(Collision c)
        {
            float v = c.relativeVelocity.magnitude;
            if (v > 2.2f && Time.time - lastBump > .25f)
            {
                lastBump = Time.time;
                Sfx.Play("bump", Mathf.Clamp01(v / 8) * .5f, transform.position);
                if (v > 5 && Random.value < .35f) Sfx.Moo(transform.position, .5f, legend >= 0 ? .8f : 1);
            }
            if (Time.time - thrownAt < 3 && c.collider.GetComponentInParent<Bagpipes>() is Bagpipes b) b.Light();
        }
        float lastBump;
    }
}
