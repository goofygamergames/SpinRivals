using System.Collections.Generic;
using UnityEngine;

namespace SpinRivals.Characters
{
    /// <summary>
    /// Face-only talking without voice audio, acted like an animated film's printed faces: the eyes and brows and the
    /// mouth are separate layers (FaceController.SetTalkFace), so the brows act while the mouth speaks.
    /// - Every sound of the text gets a mouth (letter pairs th, ee, oo, sh/ch, ou first), chosen by the line's mood
    ///   from the speech mouths (atlas 0) and the expressive mouths (atlas 1): happy lines grin, angry lines show
    ///   teeth, smug lines talk out of one corner, and so on.
    /// - Stressed words (capitalised, or in a sentence ending in "!") pop the brows and stretch the open mouths.
    /// - The mouth slides a little sideways per word and some words are spoken out of the side of the mouth.
    /// - The character blinks mid-line; the face changes on twos (12 per second) like stop-motion.
    /// - Between lines the line's mood holds on the normal face, with its own blinks. The rig is not touched.
    /// Everything is a function of time (<see cref="Evaluate"/>), so the editor can render any moment.
    /// </summary>
    public class TalkPerformer : MonoBehaviour
    {
        public enum Mood { Neutral, Happy, Smug, Angry, Surprised, Worried, Sad }

        [System.Serializable]
        public struct Line
        {
            [TextArea] public string text;
            public Mood mood;
        }

        // Mouth codes: atlas * 16 + cell. Atlas 0, speech mouths (avatar-tarn-battle-11-talk-mouths order):
        const int Rest = 0, MBP = 1, SmallOpen = 2, Ah = 3, BigAh = 4, E = 5, EE = 6, O = 7,
                  OO = 8, FV = 9, LTh = 10, S = 11, RW = 12, U = 13, HappyTalk = 14, Smile = 15;
        // Atlas 1, expressive mouths (avatar-tarn-battle-11-talk-mouths-expressive order):
        const int Yell = 16, Grin = 17, SideLeft = 18, SideRight = 19, AngryTalk = 20, Gritted = 21, Smirk = 22, SmirkTalk = 23,
                  WorriedTalk = 24, SadTalk = 25, BigO = 26, TinyO = 27, Laugh = 28, StretchE = 29, Grimace = 30, Pout = 31;

        [SerializeField] FaceController face;
        [SerializeField] TextMesh subtitle;
        [SerializeField] string speaker = "Tarn";
        [SerializeField] Line[] lines;
        [Tooltip("Letters per second while speaking.")]
        [SerializeField] float lettersPerSecond = 14f;
        [SerializeField] float pauseAfterComma = 0.22f;
        [SerializeField] float pauseAfterSentence = 0.5f;
        [Tooltip("Silence between lines, holding the line's mood on the normal face.")]
        [SerializeField] float gapBetweenLines = 1.3f;
        [Tooltip("Face changes per second (12 = on twos at 24 fps).")]
        [SerializeField] float framesPerSecond = 12f;
        [Tooltip("How far the mouth slides sideways per word, in face-cell widths.")]
        [SerializeField] float mouthSlide = 0.035f;
        [SerializeField] bool loop = true;

        enum Sound { Rest, MBP, Small, A, E, EE, O, OO, FV, LTh, S, RW, U }

        struct Shape
        {
            public float start;
            public Sound sound;
            public int letters, word;
            public bool stressed, sideWord, pause;
        }

        Shape[][] shapes;
        float[] lineStart, lineLength;
        float totalLength;
        float time;
        bool talkingShown;
        int shownExpression = -1;

        public float Length { get { Prepare(); return totalLength; } }

        void OnEnable() => Prepare(force: true);

        void Update()
        {
            time += Time.deltaTime;
            if (loop && totalLength > 0f && time > totalLength) time -= totalLength;
            Evaluate(time);
        }

        void OnDisable()
        {
            if (face != null) face.ClearTalk();
            talkingShown = false;
            shownExpression = -1;
        }

        // --- the text as a timeline of sounds -----------------------------------------------------------------

