using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;

namespace Highlands
{
    [Serializable]
    public class SaveData
    {
        public int version = 1;
        public int money;
        public int[] up = new int[Upgrade.All.Length];
        public string[] keys;           // type keys in the order of shelved[], so a changed catalogue still loads
        public int[] shelved;
        public bool[] bells = new bool[Game.Bells];
        public bool[] legends = new bool[Legends.Ids.Length];       // on their plinth
        public List<string> ach = new List<string>();
        public float time;
        public int thrown, piped, totalSorted, spent;
        public float[] cd = { 1, 1, 1 };   // saved ability cooldown multipliers
        public int carryBonus;
        public bool weeYou, weeYouPlaced, ended, started;
        public int tut, tutSorted;     // tutorial lesson (99 = finished) and how many coos it has led you to
        public float[] loose;          // packed: type index, x, y, z, qx, qy, qz, qw
        public List<string> held = new List<string>();
        public float px, py, pz, yaw;
        public int track;
    }

    /// <summary>Money, upgrades, progress and the save file. Everything else asks this.</summary>
    [DefaultExecutionOrder(-100)]
    public class Game : MonoBehaviour
    {
        public static Game I;
        public const int Bells = 10;
        public SaveData S = new SaveData();
        public event Action Changed;
        public event Action<TypeData> TypeDone;
        public event Action<CatData> CatDone;
        public event Action<string> Unlocked;
        public static bool Paused, InMenu;
        public static bool Testing;

        public int[] Shelved;        // by type index
        public int SortedTotal, TypesDone, CatsDone, ShelfTypes, ShelfTotal;
        readonly Queue<float> recent = new Queue<float>();

        public static string SavePath => Path.Combine(Application.persistentDataPath, Testing ? "test.json" : "save.json");

        void Awake()
        {
            I = this;
            if (Web) autosave = 15;
            Layers.Setup();
            Catalogue.Load();
            Shelved = new int[Catalogue.Types.Length];
            foreach (var t in Catalogue.Types)
            {
                ShelfTypes++;
                ShelfTotal += t.count;
            }
            gameObject.AddComponent<Pace>();
            Settings.Load();
        }

        public int Level(Upgrade u) => S.up[Array.IndexOf(Upgrade.All, u)];
        public float Value(Upgrade u) => u.value[Level(u)];
        public bool Has(Upgrade u) => Level(u) > 0;
        public int Carry => (int)Value(Upgrade.Arms) + S.carryBonus;
        public float Cooldown(int i) => Upgrade.Cooldown[i] * S.cd[i];

        public bool Buy(Upgrade u)
        {
            int l = Level(u);
            if (l >= u.Max || S.money < u.cost[l]) return false;
            Spend(u.cost[l]);
            S.up[Array.IndexOf(Upgrade.All, u)]++;
            Sfx.Play("buy");
            Changed?.Invoke();
            Save();
            return true;
        }
        public bool HasOatcake => S.ach.Contains("oatcake");

        public bool BuyOatcake()
        {
            if (HasOatcake || S.money < TreatCounter.Price) return false;
            S.carryBonus += TreatCounter.ExtraCarry;
            Achieve("oatcake");
            Spend(TreatCounter.Price);
            Save();
            Sfx.Play("buy");
            return true;
        }

        public void Earn(int n)
        {
            S.money += n;
            Changed?.Invoke();
        }
        public void Spend(int n)
        {
            S.money -= n;
            S.spent += n;
            Changed?.Invoke();
        }

        /// <summary>A coo reached its proper place.</summary>
        public void Sorted(TypeData t)
        {
            Shelved[t.index]++;
            SortedTotal++;
            S.totalSorted++;
            Earn(t.price);
            float now = Time.time;
            recent.Enqueue(now);
            while (recent.Count > 0 && now - recent.Peek() > 60) recent.Dequeue();
            if (recent.Count >= 25) Achieve("speed");
            if (SortedTotal >= 1) Achieve("first");
            if (S.up[0] == 0 && S.up[1] == 0 && S.up[2] == 0 && SortedTotal >= 300) Achieve("thrifty");
            if (Shelved[t.index] == t.count)
            {
                TypesDone++;
                Earn(5);
                Achieve("shelf");
                TypeDone?.Invoke(t);
                bool all = true;
                foreach (var o in t.cat.types)
                    if (Shelved[o.index] < o.count) all = false;
                if (all)
                {
                    CatsDone++;
                    Earn(25);
                    if (t.Tower) Achieve("tower");
                    else Achieve("category");
                    CatDone?.Invoke(t.cat);
                }
                if (Everything) Achieve("all");
            }
            Changed?.Invoke();
        }
        public bool Everything => SortedTotal >= ShelfTotal;
        public bool Done(TypeData t) => Shelved[t.index] >= t.count;
        public bool Done(CatData c)
        {
            foreach (var t in c.types)
                if (!Done(t)) return false;
            return true;
        }
        public int BellsFound
        {
            get {
                int n = 0;
                foreach (var b in S.bells)
                    if (b) n++;
                return n;
            }
        }
        public int LegendsPlaced
        {
            get {
                int n = 0;
                foreach (var b in S.legends)
                    if (b) n++;
                return n;
            }
        }
        public void Bell(int i)
        {
            if (S.bells[i]) return;
            S.bells[i] = true;
            if (BellsFound == Bells) Achieve("bells");
            Changed?.Invoke();
            Save();
        }
        public void Legend(int i)
        {
            S.legends[i] = true;
            if (LegendsPlaced == Legends.Ids.Length) Achieve("fame");
            Changed?.Invoke();
            Save();
        }
        public void Achieve(string id)
        {
            if (S.ach.Contains(id)) return;
            S.ach.Add(id);
            Unlocked?.Invoke(id);
        }
        public void Poke() => Changed?.Invoke();

