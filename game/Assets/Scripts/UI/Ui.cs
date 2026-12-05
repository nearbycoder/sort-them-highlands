using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace Highlands
{
    /// <summary>Small helpers for building UI Toolkit trees in code.</summary>
    public static class Ui
    {
        static readonly Dictionary<string, Texture2D> icons = new Dictionary<string, Texture2D>();
        public static Texture2D Tex(string n)
        {
            if (!icons.TryGetValue(n, out var t)) icons[n] = t = Resources.Load<Texture2D>("Icons/" + n);
            return t;
        }
        public static VisualElement El(this VisualElement p, string cls = null, string name = null)
        {
            var e = new VisualElement { name = name, pickingMode = PickingMode.Ignore };
            Classes(e, cls);
            p.Add(e);
            return e;
        }
        static void Classes(VisualElement e, string cls)
        {
            if (cls == null) return;
            foreach (var c in cls.Split(' '))
                if (c.Length > 0) e.AddToClassList(c);
        }
        public static Label Text(this VisualElement p, string t, string cls = null, string name = null)
        {
            var e = new Label(t) { name = name, pickingMode = PickingMode.Ignore, enableRichText = true };
            Classes(e, cls);
            p.Add(e);
            return e;
        }
        public static VisualElement Icon(this VisualElement p, string n, string cls = "icon")
        {
            var e = p.El(cls);
            e.style.backgroundImage = Tex(n);
            return e;
        }
        public static VisualElement Pic(this VisualElement p, Texture2D t, string cls = "icon")
        {
            var e = p.El(cls);
            e.style.backgroundImage = t;
            return e;
        }
        public static Label Button(this VisualElement p, string t, string cls, System.Action click)
        {
            var b = p.Text(t, ("btn " + cls).Trim());
            b.Click(click);
            return b;
        }
        public static void Click(this VisualElement e, System.Action click)
        {
            e.pickingMode = PickingMode.Position;
            e.AddToClassList("nav");
            e.focusable = false;   // the menus keep their own highlight (class "pf"); see Menus.Point
            e.userData = (System.Action)(() =>
                                         {
                                             Sfx.Play("click", .5f);
                                             click();
                                         });
            e.RegisterCallback<ClickEvent>(_ => ((System.Action)e.userData)());
            e.RegisterCallback<PointerEnterEvent>(_ =>
                                                  {
                                                      Sfx.Play("hover", .2f);
                                                      Menus.I?.Point(e);
                                                  });
        }
        public static void Show(this VisualElement e, bool on) => e.EnableInClassList("hide", !on);

        // ---- key glyphs -------------------------------------------------------------------------------
        // keyboard and mouse, controller, and the on-screen touch buttons (which are drawn by art/touch_art.py)
        static readonly Dictionary<string, (string kb, string pad, string touch)> glyphs = new Dictionary<string, (string, string, string)>
        {
            ["LMB"] = ("k_lmb", "p_rt", "t_tap"), ["RMB"] = ("k_rmb", "p_lt", "t_throw"), ["SCROLL"] = ("k_scroll", "p_rb", "t_swap"),
            ["E"] = ("k_e", "p_x", "t_tap"), ["Q"] = ("k_q", "p_b", "t_drop"), ["SHIFT"] = ("k_shift", "p_l3", "t_run"),
            ["CROUCH"] = ("k_ctrl", "p_r3", "t_crouch"), ["SPACE"] = ("k_space", "p_a", "t_jump"), ["ESC"] = ("k_esc", "p_menu", "t_pause"),
            ["TAB"] = ("k_tab", "p_view", "t_upgrade"), ["1"] = ("k_1", "p_left", "t_tap"), ["2"] = ("k_2", "p_up", "t_tap"), ["3"] = ("k_3", "p_right", "t_tap"),
            ["GRAB"] = ("k_lmb", "p_rt", "t_grab"),
        };
        static readonly Dictionary<string, Texture2D> keyTex = new Dictionary<string, Texture2D>();
        public static Texture2D Glyph(string token)
        {
            if (!glyphs.TryGetValue(token, out var g)) return null;
            return Key(In.Touch ? g.touch : In.Pad ? g.pad : g.kb);
        }
        public static Texture2D Key(string n)
        {
            if (!keyTex.TryGetValue(n, out var t)) keyTex[n] = t = Resources.Load<Texture2D>("Keys/" + n);
            return t;
        }
        /// <summary>A key glyph image, sized to the given height.</summary>
        public static VisualElement Key(this VisualElement p, string token, float h = 38)
        {
            var e = p.El("glyph");
            var t = Glyph(token);
            e.style.backgroundImage = t;
            e.style.height = h;
            e.style.width = t ? h * t.width / t.height : h;
            return e;
        }
        static readonly System.Text.RegularExpressions.Regex tok = new System.Text.RegularExpressions.Regex(@"\[([A-Z0-9]+)\]");
        /// <summary>Fills a row with text and key glyphs: "[LMB] Pick up" becomes a mouse picture and the words.</summary>
        public static void Keys(this VisualElement row, string s, float h = 38, string textCls = "kt")
        {
            row.Clear();
            if (string.IsNullOrEmpty(s)) return;
            int at = 0;
            foreach (System.Text.RegularExpressions.Match m in tok.Matches(s))
            {
                if (!glyphs.ContainsKey(m.Groups[1].Value)) continue;
                string before = s.Substring(at, m.Index - at).Trim();
                if (before.Length > 0) row.Text(before, textCls);
                row.Key(m.Groups[1].Value, h);
                at = m.Index + m.Length;
            }
            string rest = s.Substring(at).Trim();
            if (rest.Length > 0) row.Text(rest, textCls);
        }
        public static string Money(int m) => "$" + m.ToString("N0");
        public static string N(int n) => n.ToString("N0");
    }
}
