using UnityEngine;
using UnityEngine.InputSystem;

namespace Highlands
{
    /// <summary>Keyboard, mouse, gamepad and touch in one place. The test bot can drive through <see cref="Bot"/>.</summary>
    public static class In
    {
        public class BotInput
        {
            public Vector2 move, look;
            public bool fire, fireDown, alt, altDown, use, useDown, jump, sprint, crouch, drop;
            public int slot = -1, scroll;
        }
        public static BotInput Bot;
        /// <summary>A controller was used last: prompts show its buttons.</summary>
        public static bool Pad;
        /// <summary>0 keyboard and mouse, 1 controller, 2 touch: what the prompts are drawn for.</summary>
        public static int Device => Touch ? 2 : Pad ? 1 : 0;
        /// <summary>A finger was used last: the on-screen controls show, and prompts show their buttons.</summary>
        public static bool Touch = Application.isMobilePlatform || System.Array.IndexOf(System.Environment.GetCommandLineArgs(), "-touch") >= 0;
        static Keyboard K => Keyboard.current;
        static Mouse M => Mouse.current;
        static Gamepad G => Gamepad.current;
        static bool Held(Key k) => K != null && K[k].isPressed;
        static bool Down(Key k) => K != null && K[k].wasPressedThisFrame;
        static bool hush;

        public static void Track()
        {
            if (G != null && (G.leftStick.ReadValue().sqrMagnitude > .1f || G.rightStick.ReadValue().sqrMagnitude > .1f ||
                              G.buttonSouth.wasPressedThisFrame || G.rightTrigger.wasPressedThisFrame || G.startButton.wasPressedThisFrame))
            {
                Pad = true;
                Touch = false;
            }
            // any finger landing on any touch screen (TouchPad turns on the enhanced touch API this reads)
            if (UnityEngine.InputSystem.EnhancedTouch.EnhancedTouchSupport.enabled)
                foreach (var t in UnityEngine.InputSystem.EnhancedTouch.Touch.activeTouches)
                    if (t.began)
                    {
                        Touch = true;
                        Pad = false;
                        break;
                    }
            // a keyboard, or a mouse or trackpad that is really moving (an iPad can have both)
            if (K != null && K.anyKey.wasPressedThisFrame || M != null && !Touching && M.delta.ReadValue().sqrMagnitude > 16)
            {
                Pad = false;
                Touch = false;
            }
            if (hush && !(M != null && (M.leftButton.isPressed || M.rightButton.isPressed)) && !Held(Key.E) &&
                !(G != null && (G.rightTrigger.isPressed || G.buttonWest.isPressed || G.buttonSouth.isPressed)) && !TouchPad.Any)
                hush = false;
        }
        /// <summary>The click that closed a menu must not also throw a coo.</summary>
        public static void Hush() => hush = Bot == null;

