#!/usr/bin/env python3

#/**
# * Copyright 2026 RDK Management
# *
# * Licensed under the Apache License, Version 2.0 (the "License");
# * you may not use this file except in compliance with the License.
# * You may obtain a copy of the License at
# *
# * http://www.apache.org/licenses/LICENSE-2.0
# *
# * Unless required by applicable law or agreed to in writing, software
# * distributed under the License is distributed on an "AS IS" BASIS,
# * WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# * See the License for the specific language governing permissions and
# * limitations under the License.
# *
# * SPDX-License-Identifier: Apache-2.0
# */

"""Draw the pictures for the open-source deep dive of the Brick Model:
p17-oss-life, p18-oss-test, p19-oss-build, p20-oss-scale and p21-oss-build-once. Writes SVGs into the directory given;
render each with rsvg-convert -w 2000."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p12_mixed_ages import Iso, text, badge  # noqa: E402
from p13_p15_oss import HEAD, MUTED, INK, GREY, panel, tick, arrow, chip, oss_group, scope  # noqa: E402

GOLD, RED = "#c98a00", "#ac1c31"
MARKERS = "".join(
    '<marker id="%s" markerUnits="userSpaceOnUse" markerWidth="30" markerHeight="30" refX="22" refY="15" '
    'orient="auto"><path d="M0,2 L28,15 L0,28 z" fill="%s"/></marker>' % m
    for m in (("g", GOLD), ("r", RED))) + "</defs>"


def write(path, o):
    o.append("</svg>")
    open(path, "w").write("\n".join(o).replace("</defs>", MARKERS, 1))


def line(d, col, marker, width=5, dash=""):
    return ('<path d="%s" fill="none" stroke="%s" stroke-width="%d" %smarker-end="url(#%s)"/>'
            % (d, col, width, 'stroke-dasharray="%s" ' % dash if dash else "", marker))


def cross(x, y):
    return ('<circle cx="%d" cy="%d" r="17" fill="%s"/>'
            '<path d="M%d,%d l12,12 M%d,%d l-12,12" stroke="#ffffff" stroke-width="4.5" '
            'stroke-linecap="round"/>' % (x, y, RED, x - 6, y - 6, x + 6, y - 6))


def brick(cx, cy, u, label, size):
    """An open-source brick centred near (cx, cy)."""
    g = Iso(cx - 1.73 * u, cy - 1.5 * u, u)
    g.brick(0, 0, 0, 6, 2, 1.0, "grey")
    if label:
        g.face_text(0.3, 2, 0.28, label, size)
    return g.out


def life(path):
    o = list(HEAD)
    o.append(scope(0))
    o.append(text(80, 95, "The life of one version", 52, weight="bold"))
    o.append(text(80, 145, "A version is signed in once, fixed for as long as a wall uses it, "
                           "and goes back when none does.", 26, MUTED))

    o.append(panel(60, 192, 540, 640, "#f6f7f9"))
    o.append(badge(116, 248, 1, "#4a5261"))
    o.append(text(164, 260, "Open set", 34, weight="bold"))
    o.append('<g opacity="0.45">')
    o += brick(330, 450, 30, "", 10)
    o.append('</g>')
    o.append(text(330, 640, "Added by anyone", 30, weight="bold", anchor="middle"))
    o.append(text(330, 682, "no owner, no promise", 26, MUTED, anchor="middle"))
    o.append(text(330, 760, "Cannot ship.", 26, RED, "bold", anchor="middle"))

    o.append(line("M604,440 L722,440", GOLD, "g", 6))
    o.append(text(665, 412, "request", 23, "#8a6a00", "bold", anchor="middle"))
    o.append(line("M726,640 L608,640", RED, "r", 5, "14 10"))
    o.append(text(665, 684, "criteria", 22, RED, "bold", anchor="middle"))
    o.append(text(665, 712, "not met", 22, RED, "bold", anchor="middle"))

    o.append(panel(730, 192, 540, 640, "#fdf7e6"))
    o.append(badge(786, 248, 2, "#8a6a00"))
    o.append(text(834, 260, "In review", 34, weight="bold"))
    o += brick(1000, 410, 34, "openssl 3.0.1", 22)
    for i, s_ in enumerate(("Needed for a feature", "Security fixes reviewed", "Acceptance criteria met")):
        y = 580 + i * 58
        o.append(tick(830, y - 9))
        o.append(text(866, y, s_, 26, weight="bold"))
    o.append(text(1000, 790, "The OSS Group decides.", 24, "#8a6a00", "bold", anchor="middle"))

    o.append(line("M1274,440 L1392,440", GOLD, "g", 6))
    o.append(text(1335, 412, "signed in", 23, "#8a6a00", "bold", anchor="middle"))

    o.append(panel(1400, 192, 540, 640, "#fdf7e6"))
    o.append(badge(1456, 248, 3, "#8a6a00"))
    o.append(text(1504, 260, "Supported set", 34, weight="bold"))
    o += brick(1560, 400, 26, "3.0.1", 26)
    o += brick(1790, 560, 26, "3.0.2", 26)
    o.append(line("M1600,480 Q1610,560 1690,570", GOLD, "g", 5))
    o.append(text(1450, 600, "security fix:", 22, "#8a6a00", "bold"))
    o.append(text(1450, 630, "a new version,", 22, "#8a6a00", "bold"))
    o.append(text(1450, 660, "tested again", 22, "#8a6a00", "bold"))
    o.append(text(1670, 740, "Owned, tested, security-fixed", 26, weight="bold", anchor="middle"))
    o.append(text(1670, 782, "for as long as a wall uses it", 24, MUTED, anchor="middle"))

    o.append(line("M1670,836 L1670,940 L330,940 L330,842", GREY, "a", 5))
    o.append(text(1000, 918, "no wall uses it any more", 26, MUTED, "bold", anchor="middle"))
    o.append(text(1000, 990, "It goes back to the open set, and can be asked for again.", 24, MUTED,
                  style="italic", anchor="middle"))
    write(path, o)


def test(path):
    o = list(HEAD)
    o.append(scope(0, 1))
    o.append(text(80, 95, "The gate is also a test", 52, weight="bold"))
    o.append(text(80, 145, "At every release, the OSS Group tests the brick on its own "
                           "and each group it belongs to.", 26, MUTED))

    o.append(panel(60, 192, 900, 640, "#f6f7f9"))
    o.append(badge(116, 248, 1, "#4a5261"))
    o.append(text(164, 260, "The brick on its own", 34, weight="bold"))
    o += brick(510, 450, 44, "curl v8", 34)
    o.append(text(510, 690, "At its new version", 30, weight="bold", anchor="middle"))
    o.append(text(510, 732, "does this one brick still do its job?", 26, MUTED, anchor="middle"))

    o.append(panel(1040, 192, 900, 640, "#f6f7f9"))
    o.append(badge(1096, 248, 2, "#4a5261"))
    o.append(text(1144, 260, "Each group it belongs to", 34, weight="bold"))
    o += oss_group(1300, 400, 40)
    for i, s_ in enumerate(("curl v8", "openssl v3", "nghttp2 v1", "zlib v1")):
        o.append(chip(1760, 350 + i * 62, s_))
    o.append(text(1490, 690, "At the versions released together", 30, weight="bold", anchor="middle"))
    o.append(text(1490, 732, "do these bricks still work with each other?", 26, MUTED, anchor="middle"))

    o.append('<rect x="60" y="870" width="1880" height="190" rx="18" fill="#fdf7e6" stroke="%s" '
             'stroke-width="2"/>' % GOLD)
    o.append(tick(130, 925))
    o.append(text(170, 935, "Both pass", 28, weight="bold"))
    o.append(text(470, 935, "The version is signed in to the supported set, and a wall can pick it.", 26, MUTED))
    o.append(cross(130, 1005))
    o.append(text(170, 1015, "Either fails", 28, RED, "bold"))
    o.append(text(470, 1015, "The version stays out of the supported set. Walls keep what they have.", 26, MUTED))
    write(path, o)


def build(path):
    o = list(HEAD)
    o.append(scope(2))
    o.append(text(80, 95, "The pick list decides; the build tools only pack", 52, weight="bold"))
    o.append(text(80, 145, "A newer release of the build tools offers newer open source. "
                           "A wall takes it only if its pick list says so.", 26, MUTED))

    o.append(panel(60, 192, 540, 868, "#f1f5fc"))
    o.append(badge(116, 248, 1, "#1a5fc0"))
    o.append(text(164, 260, "The wall's pick list", 34, weight="bold"))
    o.append('<rect x="130" y="330" width="400" height="400" rx="14" fill="#ffffff" stroke="#1a5fc0" '
             'stroke-width="2.5"/>')
    o.append(text(160, 384, "Middleware wall v7", 26, "#1857a8", "bold"))
    o.append('<path d="M160,404 L500,404" stroke="#c9d1dc" stroke-width="2"/>')
    for i, s_ in enumerate(("openssl v3", "curl v8", "zlib v1")):
        y = 470 + i * 84
        o.append(tick(182, y - 9))
        o.append(text(220, y, s_, 28, weight="bold"))
    o.append(text(220, 706, "and every other one", 24, MUTED, style="italic"))
    o.append(text(330, 820, "Names every version", 30, weight="bold", anchor="middle"))
    o.append(text(330, 862, "changed only for a product", 25, MUTED, anchor="middle"))
    o.append(text(330, 894, "requirement or a security fix", 25, MUTED, anchor="middle"))

    o.append(arrow(604, 560, 722, 560))

    o.append(panel(730, 192, 540, 868, "#f6f7f9"))
    o.append(badge(786, 248, 2, "#4a5261"))
    o.append(text(834, 260, "The build tools", 34, weight="bold"))
    for i, (name, offer) in enumerate((("tools release A", "offers openssl v3"),
                                       ("tools release B", "offers openssl v4"))):
        y = 370 + i * 190
        o.append('<path d="M%d,%d l18,18 l-18,18 l-18,-18 z" fill="#ffffff" stroke="%s" stroke-width="3"/>'
                 % (810, y - 18, GREY))
        o.append(text(848, y + 9, name, 28, weight="bold"))
        o.append(text(848, y + 48, offer, 24, MUTED, style="italic"))
        o.append(tick(848 + 12, y + 92))
        o.append(text(890, y + 101, "packs openssl v3", 25, "#1f7a45", "bold"))
    o.append(text(1000, 820, "Packs what is named", 30, weight="bold", anchor="middle"))
    o.append(text(1000, 862, "what a tools release offers", 25, MUTED, anchor="middle"))
    o.append(text(1000, 894, "is not what a wall takes", 25, MUTED, anchor="middle"))

    o.append(arrow(1274, 560, 1392, 560))

    o.append(panel(1400, 192, 540, 868, "#f6f7f9"))
    o.append(badge(1456, 248, 3, "#4a5261"))
    o.append(text(1504, 260, "The wall", 34, weight="bold"))
    g = Iso(1600, 400, 34)
    g.wall(0, 0, 0, "blue", "v7", 38)
    o += g.out
    for i, s_ in enumerate(("openssl v3", "curl v8", "zlib v1")):
        o.append(chip((1532, 1690, 1828)[i], 640, s_))
    o.append(text(1670, 820, "The same open source", 30, weight="bold", anchor="middle"))
    o.append(text(1670, 862, "before and after", 25, MUTED, anchor="middle"))
    o.append(text(1670, 894, "a build-tools upgrade", 25, MUTED, anchor="middle"))
    write(path, o)


def scale(path):
    o = list(HEAD)
    o.append(text(80, 95, "Three sizes of open source", 52, weight="bold"))
    o.append(text(80, 145, "The gate and the test work on one brick or one group at a time. "
                           "The supported set is everything that has passed.", 26, MUTED))

    o.append(panel(60, 192, 540, 640, "#f6f7f9"))
    o.append(badge(116, 248, 1, "#4a5261"))
    o.append(text(164, 260, "One brick", 34, weight="bold"))
    o += brick(330, 440, 34, "openssl 3.0.1", 22)
    o.append(text(330, 640, "One component, one version", 28, weight="bold", anchor="middle"))
    o.append(text(330, 682, "asked for, tested, signed in", 25, MUTED, anchor="middle"))
    o.append(text(330, 714, "and picked by a wall, by version", 25, MUTED, anchor="middle"))

    o.append(panel(730, 192, 540, 640, "#f6f7f9"))
    o.append(badge(786, 248, 2, "#4a5261"))
    o.append(text(834, 260, "A group", 34, weight="bold"))
    o += oss_group(900, 380, 30)
    for i, s_ in enumerate(("curl v8", "openssl v3", "nghttp2 v1", "zlib v1")):
        o.append(chip(1160, 340 + i * 56, s_))
    o.append(text(1000, 640, "Bricks released together", 28, weight="bold", anchor="middle"))
    o.append(text(1000, 682, "each at its own version; tested", 25, MUTED, anchor="middle"))
    o.append(text(1000, 714, "and signed in as one unit", 25, MUTED, anchor="middle"))

    o.append(panel(1400, 192, 540, 640, "#fdf7e6"))
    o.append(badge(1456, 248, 3, "#8a6a00"))
    o.append(text(1504, 260, "The supported set", 34, weight="bold"))
    for r in range(4):
        for c in range(5):
            g = Iso(1470 + c * 92 + (r % 2) * 30, 345 + r * 62, 10)
            g.brick(0, 0, 0, 4, 2, 1.0, "grey")
            o += g.out
    o.append(text(1670, 640, "Hundreds of bricks", 28, weight="bold", anchor="middle"))
    o.append(text(1670, 682, "some at several versions;", 25, MUTED, anchor="middle"))
    o.append(text(1670, 714, "a catalogue walls pick from", 25, MUTED, anchor="middle"))

    o.append('<rect x="60" y="870" width="1880" height="190" rx="18" fill="#ffffff" stroke="#c9d1dc" '
             'stroke-width="2"/>')
    o.append(text(110, 935, "One brick or one group", 28, weight="bold"))
    o.append(text(520, 935, "is what goes through the gate, what is tested, and what a pick list names.", 26, MUTED))
    o.append(text(110, 1015, "The supported set", 28, "#8a6a00", "bold"))
    o.append(text(520, 1015, "is never released or tested as one thing. It grows one brick or group at a time.",
                  26, MUTED))
    write(path, o)


def build_once(path):
    o = list(HEAD)
    o.append(scope(0))
    o.append(text(80, 95, "Approved once; built once by each wall", 52, weight="bold"))
    o.append(text(80, 145, "The OSS Group approves the source. Each wall configures it, builds it, "
                           "and stores the package. It is never built again.", 26, MUTED))

    o.append(panel(60, 192, 420, 816, "#fdf7e6"))
    o.append(badge(116, 248, 1, "#8a6a00"))
    o.append(text(164, 260, "Approved", 34, weight="bold"))
    o += brick(270, 500, 30, "openssl v3", 24)
    o.append(text(270, 690, "Ready for use", 30, weight="bold", anchor="middle"))
    o.append(text(270, 732, "the source, at one version,", 24, MUTED, anchor="middle"))
    o.append(text(270, 764, "consumed, tested, approved", 24, MUTED, anchor="middle"))
    o.append(text(270, 796, "by the OSS Group", 24, MUTED, anchor="middle"))

    rows = ((192, "Vendor wall", "#1f7a45", "#eef8f1",
             (("Configure", "for the SoC ideally,", "the platform at worst"),
              ("Build", "32/64-bit as needed;", "common switches, ideally"),
              ("Store", "opkg package repository", ""),
              ("Use", "into the vendor wall", "from the repository"))),
            (610, "Middleware wall", "#1857a8", "#f1f5fc",
             (("Configure", "for the middleware", ""),
              ("Build", "32/64-bit as needed;", "common switches, ideally"),
              ("Store", "opkg package repository", ""),
              ("Use", "consumed into the", "middleware wall"))))
    for y, name, col, fill, steps in rows:
        o.append(arrow(484, y + 199, 556, y + 199))
        o.append(panel(560, y, 1380, 398, fill))
        o.append(text(600, y + 62, name, 32, col, "bold"))
        for i, (head, l1, l2) in enumerate(steps):
            x = 600 + i * 335
            o.append('<rect x="%d" y="%d" width="295" height="230" rx="16" fill="#ffffff" stroke="%s" '
                     'stroke-width="2.5"/>' % (x, y + 110, col))
            o.append(badge(x + 50, y + 165, i + 1, col))
            o.append(text(x + 96, y + 177, head, 30, weight="bold"))
            o.append(text(x + 24, y + 250, l1, 20, MUTED))
            o.append(text(x + 24, y + 282, l2, 20, MUTED))
            if i < 3:
                o.append(arrow(x + 297, y + 225, x + 333, y + 225))
    o.append(text(1250, 1068, "Never built again: every later release of the wall, and every image, "
                              "uses the stored package.", 26, INK, "bold", anchor="middle"))
    write(path, o)


if __name__ == "__main__":
    out = sys.argv[1]
    life(os.path.join(out, "p17-oss-life.svg"))
    test(os.path.join(out, "p18-oss-test.svg"))
    build(os.path.join(out, "p19-oss-build.svg"))
    scale(os.path.join(out, "p20-oss-scale.svg"))
    build_once(os.path.join(out, "p21-oss-build-once.svg"))
