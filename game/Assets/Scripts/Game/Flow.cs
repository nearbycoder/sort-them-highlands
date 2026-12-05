using System.Collections;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace Highlands
{
    /// <summary>From the title screen into the shop and back; new games, continuing, saving on the way out.</summary>
    public class Flow : MonoBehaviour
    {
        public static Flow I;
        public static bool Fresh;           // set before reloading the scene for a new game
        public static bool SkipTitle;
        public bool Playing { get; private set; }
        public Transform titleCam;
        float orbit;

        void Awake() => I = this;
        IEnumerator Start()
        {
            var g = Game.I;
            bool load = !Fresh && Game.HasSave && g.Load();
            if (!load) g.S = new SaveData();
            Fresh = false;
            Player.I.Frozen = true;
            Hud.I.Fade(1);
            yield return Herd.I.Begin(load);
            Shop.I.Refresh();
            if (load)
            {
                Player.I.Teleport(new Vector3(g.S.px, g.S.py, g.S.pz), g.S.yaw);
                Sfx.SetTrack(g.S.track);
            }
            else
            {
                Player.I.Teleport(Shop.I.spawn.position, Shop.I.spawn.eulerAngles.y);
                Sfx.SetTrack(0);
            }
            for (float t = 1; t > 0; t -= Time.unscaledDeltaTime * 1.5f)
            {
                Hud.I.Fade(t);
                yield return null;
            }
            Hud.I.Fade(0);
            if (SkipTitle || Game.Testing) Play();
            else Menus.I.Title();
        }

        public void Play()
        {
            Playing = true;
            Menus.I.Close();
            Player.I.Frozen = false;
            var g = Game.I;
            if (!g.S.started)
            {
                g.S.started = true;
                welcome = StartCoroutine(Welcome());
            }
            else Tutorial.I?.Resume();
        }
        Coroutine welcome;
        public void StopWelcome()
        {
            if (welcome != null) StopCoroutine(welcome);
            welcome = null;
        }
        IEnumerator Welcome()
        {
            yield return new WaitForSeconds(1);
            Hud.I.Speech("Hamish", "Morning! The lorry's tipped three thousand wee coos all over my shop floor. Every one has its own shelf. Can you sort them out for me?", 8);
            // the tutorial card waits for him to finish, then takes over
            Tutorial.I?.Begin();
            if (Tutorial.I && Tutorial.I.Active) yield break;
            yield return new WaitForSeconds(8.5f);
            Hud.I.Hints("[LMB] Pick up | [LMB] Shelve | [RMB] Throw | [TAB] Upgrades", 14);
        }

        /// <summary>The title screen's slow drift round the shop.</summary>
        void LateUpdate()
        {
            if (Playing || !titleCam || !Menus.I || !Menus.I.OnTitle) return;
            orbit += Time.unscaledDeltaTime * 2.2f;
            var cam = Player.I.cam.transform;
            var c = titleCam.position;
            float a = orbit * Mathf.Deg2Rad;
            cam.position = c + new Vector3(Mathf.Sin(a) * 9, 3.6f + Mathf.Sin(a * .7f) * .4f, Mathf.Cos(a) * 6);
            cam.LookAt(c + Vector3.up * 1.2f);
        }
        public void ToPlayerView()
        {
            var cam = Player.I.cam.transform;
            cam.localPosition = Vector3.up * 1.62f;
            cam.localRotation = Quaternion.identity;
        }

        public void Snapshot()
        {
            var g = Game.I;
            var p = Player.I.transform.position;
            g.S.px = p.x;
            g.S.py = p.y + .05f;
            g.S.pz = p.z;
            g.S.yaw = Player.I.yaw;
            g.S.held = Hands.I.Pack();
            g.S.keys = new string[Catalogue.Types.Length];
            for (int i = 0; i < Catalogue.Types.Length; i++) g.S.keys[i] = Catalogue.Types[i].Key;
            g.S.loose = Herd.I.Pack(g.S.keys);
        }
        void OnEnable() => StartCoroutine(Hook());
        IEnumerator Hook()
        {
            yield return null;
            Game.I.Saving += () =>
                             {
                                 if (Playing && Herd.I.Ready) Snapshot();
                             };
        }

        public void NewGame()
        {
            Game.I.Wipe();
            Fresh = true;
            SkipTitle = true;
            Reload();
        }
        public void Reload()
        {
            Slot.All.Clear();
            Slot.ByType.Clear();
            Sign.ByCat.Clear();
            Time.timeScale = 1;
            Game.Paused = Game.InMenu = false;
            SceneManager.LoadScene(SceneManager.GetActiveScene().buildIndex);
        }
        public void ToTitle()
        {
            if (Playing) Game.I.Save();
            SkipTitle = false;
            Reload();
        }
    }
}
