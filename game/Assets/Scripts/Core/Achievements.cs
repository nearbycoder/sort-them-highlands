namespace Highlands
{
    public class Ach
    {
        public string id, name, desc, icon;
        public static readonly Ach[] All =
        {
            new Ach { id = "first", name = "Wee Beginnings", desc = "Put your first coo on its shelf.", icon = "ach_first" },
            new Ach { id = "shelf", name = "A Full Shelf", desc = "Fill a shelf with every coo of one kind.", icon = "ach_shelf" },
            new Ach { id = "category", name = "Category Champion", desc = "Finish a whole category.", icon = "ach_category" },
            new Ach { id = "tower", name = "Tartan Tower", desc = "Stack every tier of the Tartan Tower.", icon = "ach_tower" },
            new Ach { id = "bells", name = "Ding Dong", desc = "Find all ten golden bells.", icon = "ach_bells" },
            new Ach { id = "fame", name = "Hall of Hooves", desc = "Put all five legendary coos on their plinths.", icon = "ach_fame" },
            new Ach { id = "bagpipe", name = "Bagpiped!", desc = "Get caught in a bagpipe blast.", icon = "ach_bagpipe" },
            new Ach { id = "oatcake", name = "Tea Break", desc = "Enjoy a Highland Oatcake at the treat counter.", icon = "hamish_happy" },
            new Ach { id = "thrifty", name = "Canny Crofter", desc = "Sort 300 coos before buying arms, throw or reach upgrades.", icon = "ach_thrifty" },
            new Ach { id = "speed", name = "Quick Hooves", desc = "Sort 25 coos inside a minute.", icon = "ach_speed" },
            new Ach { id = "thrower", name = "Highland Fling", desc = "Throw a coo onto its shelf from more than 10 metres away.", icon = "ach_thrower" },
            new Ach { id = "all", name = "Crofter of the Month", desc = "Sort every single coo.", icon = "ach_all" },
        };
        public static Ach Find(string id) => System.Array.Find(All, a => a.id == id);
    }
}