        void Prepare(bool force = false)
        {
            if (!force && shapes != null) return;
            int n = lines?.Length ?? 0;
            shapes = new Shape[n][];
            lineStart = new float[n];
            lineLength = new float[n];
            float start = 0.8f;
            for (int i = 0; i < n; i++)
            {
                var list = new List<Shape>();
                string s = lines[i].text ?? "";
                float t = 0f, step = 1f / lettersPerSecond;
                int c = 0, word = 0;
                bool inWord = false;
                while (c < s.Length)
                {
                    int used = 1;
                    Sound sound = SoundFor(s, c, ref used);
                    bool letter = char.IsLetter(s[c]);
                    if (letter && !inWord) word++;
                    inWord = letter || s[c] == '\'';
                    bool stressed = letter && (WordIsCapitalised(s, c) || SentenceEnd(s, c) == '!');
                    // about one word in four is spoken out of the side of the mouth
                    bool side = letter && Hash(i * 97 + word) % 4 == 0;
                    list.Add(new Shape { start = t, sound = sound, letters = c + used, word = word, stressed = stressed, sideWord = side });
                    t += step * used;
                    char last = s[c + used - 1];
                    float pause = last == ',' || last == ';' || last == ':' ? pauseAfterComma
                        : (last == '.' || last == '!' || last == '?') && c + used < s.Length ? pauseAfterSentence : 0f;
                    if (pause > 0f)
                    {
                        list.Add(new Shape { start = t, sound = Sound.Rest, letters = c + used, word = word, pause = true });
                        t += pause;
                    }
                    c += used;
                }
                shapes[i] = list.ToArray();
                lineStart[i] = start;
                lineLength[i] = t;
                start += t + gapBetweenLines;
            }
            totalLength = start;
        }

        static int Hash(int x)
        {
            unchecked
            {
                uint h = (uint)x * 2654435761u;
                h ^= h >> 15;
                return (int)(h & 0x7fffffff);
            }
        }

        static bool WordIsCapitalised(string s, int c)
        {
            int b = c;
            while (b > 0 && char.IsLetter(s[b - 1])) b--;
            int e = c;
            while (e < s.Length && char.IsLetter(s[e])) e++;
            if (e - b < 2) return false;
            for (int k = b; k < e; k++) if (!char.IsUpper(s[k])) return false;
            return true;
        }

        static char SentenceEnd(string s, int c)
        {
            for (int k = c; k < s.Length; k++) if (s[k] == '.' || s[k] == '!' || s[k] == '?') return s[k];
            return '\0';
        }

        static Sound SoundFor(string s, int c, ref int used)
        {
            char a = char.ToLowerInvariant(s[c]);
            char b = c + 1 < s.Length ? char.ToLowerInvariant(s[c + 1]) : '\0';
            used = 2;
            if (a == 't' && b == 'h') return Sound.LTh;
            if (a == 'e' && b == 'e') return Sound.EE;
            if (a == 'o' && b == 'o') return Sound.OO;
            if ((a == 's' || a == 'c') && b == 'h') return Sound.S;
            if (a == 'o' && b == 'u') return Sound.U;
            used = 1;
            switch (a)
            {
                case 'a': return Sound.A;
                case 'e': case 'i': return Sound.E;
                case 'y': return Sound.EE;
                case 'o': return Sound.O;
                case 'u': return Sound.U;
                case 'w': case 'r': return Sound.RW;
                case 'm': case 'b': case 'p': return Sound.MBP;
                case 'f': case 'v': return Sound.FV;
                case 'l': case 't': case 'd': case 'n': return Sound.LTh;
                case 's': case 'z': case 'c': case 'x': case 'j': return Sound.S;
                case 'g': case 'k': case 'h': case 'q': return Sound.Small;
                default: return Sound.Rest;
            }
        }

        // --- acting -------------------------------------------------------------------------------------------

        // Eyes and brows while speaking, and on stressed words.
        static FaceExpression EyesFor(Mood m, bool stressed)
        {
            switch (m)
            {
                case Mood.Happy: return stressed ? FaceExpression.Cheer : FaceExpression.Happy;
                case Mood.Smug: return stressed ? FaceExpression.Smug : FaceExpression.SlySmirk;
                case Mood.Angry: return stressed ? FaceExpression.Fury : FaceExpression.Determined;
                case Mood.Surprised: return FaceExpression.Gasp;
                case Mood.Worried: return FaceExpression.Worried;
                case Mood.Sad: return FaceExpression.Sulk;
                default: return stressed ? FaceExpression.Gasp : FaceExpression.Idle;
            }
        }

        // The normal (full) face that holds after a line.
        static FaceExpression HoldFor(Mood m)
        {
            switch (m)
            {
                case Mood.Happy: return FaceExpression.Happy;
                case Mood.Smug: return FaceExpression.Smug;
                case Mood.Angry: return FaceExpression.Determined;
                case Mood.Surprised: return FaceExpression.Worried;
                case Mood.Worried: return FaceExpression.Worried;
                case Mood.Sad: return FaceExpression.Sulk;
                default: return FaceExpression.Idle;
            }
        }

