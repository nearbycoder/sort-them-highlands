using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Highlands
{
    /// <summary>The category board over a run of shelving. It goes gold when every shelf under it is full.</summary>
    public class Sign : MonoBehaviour
    {
        public string cat;
        public Renderer face;
        public static readonly Dictionary<string, Sign> ByCat = new Dictionary<string, Sign>();
        static MaterialPropertyBlock mpb;
        void Awake() => ByCat[cat] = this;
        public void Golden()
        {
            if (!face) return;
            mpb ??= new MaterialPropertyBlock();
            face.GetPropertyBlock(mpb);
            mpb.SetColor("_Tint", new Color(1.3f, 1.05f, .55f));
            face.SetPropertyBlock(mpb);
        }
    }
}