        /// <summary>On a touch screen a mouse device can echo the fingers, so the mouse only counts when touch isn't in use.</summary>
        static bool Touching => Touch && Touchscreen.current != null;
        static Mouse Mo => Touching ? null : M;
        public static Vector2 Move
        {
            get {
                if (Bot != null) return Bot.move;
                var v = new Vector2((Held(Key.D) || Held(Key.RightArrow) ? 1 : 0) - (Held(Key.A) || Held(Key.LeftArrow) ? 1 : 0),
                                    (Held(Key.W) || Held(Key.UpArrow) ? 1 : 0) - (Held(Key.S) || Held(Key.DownArrow) ? 1 : 0));
                if (G != null) v += G.leftStick.ReadValue();
                v += TouchPad.Move;
                return Vector2.ClampMagnitude(v, 1);
            }
        }
        /// <summary>Where a finger tapped the shop this frame, in screen pixels: the hands aim there instead of the middle.</summary>
        public static Vector2? TapAt => Bot != null ? null : TouchPad.TapAt;
        public static Vector2 Look
        {
            get {
                if (Bot != null) return Bot.look;
                var v = Mo != null ? Mo.delta.ReadValue() * (.075f * Settings.Sens) : Vector2.zero;
                v += TouchPad.Look * Settings.Sens;
                if (G != null)
                {
                    var s = G.rightStick.ReadValue();
                    v += s * (s.magnitude * 180 * Settings.Sens * Time.deltaTime);
                }
                if (Settings.InvertY) v.y = -v.y;
                return v;
            }
        }
        public static bool Fire => Bot != null ? Bot.fire
                                               : !hush && (Mo != null && Mo.leftButton.isPressed || G != null && G.rightTrigger.isPressed || TouchPad.Held("grab") ||
                                                           TouchPad.TapAt != null);
        public static bool FireDown => Bot != null ? Bot.fireDown
                                                   : !hush && (Mo != null && Mo.leftButton.wasPressedThisFrame || G != null && G.rightTrigger.wasPressedThisFrame ||
                                                               TouchPad.Down("grab") || TouchPad.TapAt != null);
        public static bool Alt => Bot != null ? Bot.alt : !hush && (Mo != null && Mo.rightButton.isPressed || G != null && G.leftTrigger.isPressed || TouchPad.Held("throw"));
        public static bool AltDown => Bot != null ? Bot.altDown
                                                  : !hush && (Mo != null && Mo.rightButton.wasPressedThisFrame || G != null && G.leftTrigger.wasPressedThisFrame ||
                                                              TouchPad.Down("throw"));
        public static bool UseDown => Bot != null ? Bot.useDown : !hush && (Down(Key.E) || Down(Key.F) || G != null && G.buttonWest.wasPressedThisFrame || TouchPad.Down("use"));
        public static bool Jump => Bot != null ? Bot.jump : !hush && (Held(Key.Space) || G != null && G.buttonSouth.isPressed || TouchPad.Held("jump"));
        public static bool Sprint => Bot != null ? Bot.sprint : Held(Key.LeftShift) || Held(Key.RightShift) || G != null && G.leftStickButton.isPressed || TouchPad.Run;
        public static bool Crouch => Bot != null ? Bot.crouch : Held(Key.LeftCtrl) || Held(Key.C) || G != null && G.rightStickButton.isPressed || TouchPad.Crouched;
        public static bool DropDown => Bot != null ? Bot.drop : Down(Key.Q) || G != null && G.buttonEast.wasPressedThisFrame || TouchPad.Down("drop");
        public static bool EscDown => Bot == null && (Down(Key.Escape) || Down(Key.P) || G != null && G.startButton.wasPressedThisFrame || TouchPad.Down("pause"));
        public static bool TabDown => Bot == null && (Down(Key.Tab) || G != null && G.selectButton.wasPressedThisFrame || TouchPad.Down("upgrades"));
        public static bool BackDown => Bot == null && (Down(Key.Escape) || G != null && G.buttonEast.wasPressedThisFrame);
        public static int Scroll
        {
            get {
                if (Bot != null)
                {
                    int s = Bot.scroll;
                    Bot.scroll = 0;
                    return s;
                }
                int r = 0;
                if (Mo != null)
                {
                    float y = Mo.scroll.ReadValue().y;
                    r = y > .1f ? -1 : y < -.1f ? 1 : 0;
                }
                if (G != null) r += (G.rightShoulder.wasPressedThisFrame ? 1 : 0) - (G.leftShoulder.wasPressedThisFrame ? 1 : 0);
                if (Down(Key.X)) r++;
                if (Down(Key.Z)) r--;
                return r;
            }
        }
        /// <summary>Number keys 1 to 3 fire the abilities; on a pad, the d-pad.</summary>
        public static int Ability
        {
            get {
                if (Bot != null)
                {
                    int b = Bot.slot;
                    Bot.slot = -1;
                    return b;
                }
                for (int i = 0; i < 3; i++)
                    if (Down(Key.Digit1 + i) || Down(Key.Numpad1 + i) || TouchPad.Down("ab" + i)) return i;
                if (G != null)
                {
                    if (G.dpad.left.wasPressedThisFrame) return 0;
                    if (G.dpad.up.wasPressedThisFrame) return 1;
                    if (G.dpad.right.wasPressedThisFrame) return 2;
                }
                return -1;
            }
        }
        /// <summary>Menu navigation for the pad.</summary>
        static float navT;
        public static Vector2Int Nav
        {
            get {
                if (Bot != null || G == null) return Vector2Int.zero;
                var v = G.leftStick.ReadValue() + G.dpad.ReadValue();
                if (v.magnitude < .5f)
                {
                    navT = 0;
                    return Vector2Int.zero;
                }
                if (Time.unscaledTime < navT) return Vector2Int.zero;
                navT = Time.unscaledTime + (navT == 0 ? .34f : .13f);
                return Mathf.Abs(v.x) > Mathf.Abs(v.y) ? new Vector2Int(v.x > 0 ? 1 : -1, 0) : new Vector2Int(0, v.y > 0 ? 1 : -1);
            }
        }
        /// <summary>Shoulder buttons (or Q/E) flip between menu tabs.</summary>
        public static int TabStep => Bot != null ? 0 : (G != null && G.rightShoulder.wasPressedThisFrame ? 1 : 0) - (G != null && G.leftShoulder.wasPressedThisFrame ? 1 : 0);
        public static bool Submit => Bot == null && G != null && G.buttonSouth.wasPressedThisFrame;

