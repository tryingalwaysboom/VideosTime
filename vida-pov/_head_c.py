import sys, math, json, subprocess, unicodedata
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
from baby3d import render
from sdf_baby import baby

W, H, FPS = 1080, 1920, 30
FD = "/home/claude/fonts/"
INK = (60, 40, 70)
YEL = (255, 212, 80)
BLUE = (110, 170, 255)
PINK = (255, 135, 180)
RED = (255, 80, 100)
GRN = (110, 200, 130)
VD = "/home/claude/videostime/descargas/vida_ep1c/"
OUT = "/home/claude/vida/"

# ---- silencios largos -> recortados (voz mas rapida) ----
RAW = json.load(open(VD + "voz.json"))
_sil = subprocess.run(["ffmpeg", "-hide_banner", "-i", VD + "voz.mp3", "-af", "silencedetect=n=-33dB:d=0.16", "-f", "null", "-"],
                      capture_output=True, text=True).stderr
_s0, _sl = None, []
for ln in _sil.splitlines():
    if "silence_start:" in ln:
        _s0 = float(ln.split("silence_start:")[1])
    elif "silence_end:" in ln and _s0 is not None:
        _sl.append((_s0, float(ln.split("silence_end:")[1].split("|")[0])))
        _s0 = None
RAW_DUR = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", VD + "voz.mp3"],
                               capture_output=True, text=True).stdout)
GAP = 0.09
PAD = 0.05
SEGS = []
_p = 0.0
for a, b in _sl:
    SEGS.append((_p, a + PAD))
    _p = b - PAD
SEGS.append((_p, RAW_DUR))
SEG_OUT = []
_o = 0.0
for a, b in SEGS:
    SEG_OUT.append(_o)
    _o += (b - a) + GAP
VOICE_END = _o - GAP
DUR = round(VOICE_END + 0.4, 2)


def remap(t):
    for (a, b), o in zip(SEGS, SEG_OUT):
        if t < b:
            return o + max(0.0, t - a)
    return VOICE_END


WORDS = []
for w in RAW:
    nw = dict(w)
    nw["inicio"] = remap(max(0.0, w["inicio"] - 0.1))
    nw["fin"] = remap(w["fin"] - 0.04)
    if nw["fin"] < nw["inicio"] + 0.08:
        nw["fin"] = nw["inicio"] + 0.08
    WORDS.append(nw)


def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    return "".join(c for c in s if c.isalnum() and unicodedata.category(c) != "Mn")


def at(word, nth=1, after=0.0):
    n = 0
    for w in WORDS:
        if w["inicio"] >= after and norm(w["p"]) == norm(word):
            n += 1
            if n == nth:
                return w["inicio"]
    raise KeyError(word)


T = {}
T["nota"] = at("nota")
T["suerte"] = at("suerte")
T["suerte2"] = at("suerte", 2)
T["euros"] = at("euros")
T["exp"] = at("experiencia")
T["panal"] = at("pañal")
T["s3"] = at("ni") - 0.05
T["coge"] = at("coge")
T["balon"] = at("balon")
T["s4"] = at("asi") - 0.05
T["padrino"] = at("padrino")
T["tu"] = at("tu")
T["enh"] = at("enhorabuena")
T["s5"] = at("pero") - 0.05
T["mayoria"] = at("mayoria")
T["locura"] = at("locura")
T["pesima"] = at("pesima")
T["s6"] = at("primera") - 0.05
T["meses"] = at("meses")
T["pure"] = at("pure")
T["pizza"] = at("pizza")
T["entera"] = at("entera")
T["s7"] = at("vota") - 0.05
T["comenta"] = at("comenta")
T["likes"] = at("likes")
T["s8"] = at("si", after=T["likes"]) - 0.05
T["paco"] = at("paco")
T["paco2"] = at("paco", 2)
T["muera"] = at("muera")
T["s9"] = at("sigueme") - 0.05
T["madre"] = at("madre")
T["maleta"] = at("maleta")
T["quien"] = at("quien")
T["nose"] = at("no", after=T["quien"])
