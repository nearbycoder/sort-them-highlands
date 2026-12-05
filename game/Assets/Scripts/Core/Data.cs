using System;
using System.Collections.Generic;
using UnityEngine;

namespace Highlands
{
    [Serializable]
    public class TypeData
    {
        public string id, name, fur;
        public int count, price = 1;
        [NonSerialized] public int index;      // position in Catalogue.Types
        [NonSerialized] public CatData cat;
        public string Key => cat.id + "/" + id;
        public bool Tower => cat.id == "tower";
    }

    [Serializable]
    public class CatData
    {
        public string id, name, folder;
        public TypeData[] types;
        [NonSerialized] public int index;
        public int Total { get { int n = 0; foreach (var t in types) n += t.count; return n; } }
    }

    [Serializable]
    class CatFile
    {
        public CatData[] categories;
    }

    /// <summary>Every wee coo type, read from Resources/Data/coos.json (written by blender/catalogue.py).</summary>
    public static class Catalogue
    {
        public static CatData[] Cats;
        public static TypeData[] Types;
        public static int Total;
        static readonly Dictionary<string, TypeData> byKey = new Dictionary<string, TypeData>();

        public static void Load()
        {
            if (Cats != null) return;
            var f = JsonUtility.FromJson<CatFile>(Resources.Load<TextAsset>("Data/coos").text);
            Cats = f.categories;
            var all = new List<TypeData>();
            Total = 0;
            for (int c = 0; c < Cats.Length; c++)
            {
                Cats[c].index = c;
                if (string.IsNullOrEmpty(Cats[c].folder)) Cats[c].folder = Cats[c].name.Replace(" ", "").Replace("&", "");
                foreach (var t in Cats[c].types)
                {
                    t.cat = Cats[c];
                    t.index = all.Count;
                    all.Add(t);
                    byKey[t.Key] = t;
                    Total += t.count;
                }
            }
            Types = all.ToArray();
        }
        public static TypeData Find(string key) => byKey.TryGetValue(key, out var t) ? t : null;

        static readonly Dictionary<int, Texture2D> icons = new Dictionary<int, Texture2D>();
        public static Texture2D Icon(TypeData t)
        {
            if (t == null) return null;
            if (!icons.TryGetValue(t.index, out var i)) icons[t.index] = i = Resources.Load<Texture2D>("CooIcons/" + t.cat.folder + "/" + t.id);
            return i;
        }
    }

    /// <summary>The five one-of-a-kind coos for the Hall of Hooves. They hide in the heap and never go on a shelf.</summary>
    public static class Legends
    {
        public static readonly string[] Ids = { "GoldenCoo", "CrystalCoo", "BronzeBull", "MoonbeamCoo", "GrannysCoo" };
        public static readonly string[] Names = { "The Golden Coo", "The Crystal Coo", "Old Bronze", "Moonbeam", "Granny's Knitted Coo" };
        public static readonly string[] Lore =
        {
            "Cast from the first coin the shop ever took.",
            "Clear as a loch on a still morning.",
            "Stood guard at the door for sixty years.",
            "Only comes out when the lamps are low.",
            "Granny knitted this one. It is the most precious thing in the building.",
        };
        public static int IndexOf(string id) => Array.IndexOf(Ids, id);
    }
}