        /// <summary>Key names in prompts: [E] becomes a chip with the right button for the device in use.</summary>
        public static string Say(string s)
        {
            if (string.IsNullOrEmpty(s)) return s;
            if (Touch)
                return s.Replace("Hold [SHIFT]", "Push the stick right out").Replace("Hold [CROUCH]", "Tap <b>Crouch</b>").Replace("[E]", "<b>Tap</b>").Replace("[LMB]", "<b>Tap</b>").Replace("[RMB]", "<b>Throw</b>").Replace("[Q]", "<b>Drop</b>")
                    .Replace("[SHIFT]", "<b>Push the stick</b>").Replace("[CROUCH]", "<b>Crouch</b>").Replace("[SCROLL]", "<b>Tap the coo you want</b>")
                    .Replace("[1]", "").Replace("[2]", "").Replace("[3]", "").Replace("[SPACE]", "<b>Jump</b>").Replace("[ESC]", "<b>Pause</b>")
                    .Replace("[TAB]", "<b>Upgrades</b>");
            if (Pad)
                return s.Replace("[E]", "<b>Ⓧ</b>").Replace("[LMB]", "<b>RT</b>").Replace("[RMB]", "<b>LT</b>").Replace("[Q]", "<b>Ⓑ</b>")
                    .Replace("[SHIFT]", "<b>L3</b>").Replace("[CROUCH]", "<b>R3</b>").Replace("[SCROLL]", "<b>LB/RB</b>").Replace("[1]", "<b>◀</b>")
                    .Replace("[2]", "<b>▲</b>").Replace("[3]", "<b>▶</b>").Replace("[SPACE]", "<b>Ⓐ</b>").Replace("[ESC]", "<b>☰</b>");
            return s.Replace("[LMB]", "<b>Left Click</b>").Replace("[RMB]", "<b>Right Click</b>").Replace("[SCROLL]", "<b>Scroll</b>")
                .Replace("[CROUCH]", "<b>Ctrl</b>").Replace("[SHIFT]", "<b>Shift</b>").Replace("[SPACE]", "<b>Space</b>").Replace("[ESC]", "<b>Esc</b>")
                .Replace("[E]", "<b>E</b>").Replace("[Q]", "<b>Q</b>").Replace("[1]", "<b>1</b>").Replace("[2]", "<b>2</b>").Replace("[3]", "<b>3</b>");
        }
    }
}
