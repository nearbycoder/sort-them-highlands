using System.Collections;
using UnityEngine;

namespace Highlands
{
    /// <summary>MOO-VE UP: the upgrade arcade.</summary>
    public class UpgradeMachine : Thing
    {
        public override string Prompt => "[E] MOO-VE UP";
        public override void Use() => Menus.I.Upgrades();
        public override float Reach => 3.6f;
    }
}