        static int MouthFor(Mood m, Shape sh)
        {
            bool open = sh.sound == Sound.A || sh.sound == Sound.E || sh.sound == Sound.O || sh.sound == Sound.U;
            switch (m)
            {
                case Mood.Happy:
                    if (sh.sound == Sound.Rest) return Smile;
                    if (sh.sound == Sound.A) return sh.stressed ? Laugh : Grin;
                    if (sh.sound == Sound.E || sh.sound == Sound.EE) return StretchE;
                    if (sh.sound == Sound.O) return HappyTalk;
                    break;
                case Mood.Smug:
                    if (sh.sound == Sound.Rest) return Smirk;
                    if (open) return SmirkTalk;
                    break;
                case Mood.Angry:
                    if (sh.sound == Sound.Rest) return Gritted;
                    if (sh.sound == Sound.A || sh.sound == Sound.O) return sh.stressed ? Yell : AngryTalk;
                    if (sh.sound == Sound.E || sh.sound == Sound.EE || sh.sound == Sound.S) return Grimace;
                    break;
                case Mood.Surprised:
                    if (sh.sound == Sound.A || sh.sound == Sound.O || sh.sound == Sound.U) return sh.stressed ? Yell : BigO;
                    if (sh.sound == Sound.OO || sh.sound == Sound.RW) return TinyO;
                    break;
                case Mood.Worried:
                    if (open) return WorriedTalk;
                    break;
                case Mood.Sad:
                    if (open) return SadTalk;
                    break;
                default:
                    if (sh.sideWord && open) return sh.word % 2 == 0 ? SideLeft : SideRight;
                    if (sh.sound == Sound.A && sh.stressed) return BigAh;
                    break;
            }
            switch (sh.sound)
            {
                case Sound.MBP: return MBP;
                case Sound.Small: return SmallOpen;
                case Sound.A: return Ah;
                case Sound.E: return E;
                case Sound.EE: return EE;
                case Sound.O: return O;
                case Sound.OO: return OO;
                case Sound.FV: return FV;
                case Sound.LTh: return LTh;
                case Sound.S: return S;
                case Sound.RW: return RW;
                case Sound.U: return U;
                default: return Rest;
            }
        }

        // --- evaluation -------------------------------------------------------------------------------------------

        /// <summary>Show the face and subtitle for time t (seconds from the start of the script).</summary>
        public void Evaluate(float t)
        {
            Prepare();
            t = Mathf.Floor(t * framesPerSecond) / framesPerSecond; // hold every face for a whole frame (on twos)
            int line = -1;
            for (int i = 0; i < lineStart.Length; i++) if (t >= lineStart[i] - 0.25f) line = i;
            if (line < 0)
            {
                Hold(FaceExpression.Idle);
                if (subtitle != null) subtitle.text = "";
                return;
            }
            var l = lines[line];
            float into = t - lineStart[line];
            string text = l.text ?? "";
            if (into < 0f)
            {
                // anticipation: a quarter second before the line, the brows lift and the mouth parts
                Talk(EyesFor(l.mood, true), SmallOpen, 0f, Vector2.one);
                if (subtitle != null) subtitle.text = "";
                return;
            }
            if (into >= lineLength[line])
            {
                Hold(HoldFor(l.mood));
                if (subtitle != null) subtitle.text = $"{speaker}:  {text}";
                return;
            }
            var list = shapes[line];
            int k = 0;
            while (k + 1 < list.Length && list[k + 1].start <= into) k++;
            var sh = list[k];

            var eyes = EyesFor(l.mood, sh.stressed);
            // mid-line blinks: about every 2.6 s, two frames long, never on the first word
            float blinkPhase = (into + line * 0.9f) % 2.6f;
            if (sh.word > 1 && blinkPhase < 2f / framesPerSecond) eyes = FaceExpression.Blink;

            int mouth = MouthFor(l.mood, sh);
            bool openMouth = sh.sound == Sound.A || sh.sound == Sound.E || sh.sound == Sound.O || sh.sound == Sound.U;
            Vector2 scale = Vector2.one;
            if (sh.stressed && openMouth) scale = new Vector2(1.06f, 1.18f);
            else if (sh.sound == Sound.MBP) scale = new Vector2(1.08f, 0.85f);
            float slide = sh.pause ? 0f : ((Hash(line * 131 + sh.word) % 1000) / 999f * 2f - 1f) * mouthSlide;
            Talk(eyes, mouth, slide, scale);
            if (subtitle != null) subtitle.text = $"{speaker}:  {text.Substring(0, sh.letters)}";
        }

        void Talk(FaceExpression eyes, int mouth, float slideX, Vector2 scale)
        {
            if (face == null) return;
            face.SetTalkFace(eyes, mouth / 16, mouth % 16, new Vector2(slideX, 0f), scale);
            talkingShown = true;
            shownExpression = -1;
        }

        void Hold(FaceExpression e)
        {
            if (face == null) return;
            if (talkingShown) { face.ClearTalk(); talkingShown = false; }
            if ((int)e == shownExpression) return;
            face.SetExpression(e);
            shownExpression = (int)e;
        }
    }
}
