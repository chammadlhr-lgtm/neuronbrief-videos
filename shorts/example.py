"""Example scene file. python3 shorts/example.py preview|make /tmp/out(.png|.mp4)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import kit
from kit import AMBER, CYAN, RED, WHITE, text, kinetic

BEATS = ["This robot hand just beat the old record.", "Here is how it works.", "My take: watch the price, not the demo."]


def cover(img, d):
    text(d, (80, 420), "ONE ROBOT HAND", 100, WHITE, max_width=860)
    text(d, (80, 570), "45%", 280, AMBER, stroke=13)
    d.rounded_rectangle((80, 930, 940, 1090), 30, fill=RED)
    text(d, (510, 1010), "WHO WON?", 120, "#10121f", anchor="mm", max_width=800)


def scene(i, img, d, t, dur):
    kinetic(img, t, [("BEAT NUMBER", 90, WHITE), (str(i), 150, CYAN)])
    d.ellipse((340, 1100, 740, 1500), outline=AMBER, width=16)


if __name__ == "__main__":
    mode, out = sys.argv[1], sys.argv[2]
    if mode == "preview":
        kit.preview("EXAMPLE", cover, scene, out, beats=len(BEATS))
    else:
        kit.make("EXAMPLE", BEATS, cover, scene, out)
