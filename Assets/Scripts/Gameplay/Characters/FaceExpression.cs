namespace SpinRivals.Characters
{
    /// <summary>
    /// The sixteen faces of every avatar's expression sheet, in atlas order: left to right, top row first.
    /// The order is fixed by the style guide (character-style.md, "The face system") and is the same for
    /// every character, so a value here is also the cell index in the face atlas.
    /// </summary>
    public enum FaceExpression
    {
        Idle = 0,
        Happy = 1,
        Cheer = 2,
        Smug = 3,
        Gasp = 4,
        Fury = 5,
        Sulk = 6,
        Shrug = 7,
        Blink = 8,
        Wink = 9,
        Determined = 10,
        Worried = 11,
        Crying = 12,
        Dazed = 13,
        SlySmirk = 14,
        Talk = 15,
    }
}
