using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Highlands
{
    /// <summary>
    /// What you carry and what you do with it: pick coos up, put them on their shelf, throw them, drop them,
    /// and the three abilities. Carried coos are grouped by kind; the scroll wheel picks a group.
    /// </summary>
    public class Hands : MonoBehaviour
    {
        public static Hands I;
        public class Group
        {
            public string key;
            public readonly List<Coo> coos = new List<Coo>();
            public Coo First => coos[0];
            public string Name => First.Name;
            public TypeData Type => First.type;
        }
        public readonly List<Group> Groups = new List<Group>();
        public int Selected;
        public int Count { get; private set; }
        public Group Current => Selected >= 0 && Selected < Groups.Count ? Groups[Selected] : null;
        public Bagpipes HeldPipes;
        public Transform view;          // where the held coo is drawn, in front of the camera
        public Camera cam;

        // what the crosshair is on
        public Coo AimCoo { get; private set; }
        public Slot AimSlot { get; private set; }
        public Thing AimThing { get; private set; }
        public Bagpipes AimPipes { get; private set; }
        public float AimDist { get; private set; }
        public string Warn { get; private set; }
        float warnT, pickT, putT, throwT;
        public readonly float[] ready = new float[3];
        public readonly float[] activeUntil = new float[3];
        Coo shown;
        float swing, viewBob;
        readonly List<Coo> spotted = new List<Coo>();

        void Awake() => I = this;

        static string KeyOf(Coo c) => c.legend >= 0 ? "legend:" + c.legend : c.weeYou ? "weeyou" : c.type.Key;
        public float Reach => Game.I.Value(Upgrade.Reach);
        public bool Full => Count >= Game.I.Carry;

        void Update()
        {
            if (Game.Paused || Player.I.Frozen || !Herd.I.Ready)
            {
                // nothing is aimed at while you can't act, so no stale "[E] Talk to Hamish" hangs about
                if (Player.I.Frozen)
                {
                    AimCoo = null;
                    AimSlot = null;
                    AimThing = null;
                    AimPipes = null;
                }
                ShowHeld();
                return;
            }
            Aim();
            if (Time.time > warnT) Warn = null;

            int sc = In.Scroll;
            if (sc != 0 && Groups.Count > 1)
            {
                Selected = (Selected + sc + Groups.Count) % Groups.Count;
                Sfx.Play("tick", .35f);
                Hud.I?.Dirty();
            }

            if (HeldPipes)
            {
                if (In.AltDown || In.FireDown) ThrowPipes();
            }
            else
            {
                if (In.FireDown) pickT = putT = 0;
                if (In.Fire) Primary();
                if (In.AltDown) throwT = 0;
                if (In.Alt && Time.time > throwT && Current != null)
                {
                    throwT = Time.time + .16f;
                    Throw(false);
                }
                if (In.DropDown && Current != null) Throw(true);
            }
            // things you'd press [E] for are used with a tap too
            if (AimThing && (In.UseDown || In.TapAt != null && !AimThing.Clicks && !HeldPipes)) AimThing.Use();
            int ab = In.Ability;
            if (ab >= 0) Ability(ab);
            UpdateSpot();
            ShowHeld();
        }

        void Aim()
        {
            AimCoo = null;
            AimSlot = null;
            AimThing = null;
            AimPipes = null;
            // a tap on a touch screen aims where the finger landed rather than at the middle
            var tap = In.TapAt;
            var ray = tap is Vector2 at ? cam.ScreenPointToRay(at) : new Ray(cam.transform.position, cam.transform.forward);
            float reach = Reach;
            if (tap != null) TooFar(ray, reach);
            if (!Physics.Raycast(ray, out var hit, Mathf.Max(reach, 3.4f), Layers.AimMask, QueryTriggerInteraction.Collide))
            {
                // a forgiving second look for coos just off the crosshair
                if (Physics.SphereCast(ray, .09f, out hit, reach, 1 << Layers.Coo, QueryTriggerInteraction.Ignore)) Hit(hit, reach);
                return;
            }
            Hit(hit, reach);
            // a machine's reach zone is wider than the machine: a coo you can see inside it is the one you meant
            if (AimThing && hit.collider.isTrigger &&
                Physics.Raycast(ray, out var inside, reach, 1 << Layers.Coo | 1 << Layers.Slot | Layers.Solid, QueryTriggerInteraction.Collide) &&
                (inside.collider.gameObject.layer == Layers.Coo || inside.collider.gameObject.layer == Layers.Slot) &&
                !inside.collider.GetComponentInParent<Thing>())
            {
                AimThing = null;
                Hit(inside, reach);
            }
            // a coo that tumbled into a cubby sits inside the shelf's target zone; with empty arms, it wins
            if (AimSlot && Count == 0 &&
                Physics.Raycast(ray, out var behind, reach, 1 << Layers.Coo | Layers.Solid, QueryTriggerInteraction.Ignore) &&
                behind.collider.gameObject.layer == Layers.Coo)
            {
                AimSlot = null;
                Hit(behind, reach);
            }
            if (!AimCoo && !AimSlot && !AimThing && !AimPipes &&
                Physics.SphereCast(ray, .09f, out var h2, reach, 1 << Layers.Coo, QueryTriggerInteraction.Ignore) && h2.distance < hit.distance + .05f)
                Hit(h2, reach);
            if (tap == null) return;
            // a fingertip is less exact than a crosshair: a tap that just misses a shelf or a coo still counts
            if (!AimCoo && !AimSlot && !AimThing && !AimPipes &&
                Physics.SphereCast(ray, .14f, out var h3, reach, 1 << Layers.Coo | 1 << Layers.Slot, QueryTriggerInteraction.Collide) && h3.distance < hit.distance + .3f)
                Hit(h3, reach);
            // and a tap on the cubby next door to the right one, with that coo in your arms, means the right one
            if (AimSlot && Count > 0 && !Groups.Exists(g => AimSlot.Accepts(g.First)))
            {
                Slot best = null;
                float bd = .45f * .45f;
                foreach (var g in Groups)
                    if (g.Type != null && Slot.ByType.TryGetValue(g.Type, out var s) && s.Accepts(g.First))
                    {
                        float d = (s.Centre - hit.point).sqrMagnitude;
                        if (d < bd)
                        {
                            bd = d;
                            best = s;
                        }
                    }
                if (best) AimSlot = best;
            }
        }
        /// <summary>A tap on a coo or a shelf across the shop says to walk closer, since nothing happens otherwise.</summary>
        void TooFar(Ray ray, float reach)
        {
            if (!Physics.Raycast(ray, out var far, 40, Layers.AimMask, QueryTriggerInteraction.Collide) || far.distance <= reach) return;
            int l = far.collider.gameObject.layer;
            if (l == Layers.Coo || l == Layers.Slot) Say(l == Layers.Coo ? "Walk a bit closer to grab that one." : "Walk a bit closer to that shelf.");
        }
        void Hit(RaycastHit hit, float reach)
        {
            AimDist = hit.distance;
            var go = hit.collider.gameObject;
            if (go.layer == Layers.Coo && hit.distance <= reach)
            {
                AimCoo = hit.collider.GetComponentInParent<Coo>();
                AimPipes = AimCoo ? null : hit.collider.GetComponentInParent<Bagpipes>();
            }
            else if (go.layer == Layers.Slot && hit.distance <= reach)
                AimSlot = hit.collider.GetComponentInParent<Slot>();
            else if (go.layer == Layers.Interact)
            {
                var t = hit.collider.GetComponentInParent<Thing>();
                if (t && hit.distance <= Mathf.Max(t.Reach, reach)) AimThing = t;
            }
        }

        public void Say(string w, float t = 1.6f)
        {
            Warn = w;
            warnT = Time.time + t;
        }

        void Primary()
        {
            if (AimPipes && In.FireDown)
            {
                if (!AimPipes.Lit && !AimPipes.Held) GrabPipes(AimPipes);
                return;
            }
            if (AimCoo && AimCoo.state == Coo.St.Loose)
            {
                if (Time.time < pickT) return;
                pickT = Time.time + .13f;
                if (Full)
                {
                    if (In.FireDown)
                    {
                        Say("Your arms are full!");
                        Sfx.Play("nope", .5f);
                    }
                    return;
                }
                Pick(AimCoo);
                return;
            }
            if (AimSlot)
            {
                if (Time.time < putT) return;
                putT = Time.time + .11f;
                Shelve(AimSlot);
                return;
            }
            if (AimThing && AimThing.Clicks && In.FireDown) AimThing.Use();
        }

        public void Pick(Coo c, bool quiet = false)
        {
            Herd.I.Settle(c);
            c.state = Coo.St.Held;
            c.gameObject.SetActive(false);
            Add(c);
            if (!quiet)
            {
                Sfx.Play("pick", .55f, null, 1 + Count * .02f);
                if (Random.value < .3f) Sfx.Moo(c.transform.position, .35f, c.legend >= 0 ? .85f : 1.1f);
                Fx.Puff(c.transform.position, 4);
            }
            if (c.legend >= 0)
                Hud.I?.Toast(c.Name, "A legendary coo! Take it to the Hall of Hooves in the Bothy.", null);
        }
        void Add(Coo c)
        {
            string k = KeyOf(c);
            var g = Groups.Find(x => x.key == k);
            if (g == null)
            {
                g = new Group { key = k };
                Groups.Add(g);
                if (Groups.Count == 1) Selected = 0;
            }
            g.coos.Add(c);
            Count++;
            Hud.I?.Dirty();
        }
        public Coo Take(Group g)
        {
            var c = g.coos[g.coos.Count - 1];
            g.coos.RemoveAt(g.coos.Count - 1);
            Count--;
            if (g.coos.Count == 0)
            {
                int i = Groups.IndexOf(g);
                Groups.RemoveAt(i);
                if (Selected >= i && Selected > 0) Selected--;
            }
            Hud.I?.Dirty();
            return c;
        }

        public void Shelve(Slot s)
        {
            Group g = Current;
            if (g == null || !s.Accepts(g.First))
                g = Groups.Find(x => s.Accepts(x.First));
            if (g == null)
            {
                if (!In.FireDown) return;
                if (s.Full) Say("This shelf is already full.");
                else if (Count == 0) Say($"This shelf is for {s.type.name}.");
                else Say($"Wrong shelf! This one's for {s.type.name}.");
                Sfx.Play("nope", .5f);
                return;
            }
            Selected = Groups.IndexOf(g);
            var c = Take(g);
            c.gameObject.SetActive(true);
            c.transform.position = view.position;
            c.transform.rotation = view.rotation;
            c.transform.localScale = Vector3.one * Herd.ScaleOf(c.type);
            swing = 1;
            s.Take(c);
        }

        public void Throw(bool drop)
        {
            var g = Current;
            var c = Take(g);
            var t = cam.transform;
            var p = t.position + t.forward * .45f + t.right * .12f - t.up * .1f;
            if (Physics.Linecast(t.position, p, Layers.Solid)) p = t.position + t.forward * .1f;
            var v = drop ? t.forward * 1.2f + Player.I.Velocity * .5f
                         : t.forward * Game.I.Value(Upgrade.Throw) + Vector3.up * 1.4f + Player.I.Velocity * .6f;
            Herd.I.Free(c, p, Quaternion.LookRotation(t.forward) * Quaternion.Euler(Random.Range(-20, 20), Random.Range(-40, 40), 0), v);
            if (!drop)
            {
                c.thrownAt = Time.time;
                c.thrownFrom = p;
                c.rb.interpolation = RigidbodyInterpolation.Interpolate;
                c.rb.collisionDetectionMode = CollisionDetectionMode.ContinuousDynamic;
                StartCoroutine(Calm(c));
                Game.I.S.thrown++;
                Sfx.Play("throw", .5f, null, Random.Range(.95f, 1.15f));
                if (Random.value < .45f) Sfx.Moo(p, .45f, 1.25f);
            }
            else
                Sfx.Play("drop", .4f);
            swing = drop ? .4f : 1;
        }
        IEnumerator Calm(Coo c)
        {
            yield return new WaitForSeconds(3.5f);
            if (c && c.rb)
            {
                c.rb.interpolation = RigidbodyInterpolation.None;
                c.rb.collisionDetectionMode = CollisionDetectionMode.Discrete;
            }
        }

        // ---- bagpipes ----------------------------------------------------------------------
        void GrabPipes(Bagpipes b)
        {
            HeldPipes = b;
            b.Grab(view);
            Say("Uh oh, grumpy bagpipes! Throw them! [RMB]", 3);
        }
        void ThrowPipes()
        {
            var t = cam.transform;
            var b = HeldPipes;
            HeldPipes = null;
            b.Release(t.position + t.forward * .6f, t.forward * Game.I.Value(Upgrade.Throw) * 1.1f + Vector3.up * 2 + Player.I.Velocity * .5f);
            Sfx.Play("throw", .6f, null, .8f);
            swing = 1;
        }
        /// <summary>The pipes went off in your hands: everything you carried goes flying.</summary>
        public void Scatter(Vector3 from)
        {
            HeldPipes = null;
            Game.I.Achieve("bagpipe");
            var t = cam.transform;
            while (Groups.Count > 0)
            {
                var c = Take(Groups[0]);
                var dir = (Random.onUnitSphere + Vector3.up * 1.2f).normalized;
                Herd.I.Free(c, t.position + t.forward * .4f + dir * .3f, Random.rotation, dir * Random.Range(4f, 8f) + t.forward * 2);
            }
        }

        // ---- abilities ------------------------------------------------------------------------
        public bool Unlocked(int i) => Game.I.Has(Upgrade.Abilities[i]);
        public float Cool(int i) => Mathf.Max(0, ready[i] - Time.time);
        public void Ability(int i)
        {
            if (!Unlocked(i))
            {
                Say("Buy this at the MOO-VE UP machine first.");
                Sfx.Play("nope", .5f);
                return;
            }
            if (Time.time < ready[i])
            {
                Sfx.Play("nope", .4f);
                return;
            }
            if (Count == 0)
            {
                Say("Hold a coo first, so I know which kind!");
                Sfx.Play("nope", .4f);
                return;
            }
            bool ok = i == 0 ? Spot() : i == 1 ? Gather() : Sense();
            if (!ok) return;
            ready[i] = Time.time + Game.I.Cooldown(i);
            activeUntil[i] = Time.time + Upgrade.Duration[i];
            Hud.I?.Dirty();
        }
        HashSet<TypeData> HeldTypes()
        {
            var s = new HashSet<TypeData>();
            foreach (var g in Groups)
                if (g.Type != null && !g.First.Special)
                    s.Add(g.Type);
            return s;
        }
        bool Spot()
        {
            var want = HeldTypes();
            spotted.Clear();
            foreach (var c in Herd.I.Loose)
                if (c && want.Contains(c.type) && !c.Special)
                    spotted.Add(c);
            if (spotted.Count == 0)
            {
                Say("There are no more loose coos like those!");
                return false;
            }
            Sfx.Play("spot", .7f);
            foreach (var c in spotted)
                if (c.rb)
                {
                    c.rb.WakeUp();
                    c.rb.linearVelocity = Vector3.up * Random.Range(3.2f, 4.4f) + Random.insideUnitSphere * .6f;
                    c.rb.angularVelocity = Random.insideUnitSphere * 3;
                }
            return true;
        }
        void UpdateSpot()
        {
            if (spotted.Count == 0) return;
            if (Time.time > activeUntil[0])
            {
                foreach (var c in spotted)
                    if (c) c.Flash(Color.clear);
                spotted.Clear();
                return;
            }
            float k = .55f + Mathf.Sin(Time.time * 6) * .35f;
            for (int i = spotted.Count - 1; i >= 0; i--)
            {
                var c = spotted[i];
                if (!c || c.state != Coo.St.Loose)
                {
                    if (c) c.Flash(Color.clear);
                    spotted.RemoveAt(i);
                    continue;
                }
                c.Flash(new Color(1, .85f, .35f, k));
            }
        }
        bool Gather()
        {
            var g = Current;
            if (g == null || g.First.Special) return false;
            int room = Game.I.Carry - Count;
            if (room <= 0)
            {
                Say("Your arms are full!");
                return false;
            }
            var list = new List<Coo>();
            foreach (var c in Herd.I.Loose)
                if (c && c.type == g.Type && !c.Special)
                    list.Add(c);
            if (list.Count == 0)
            {
                Say("There are no more loose coos like that one!");
                return false;
            }
            var me = transform.position;
            list.Sort((a, b) => (a.transform.position - me).sqrMagnitude.CompareTo((b.transform.position - me).sqrMagnitude));
            Sfx.Play("whistle", .8f);
            int n = Mathf.Min(room, list.Count);
            for (int i = 0; i < n; i++) StartCoroutine(Come(list[i], i * .07f));
            return true;
        }
        IEnumerator Come(Coo c, float delay)
        {
            Herd.I.Settle(c);
            c.state = Coo.St.Flying;
            Count++; // reserve the room now so a click can't overfill
            yield return new WaitForSeconds(delay);
            var from = c.transform.position;
            var r0 = c.transform.rotation;
            float d = Vector3.Distance(from, view.position);
            float dur = Mathf.Clamp(d * .06f, .35f, 1.2f);
            for (float t = 0; t < 1; t += Time.deltaTime / dur)
            {
                var to = view.position;
                float e = t * t * (3 - 2 * t);
                c.transform.SetPositionAndRotation(Vector3.Lerp(from, to, e) + Vector3.up * Mathf.Sin(t * Mathf.PI) * Mathf.Min(d * .25f, 3),
                                                   Quaternion.Slerp(r0, view.rotation, e));
                c.transform.localScale = Vector3.one * Herd.ScaleOf(c.type) * Mathf.Lerp(1, .5f, e * e);
                yield return null;
            }
            Count--;
            c.transform.localScale = Vector3.one * Herd.ScaleOf(c.type);
            c.state = Coo.St.Held;
            c.gameObject.SetActive(false);
            Add(c);
            Sfx.Play("pick", .45f, null, 1.1f + Random.Range(0, .2f));
        }
        bool Sense()
        {
            var want = HeldTypes();
            int n = 0;
            foreach (var t in want)
                if (Slot.ByType.TryGetValue(t, out var s) && !s.Full)
                {
                    s.Sense(Upgrade.Duration[2]);
                    Fx.Beam(s.Beacon, Upgrade.Duration[2]);
                    n++;
                }
            if (n == 0)
            {
                Say("Those don't go on a shelf.");
                return false;
            }
            Sfx.Play("sense", .7f);
            return true;
        }

        // ---- the coo in your hands ---------------------------------------------------------------
        void ShowHeld()
        {
            Coo want = HeldPipes ? null : Current?.First;
            if (shown == null || !want || !shown.Same(want))
            {
                if (shown) Destroy(shown.gameObject);
                shown = null;
                if (want)
                {
                    shown = Herd.I.Make(want.type, view.position, view.rotation, false, want.legend, want.weeYou);
                    shown.transform.SetParent(view, false);
                    shown.transform.localPosition = Vector3.zero;
                    shown.transform.localRotation = Quaternion.Euler(0, 200, 0);
                    shown.transform.localScale = Vector3.one * Herd.Scale * .5f * (want.type != null && want.type.id == "BigRedBull" ? .3f : 1);
                    foreach (var t in shown.GetComponentsInChildren<Transform>(true)) t.gameObject.layer = Layers.Held;
                    foreach (var r in shown.GetComponentsInChildren<Renderer>(true)) r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                    swing = Mathf.Max(swing, .5f);
                }
            }
            swing = Mathf.MoveTowards(swing, 0, Time.deltaTime * 4);
            viewBob += Time.deltaTime * (1 + Player.I.Velocity.magnitude * .8f);
            view.localPosition = new Vector3(.2f, -.24f - swing * .1f + Mathf.Sin(viewBob * 2) * .005f, .6f + swing * .08f);
            view.localRotation = Quaternion.Euler(-swing * 25, Mathf.Sin(viewBob) * 3, 0);
        }

        // ---- save -------------------------------------------------------------------------------
        public List<string> Pack()
        {
            var l = new List<string>();
            foreach (var g in Groups)
                foreach (var c in g.coos)
                    l.Add(KeyOf(c));
            return l;
        }
        public void Restore(List<string> keys)
        {
            if (keys == null) return;
            foreach (var k in keys)
            {
                Coo c;
                if (k.StartsWith("legend:")) c = Herd.I.Make(null, view.position, Quaternion.identity, false, int.Parse(k.Substring(7)));
                else if (k == "weeyou") c = Herd.I.Make(null, view.position, Quaternion.identity, false, -1, true);
                else
                {
                    var t = Catalogue.Find(k);
                    if (t == null) continue;
                    c = Herd.I.Make(t, view.position, Quaternion.identity, false);
                }
                c.state = Coo.St.Held;
                c.gameObject.SetActive(false);
                Add(c);
            }
        }
        /// <summary>Hand a coo straight to the player, e.g. one that hatched or a prize.</summary>
        public void Give(Coo c)
        {
            if (Full)
            {
                Herd.I.Free(c, transform.position + transform.forward + Vector3.up, Quaternion.identity, Vector3.up * 2);
                return;
            }
            Pick(c, true);
        }
        public Group Find(System.Predicate<Coo> f) => Groups.Find(g => f(g.First));
    }
}
