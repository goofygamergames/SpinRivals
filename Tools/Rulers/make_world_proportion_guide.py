"""Draws the world avatar proportion guide (2048 square): a plain grey mannequin with the standard head, eye line and feet
line, attached to every world concept prompt as the size reference. The numbers are the style guide's World proportion
standard, taken from the approved world anchors (Elara and Tarn)."""
from PIL import Image, ImageDraw

S = 2048
STD = dict(cx=1024, skull_top=380, chin=1140, face_w=700, eye_y=800, eye_gap=330, feet=1880)

def draw(path):
    bg, fig, line = (206, 206, 206), (236, 236, 236), (150, 150, 150)
    im = Image.new("RGB", (S, S), bg); d = ImageDraw.Draw(im)
    c, s = STD["cx"], STD
    hw = s["face_w"] // 2
    # body: neck, torso, legs and feet (chibi, about two heads tall in all)
    d.rounded_rectangle([c - 280, s["chin"] - 20, c + 280, 1640], 120, fill=fig, outline=line, width=8)
    d.rounded_rectangle([c - 230, 1600, c - 40, s["feet"]], 60, fill=fig, outline=line, width=8)
    d.rounded_rectangle([c + 40, 1600, c + 230, s["feet"]], 60, fill=fig, outline=line, width=8)
    d.rounded_rectangle([c - 400, 1200, c - 260, 1560], 70, fill=fig, outline=line, width=8)
    d.rounded_rectangle([c + 260, 1200, c + 400, 1560], 70, fill=fig, outline=line, width=8)
    # head: the skull only, no hair or hat
    d.ellipse([c - hw, s["skull_top"], c + hw, s["chin"]], fill=fig, outline=line, width=8)
    for x in (c - s["eye_gap"] // 2, c + s["eye_gap"] // 2):
        d.ellipse([x - 28, s["eye_y"] - 40, x + 28, s["eye_y"] + 40], fill=(20, 20, 20))
    d.ellipse([c - 30, 1000, c + 30, 1010], fill=line)
    im.save(path)

if __name__ == "__main__":
    draw("Docs/Styleguide/images/avatars/world-proportion-guide.png")