        void Update()
        {
            if (!Paused && S.started) S.time += Time.unscaledDeltaTime;
            autosave -= Time.unscaledDeltaTime;
            if (autosave < 0 && S.started && !Paused)
            {
                // a browser tab can close without a word, so the web version saves every 15 seconds and says so once a minute
                autosave = Web ? 15 : 60;
                Save(Web && ++quietSaves % 4 != 0);
            }
        }
        float autosave = 60;
        int quietSaves;
        /// <summary>The browser version. Its save lives in the browser's storage for this page.</summary>
        public static bool Web => Application.platform == RuntimePlatform.WebGLPlayer;
        void OnApplicationQuit()
        {
            if (S.started && !Testing) Save();
        }
        /// <summary>Phones and browsers can stop the game without quitting it, so save as soon as it goes to the background.</summary>
        void OnApplicationPause(bool away)
        {
            if (away && (Web || Application.isMobilePlatform)) SaveNow();   // a phone may close a game in the background without warning
        }
        void OnApplicationFocus(bool here)
        {
            if (!here && (Web || Application.isMobilePlatform)) SaveNow();
        }
        /// <summary>A quiet save, if a game is going. The web page calls this when the tab is hidden or closed.</summary>
        public void SaveNow()
        {
            if (S.started && !Testing && Flow.I && Flow.I.Playing) Save(true);
        }

        // ---- save ------------------------------------------------------------------------
        public static bool HasSave => File.Exists(SavePath);
        public event Action Saving;
        public void Save() => Save(false);
        public void Save(bool quiet)
        {
            if (Testing && !Application.isEditor && SavePath.EndsWith("save.json")) return;
            Saving?.Invoke();
            S.keys = new string[Catalogue.Types.Length];
            S.shelved = new int[Catalogue.Types.Length];
            for (int i = 0; i < Catalogue.Types.Length; i++)
            {
                S.keys[i] = Catalogue.Types[i].Key;
                S.shelved[i] = Shelved[i];
            }
            string tmp = SavePath + ".tmp";
            File.WriteAllText(tmp, JsonUtility.ToJson(S));
            if (File.Exists(SavePath)) File.Delete(SavePath);
            File.Move(tmp, SavePath);
            if (!quiet) Hud.I?.Saved();
        }
        /// <summary>Reads the save into S and the shelf counts. The world places the coos from it afterwards.</summary>
        public bool Load()
        {
            if (!HasSave) return false;
            try
            {
                S = JsonUtility.FromJson<SaveData>(File.ReadAllText(SavePath));
            }
            catch (Exception e)
            {
                Debug.LogWarning("HIGHLANDS bad save " + e.Message);
                S = new SaveData();
                return false;
            }
            if (S.up == null || S.up.Length != Upgrade.All.Length) Array.Resize(ref S.up, Upgrade.All.Length);
            if (S.bells == null || S.bells.Length != Bells) S.bells = new bool[Bells];
            if (S.legends == null || S.legends.Length != Legends.Ids.Length) S.legends = new bool[Legends.Ids.Length];
            if (S.cd == null || S.cd.Length != 3) S.cd = new float[] { 1, 1, 1 };
            Array.Clear(Shelved, 0, Shelved.Length);
            SortedTotal = TypesDone = CatsDone = 0;
            if (S.keys != null)
                for (int i = 0; i < S.keys.Length; i++)
                {
                    var t = Catalogue.Find(S.keys[i]);
                    if (t == null) continue;
                    Shelved[t.index] = Mathf.Min(S.shelved[i], t.count);
                    SortedTotal += Shelved[t.index];
                    if (Shelved[t.index] >= t.count) TypesDone++;
                }
            foreach (var c in Catalogue.Cats)
                if (Done(c)) CatsDone++;
            return true;
        }
        public void Wipe()
        {
            if (File.Exists(SavePath)) File.Delete(SavePath);
            S = new SaveData();
            Array.Clear(Shelved, 0, Shelved.Length);
            SortedTotal = TypesDone = CatsDone = 0;
        }
    }
}
