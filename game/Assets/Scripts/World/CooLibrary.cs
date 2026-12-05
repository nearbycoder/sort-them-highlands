using System.Collections.Generic;
using UnityEngine;

namespace Highlands
{
    /// <summary>Every coo model, filled in by the editor build. Lives in Resources so the game can find it.</summary>
    public class CooLibrary : ScriptableObject
    {
        public string[] keys;
        public GameObject[] models;
        public Vector3[] sizes, centres;
        public GameObject[] legends;
        public GameObject weeYou, hamish, bagpipes, bell, coin;
        public Material glow, beam, labelGold;
        /// <summary>Each model folded into one mesh for one material (Editor/CooMerge.cs), by the same index; null where there isn't one.</summary>
        public Mesh[] lod0, lod1;
        public Material cooMaterial;

        Dictionary<string, int> at;
        public int Find(string key)
        {
            if (at == null)
            {
                at = new Dictionary<string, int>();
                for (int i = 0; i < keys.Length; i++) at[keys[i]] = i;
            }
            return at.TryGetValue(key, out int r) ? r : -1;
        }
        static CooLibrary lib;
        public static CooLibrary I => lib ? lib : lib = Resources.Load<CooLibrary>("CooLibrary");
    }

    public static class Layers
    {
        public const int Default = 0, Coo = 8, Slot = 9, Interact = 10, Held = 11, Player = 12, Shelved = 13;
        public const int AimMask = 1 << Default | 1 << Coo | 1 << Slot | 1 << Interact;
        public const int Solid = 1 << Default;
        public static void Setup()
        {
            for (int i = 0; i < 32; i++)
            {
                Physics.IgnoreLayerCollision(Held, i, true);
                Physics.IgnoreLayerCollision(Shelved, i, true);
                Physics.IgnoreLayerCollision(Slot, i, i != Coo);
            }
            Physics.IgnoreLayerCollision(Player, Coo, true);
        }
    }
}
