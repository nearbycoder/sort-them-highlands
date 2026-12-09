namespace Highlands
{
    public class TreatCounter : Thing
    {
        public const string Item = "Highland Oatcake";
        public const int Price = 100;
        public const int ExtraCarry = 2;

        public override string Prompt => "[E] Browse oatcakes";
        public override float Reach => 3.4f;
        public override void Use() => Menus.I.Oatcakes();
    }
}
