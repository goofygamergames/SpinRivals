using UnityEngine;

namespace SpinRivals.Characters
{
    /// <summary>
    /// Face-only talking without voice audio: subtitles type on and the mouth changes shape for every sound of the
    /// text, using the FaceController's talk atlas (the idle face with sixteen mouths, Tools/Faces/make_talk_atlas.py).
    /// Letters and letter pairs map to mouth cells (th, ee, oo, sh/ch first, then single letters); spaces and
    /// punctuation close the mouth. Between lines the normal face shows, with its own blinks. The rig is not touched.
    /// Everything is a function of time (<see cref="Evaluate"/>), so the editor can render any moment for checks.
    /// </summary>
    public class TalkPerformer : MonoBehaviour
    {
        // Cells of the talk atlas (avatar-tarn-battle-11-talk-mouths order).
        public enum Mouth
        {
            Rest = 0, MBP = 1, SmallOpen = 2, Ah = 3, BigAh = 4, E = 5, EE = 6, O = 7,
            OO = 8, FV = 9, LTh = 10, S = 11, RW = 12, U = 13, HappyTalk = 14, Smile = 15,
        }

        [System.Serializable]
        public struct Line
        {
            [TextArea] public string text;
            [Tooltip("Happy lines rest on the closed smile and open into the open smile on A sounds.")]
            public bool happy;
        }

        [SerializeField] FaceController face;
        [SerializeField] TextMesh subtitle;
        [SerializeField] string speaker = "Tarn";
        [SerializeField] Line[] lines;
        [Tooltip("Letters per second while speaking.")]
        [SerializeField] float lettersPerSecond = 15f;
        [SerializeField] float pauseAfterComma = 0.2f;
        [SerializeField] float pauseAfterSentence = 0.45f;
        [Tooltip("Silence between lines, on the normal face.")]
        [SerializeField] float gapBetweenLines = 1.2f;
        [SerializeField] bool loop = true;

        struct Shape { public float start, end; public Mouth mouth; public int letters; }

        Shape[][] shapes;
        float[] lineStart, lineLength;
        float totalLength;
        float time;
        int shown = -2;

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
            if (face != null) face.ClearTalkMouth();
            shown = -2;
        }

        // --- the text as a timeline of mouth shapes -----------------------------------------------------------

        void Prepare(bool force = false)
        {
            if (!force && shapes != null) return;
            int n = lines?.Length ?? 0;
            shapes = new Shape[n][];
            lineStart = new float[n];
            lineLength = new float[n];
            float start = 0.6f;
            for (int i = 0; i < n; i++)
            {
                var list = new System.Collections.Generic.List<Shape>();
                string s = lines[i].text ?? "";
                float t = 0f, step = 1f / lettersPerSecond;
                int c = 0;
                while (c < s.Length)
                {
                    int used = 1;
                    Mouth m = MouthFor(s, c, lines[i].happy, ref used);
                    float dur = step * used;
                    char last = s[c + used - 1];
                    list.Add(new Shape { start = t, end = t + dur, mouth = m, letters = c + used });
                    t += dur;
                    float pause = last == ',' || last == ';' || last == ':' ? pauseAfterComma
                        : (last == '.' || last == '!' || last == '?') && c + used < s.Length ? pauseAfterSentence : 0f;
                    if (pause > 0f)
                    {
                        list.Add(new Shape { start = t, end = t + pause, mouth = lines[i].happy ? Mouth.Smile : Mouth.Rest, letters = c + used });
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

        static Mouth MouthFor(string s, int c, bool happy, ref int used)
        {
            char a = char.ToLowerInvariant(s[c]);
            char b = c + 1 < s.Length ? char.ToLowerInvariant(s[c + 1]) : '\0';
            bool stressed = char.IsUpper(s[c]) || NextPunct(s, c) == '!';
            used = 2;
            if (a == 't' && b == 'h') return Mouth.LTh;
            if (a == 'e' && b == 'e') return Mouth.EE;
            if (a == 'o' && b == 'o') return Mouth.OO;
            if ((a == 's' || a == 'c') && b == 'h') return Mouth.S;
            if (a == 'o' && b == 'u') return Mouth.U;
            used = 1;
            switch (a)
            {
                case 'a': return happy ? Mouth.HappyTalk : stressed ? Mouth.BigAh : Mouth.Ah;
                case 'e': return Mouth.E;
                case 'i': return Mouth.E;
                case 'y': return Mouth.EE;
                case 'o': return stressed ? Mouth.BigAh : Mouth.O;
                case 'u': return Mouth.U;
                case 'w': case 'r': return Mouth.RW;
                case 'm': case 'b': case 'p': return Mouth.MBP;
                case 'f': case 'v': return Mouth.FV;
                case 'l': case 't': case 'd': case 'n': return Mouth.LTh;
                case 's': case 'z': case 'c': case 'x': case 'j': return Mouth.S;
                case 'g': case 'k': case 'h': case 'q': return Mouth.SmallOpen;
                default: return happy ? Mouth.Smile : Mouth.Rest; // spaces, punctuation
            }
        }

        static char NextPunct(string s, int c)
        {
            for (int i = c; i < s.Length; i++) if (s[i] == '.' || s[i] == '!' || s[i] == '?' || s[i] == ',') return s[i];
            return '\0';
        }

        // --- evaluation -------------------------------------------------------------------------------------------

        /// <summary>Show the face and subtitle for time t (seconds from the start of the script).</summary>
        public void Evaluate(float t)
        {
            Prepare();
            int line = -1;
            for (int i = 0; i < lineStart.Length; i++) if (t >= lineStart[i]) line = i;
            if (line < 0)
            {
                Show(-1);
                if (subtitle != null) subtitle.text = "";
                return;
            }
            float into = t - lineStart[line];
            string text = lines[line].text ?? "";
            if (into >= lineLength[line])
            {
                Show(-1);
                if (subtitle != null) subtitle.text = $"{speaker}:  {text}";
                return;
            }
            var list = shapes[line];
            int k = 0;
            while (k + 1 < list.Length && list[k + 1].start <= into) k++;
            Show((int)list[k].mouth);
            if (subtitle != null) subtitle.text = $"{speaker}:  {text.Substring(0, list[k].letters)}";
        }

        void Show(int mouth)
        {
            if (face == null || mouth == shown) return;
            if (mouth < 0) { face.ClearTalkMouth(); face.SetExpression(FaceExpression.Idle); }
            else face.SetTalkMouth(mouth);
            shown = mouth;
        }
    }
}
