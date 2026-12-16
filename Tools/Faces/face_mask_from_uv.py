"""Draw a character's face mask in its body texture's UV space.

Input: the JSON Blender writes for the face polygons (their UV0 coordinates, one list per polygon).
Output: a black PNG with the face polygons in white. Unity's CharacterFacePostprocessor samples it at each
triangle's UV0 centre to know which triangles get the face, so the rigged FBX from Mixamo is used untouched.

Usage: python face_mask_from_uv.py <face-polys-uv0.json> <Name>_FaceMask.png [--size 1024] [--grow 2]
"""
import argparse
import json

from PIL import Image, ImageDraw, ImageFilter


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("polys")
    ap.add_argument("out")
    ap.add_argument("--size", type=int, default=1024)
    ap.add_argument("--grow", type=int, default=2, help="pixels to grow the mask, so edge samples hit it")
    a = ap.parse_args()
    data = json.load(open(a.polys))
    n = a.size
    im = Image.new("L", (n, n), 0)
    d = ImageDraw.Draw(im)
    for poly in data["polygons"]:
        d.polygon([(u * n, (1.0 - v) * n) for u, v in poly], fill=255)
    if a.grow > 0:
        im = im.filter(ImageFilter.MaxFilter(a.grow * 2 + 1))
    im.save(a.out)
    print(f"{len(data['polygons'])} polygons -> {a.out} ({n}px, {sum(1 for p in im.getdata() if p) } white px)")


if __name__ == "__main__":
    main()
