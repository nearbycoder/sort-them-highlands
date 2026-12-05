using UnityEngine;

namespace Highlands
{
    /// <summary>First-person walking about the shop: look, walk, run, crouch, hop, and wade through the heap.</summary>
    [RequireComponent(typeof(CharacterController))]
    public class Player : MonoBehaviour
    {
        public static Player I;
        public Camera cam;
        public bool Frozen;
        public float yaw, pitch;
        public Vector3 Velocity => cc ? cc.velocity : Vector3.zero;
        CharacterController cc;
        Vector3 vel;
        float eye = 1.62f, bobT, bob, landKick, stepT, fovKick;
        bool crouched, grounded;
        readonly Collider[] near = new Collider[48];

        void Awake()
        {
            I = this;
            cc = GetComponent<CharacterController>();
            yaw = transform.eulerAngles.y;
        }

        public void Teleport(Vector3 p, float y)
        {
            cc.enabled = false;
            transform.position = p;
            yaw = y;
            pitch = 0;
            transform.rotation = Quaternion.Euler(0, yaw, 0);
            cc.enabled = true;
            vel = Vector3.zero;
        }
        public void Face(Vector3 at, float t)
        {
            var d = at - cam.transform.position;
            float wantYaw = Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg;
            float wantPitch = -Mathf.Atan2(d.y, new Vector2(d.x, d.z).magnitude) * Mathf.Rad2Deg;
            yaw = Mathf.LerpAngle(yaw, wantYaw, t);
            pitch = Mathf.Lerp(pitch, wantPitch, t);
            transform.rotation = Quaternion.Euler(0, yaw, 0);
            cam.transform.localRotation = Quaternion.Euler(pitch, 0, 0);
        }

        void Update()
        {
            In.Track();
            if (Frozen || Game.Paused || Time.timeScale == 0) return;
            float dt = Time.deltaTime;
            var look = In.Look;
            yaw += look.x;
            pitch = Mathf.Clamp(pitch - look.y, -86, 86);
            transform.rotation = Quaternion.Euler(0, yaw, 0);

            var g = Game.I;
            bool canRun = g.Has(Upgrade.Sprint), canCrouch = g.Has(Upgrade.Crouch);
            crouched = canCrouch && In.Crouch;
            bool run = canRun && In.Sprint && !crouched && In.Move.y > .1f;
            float speed = crouched ? 2.1f : run ? 7.2f : 4.3f;
            var m = In.Move;
            var want = (transform.right * m.x + transform.forward * m.y) * speed;
            float acc = cc.isGrounded ? 14 : 4;
            vel.x = Mathf.MoveTowards(vel.x, want.x, acc * speed * dt);
            vel.z = Mathf.MoveTowards(vel.z, want.z, acc * speed * dt);
            if (cc.isGrounded)
            {
                if (!grounded && vel.y < -4) landKick = Mathf.Min(.12f, -vel.y * .012f);
                vel.y = -2;
                if (In.Jump && !crouched)
                {
                    vel.y = 5.2f;
                    Sfx.Play("jump", .35f);
                }
            }
            else
                vel.y -= 16 * dt;
            grounded = cc.isGrounded;
            float h = crouched ? 1.05f : 1.8f;
            cc.height = Mathf.MoveTowards(cc.height, h, dt * 6);
            cc.center = new Vector3(0, cc.height / 2 + .02f, 0);
            cc.Move(vel * dt);

            // camera: eye height, a gentle bob while walking, a dip on landing
            float flat = new Vector2(cc.velocity.x, cc.velocity.z).magnitude;
            eye = Mathf.Lerp(eye, crouched ? .95f : 1.62f, dt * 10);
            if (cc.isGrounded && flat > .5f)
            {
                bobT += dt * flat * 1.9f;
                stepT += dt * flat;
                if (stepT > (run ? 2.3f : 1.7f))
                {
                    stepT = 0;
                    Sfx.Play("step", run ? .22f : .14f);
                }
            }
            bob = Mathf.Lerp(bob, cc.isGrounded && flat > .5f && Settings.Bob ? 1 : 0, dt * 6);
            landKick = Mathf.MoveTowards(landKick, 0, dt * .6f);
            cam.transform.localPosition = new Vector3(Mathf.Cos(bobT) * .025f * bob, eye + Mathf.Abs(Mathf.Sin(bobT)) * .035f * bob - landKick, 0);
            cam.transform.localRotation = Quaternion.Euler(pitch, 0, Mathf.Cos(bobT) * .35f * bob);
            fovKick = Mathf.Lerp(fovKick, run ? 6 : 0, dt * 5);
            cam.fieldOfView = Settings.Fov + fovKick;

            Wade();
        }

        /// <summary>Coos underfoot get nudged out of the way rather than blocking the path.</summary>
        void Wade()
        {
            var p = transform.position;
            int n = Physics.OverlapCapsuleNonAlloc(p + Vector3.up * .1f, p + Vector3.up * .9f, .55f, near, 1 << Layers.Coo, QueryTriggerInteraction.Ignore);
            var v = new Vector3(cc.velocity.x, 0, cc.velocity.z);
            for (int i = 0; i < n; i++)
            {
                var rb = near[i].attachedRigidbody;
                if (!rb || rb.isKinematic) continue;
                var d = rb.position - p;
                d.y = 0;
                float push = Mathf.Max(v.magnitude, .8f);
                var dir = d.sqrMagnitude > .0001f ? d.normalized : transform.forward;
                var want = dir * push * .8f + v * .6f + Vector3.up * Mathf.Min(push * .3f, 1.4f);
                var cur = rb.linearVelocity;
                if (Vector3.Dot(cur, want.normalized) >= want.magnitude) continue;
                rb.WakeUp();
                rb.linearVelocity = Vector3.Lerp(cur, want, .5f);
            }
        }
    }
}
