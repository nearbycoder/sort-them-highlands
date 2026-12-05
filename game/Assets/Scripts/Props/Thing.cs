using UnityEngine;

namespace Highlands
{
    /// <summary>Anything in the shop you can walk up to and use with [E] (or click, if <see cref="Clicks"/>).</summary>
    public abstract class Thing : MonoBehaviour
    {
        /// <summary>What the prompt under the crosshair says; null hides it.</summary>
        public abstract string Prompt { get; }
        public abstract void Use();
        public virtual bool Clicks => false;
        public virtual float Reach => 3.2f;
    }
}
