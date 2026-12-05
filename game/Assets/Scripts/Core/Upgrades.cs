namespace Highlands
{
    /// <summary>What the MOO-VE UP machine sells. Each level has a price; the value table is what the level gives.</summary>
    public class Upgrade
    {
        public string id, name, desc, icon;
        public int[] cost;
        public float[] value;
        public bool ability;
        public int Max => cost.Length;
        public static readonly Upgrade Arms = new Upgrade { id = "arms", name = "Bigger Arms", icon = "up_arms", desc = "Carry more coos at once.",
                                                            cost = new[] { 20, 40, 70, 110, 160, 230, 320 }, value = new float[] { 5, 6, 7, 8, 10, 12, 15, 20 } };
        public static readonly Upgrade Throw = new Upgrade { id = "throw", name = "Stronger Throw", icon = "up_throw", desc = "Lob coos further.",
                                                             cost = new[] { 15, 50, 110 }, value = new float[] { 7, 10, 13.5f, 17 } };
        public static readonly Upgrade Reach = new Upgrade { id = "reach", name = "Longer Reach", icon = "up_reach", desc = "Grab and shelve from further away.",
                                                             cost = new[] { 15, 50, 110 }, value = new float[] { 2.6f, 3.4f, 4.3f, 5.2f } };
        public static readonly Upgrade Sprint = new Upgrade { id = "sprint", name = "Wellies of Speed", icon = "up_sprint", desc = "Hold [SHIFT] to run.",
                                                              cost = new[] { 50 }, value = new float[] { 0, 1 } };
        public static readonly Upgrade Crouch = new Upgrade { id = "crouch", name = "Crouch", icon = "up_crouch", desc = "Hold [CROUCH] to read the bottom shelves.",
                                                              cost = new[] { 20 }, value = new float[] { 0, 1 } };
        public static readonly Upgrade AutoShelf = new Upgrade { id = "autoshelf", name = "Homing Hooves", icon = "up_autoshelf",
                                                                 desc = "A coo thrown at its own shelf hops into place.", cost = new[] { 150 }, value = new float[] { 0, 1 } };
        public static readonly Upgrade Find = new Upgrade { id = "find", name = "Spot the Coo", icon = "up_find", ability = true,
                                                            desc = "Ability: every loose coo like the ones you're holding floats up and glows.",
                                                            cost = new[] { 120 }, value = new float[] { 0, 1 } };
        public static readonly Upgrade Gather = new Upgrade { id = "gather", name = "Come Bye!", icon = "up_gather", ability = true,
                                                              desc = "Ability: whistle, and coos like the one in your hand trot into your arms.",
                                                              cost = new[] { 200 }, value = new float[] { 0, 1 } };
        public static readonly Upgrade Sense = new Upgrade { id = "sense", name = "Shelf Sense", icon = "up_shelfsense", ability = true,
                                                             desc = "Ability: the shelves for the coos you're holding light up.",
                                                             cost = new[] { 60 }, value = new float[] { 0, 1 } };
        public static readonly Upgrade[] All = { Arms, Throw, Reach, Sprint, Crouch, AutoShelf, Find, Gather, Sense };
        /// <summary>The three abilities in hotbar order, with their base cooldown and how long they last.</summary>
        public static readonly Upgrade[] Abilities = { Find, Gather, Sense };
        public static readonly float[] Cooldown = { 50, 75, 40 };
        public static readonly float[] Duration = { 14, 0, 22 };

        /// <summary>The price of the cheapest upgrade you could buy next (0 once everything's bought).</summary>
        public static int Cheapest(Game g)
        {
            int best = int.MaxValue;
            foreach (var u in All)
            {
                int l = g.Level(u);
                if (l < u.Max) best = System.Math.Min(best, u.cost[l]);
            }
            return best == int.MaxValue ? 0 : best;
        }
    }
}
