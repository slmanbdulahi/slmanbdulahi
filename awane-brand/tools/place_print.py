#!/usr/bin/env python3
"""Print brand artwork onto a surface in a photo, so it looks printed, not pasted.

The artwork is warped to the surface (flat quad or cylinder), then lit by the photo itself:
each pixel is multiplied by the surface's own brightness relative to its median, which carries
folds, weave, grain and cast shadows onto the ink. A little of the photo's fine texture is added back.

Also recolours a dyed object (e.g. orange fabric -> brand terracotta) inside a polygon.

Used by awane-brand/ai/compose.py; functions:
  recolour(img, poly, target_hex, hue_range=(5, 40), min_sat=0.35)
  print_flat(img, quad, art_rgba, shade=1.0, texture=0.35, opacity=1.0, fit="contain")
  print_cylinder(img, quad, art_rgba, ...)  quad = TL, TR, BR, BL of the visible front of a cylinder
"""
import cv2, numpy as np
from PIL import Image


def _hex(h):
    h = h.lstrip("#"); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32)


def load(path):
    return np.asarray(Image.open(path).convert("RGB")).astype(np.float32)


def save(arr, path, q=93):
    Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).save(path, quality=q)


def _poly_mask(shape, poly, feather=2):
    m = np.zeros(shape[:2], np.uint8)
    cv2.fillPoly(m, [np.int32(poly)], 255)
    m = m.astype(np.float32) / 255
    return cv2.GaussianBlur(m, (0, 0), feather) if feather else m


def recolour(img, poly, target_hex, hue_range=(5, 40), min_sat=0.35):
    """Shift hue/saturation/brightness of strongly dyed pixels inside poly towards target colour,
    keeping each pixel's relative light (folds and shadows stay)."""
    hsv = cv2.cvtColor(img.astype(np.uint8), cv2.COLOR_RGB2HSV).astype(np.float32)
    t = cv2.cvtColor(_hex(target_hex).reshape(1, 1, 3).astype(np.uint8), cv2.COLOR_RGB2HSV)[0, 0].astype(np.float32)
    h, s, v = hsv[..., 0] * 2, hsv[..., 1] / 255, hsv[..., 2]
    sel = ((h >= hue_range[0]) & (h <= hue_range[1]) & (s >= min_sat)).astype(np.float32)
    sel = cv2.GaussianBlur(sel, (0, 0), 1.2) * _poly_mask(img.shape, poly, 3)
    med_v = np.median(v[sel > 0.5]) if (sel > 0.5).any() else 200
    out = hsv.copy()
    out[..., 0] = t[0]
    out[..., 1] = np.clip(t[1] * (s / max(np.median(s[sel > 0.5]), 1e-3)), 0, 255)
    out[..., 2] = np.clip(v * (t[2] / med_v), 0, 255)
    rgb = cv2.cvtColor(out.astype(np.uint8), cv2.COLOR_HSV2RGB).astype(np.float32)
    return img * (1 - sel[..., None]) + rgb * sel[..., None]


def _fit(art, w, h, fit):
    """Pad (contain) or crop (cover) the RGBA art to the target aspect ratio."""
    aw, ah = art.size; r = w / h
    if fit == "stretch":
        return art
    if (aw / ah > r) == (fit == "contain"):
        nh = int(round(aw / r)); canvas = Image.new("RGBA", (aw, nh), (0, 0, 0, 0)); canvas.paste(art, (0, (nh - ah) // 2)); return canvas if fit == "contain" else art
    nw = int(round(ah * r))
    if fit == "contain":
        canvas = Image.new("RGBA", (nw, ah), (0, 0, 0, 0)); canvas.paste(art, ((nw - aw) // 2, 0)); return canvas
    return art.crop(((aw - nw) // 2, 0, (aw - nw) // 2 + nw, ah))


def _shade_map(img, mask, shade, lo=0.25, hi=1.6):
    lum = cv2.cvtColor(img.astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)
    base = cv2.GaussianBlur(lum, (0, 0), 1.0)
    med = np.median(base[mask > 0.5]) if (mask > 0.5).any() else 128
    sm = np.clip(base / max(med, 1), lo, hi)
    tex = lum - cv2.GaussianBlur(lum, (0, 0), 2.5)  # fine weave / grain
    return 1 + shade * (sm - 1), tex


def _composite(img, art_px, alpha, shade, texture, opacity):
    mask = (alpha > 0.02).astype(np.float32)
    sm, tex = _shade_map(img, mask, shade)
    ink = art_px * sm[..., None] + texture * tex[..., None]
    a = np.clip(alpha * opacity, 0, 1)[..., None]
    return img * (1 - a) + ink * a


def print_flat(img, quad, art, shade=1.0, texture=0.35, opacity=1.0, fit="contain"):
    q = np.float32(quad)
    w = int(np.linalg.norm(q[1] - q[0])); h = int(np.linalg.norm(q[3] - q[0]))
    art = _fit(art, w, h, fit)
    A = np.asarray(art).astype(np.float32)
    src = np.float32([[0, 0], [A.shape[1], 0], [A.shape[1], A.shape[0]], [0, A.shape[0]]])
    M = cv2.getPerspectiveTransform(src, q)
    H, W = img.shape[:2]
    px = cv2.warpPerspective(A[..., :3], M, (W, H), flags=cv2.INTER_AREA if A.shape[1] > w else cv2.INTER_CUBIC)
    al = cv2.warpPerspective(A[..., 3] / 255, M, (W, H), flags=cv2.INTER_LINEAR)
    return _composite(img, px, al, shade, texture, opacity)


def print_cylinder(img, quad, art, shade=1.0, texture=0.35, opacity=1.0, span=0.92):
    """quad: TL, TR, BR, BL of the cylinder's visible front (may taper, like a cup).
    The art covers the visible half; columns compress towards the edges (asin mapping)."""
    q = np.float32(quad); H, W = img.shape[:2]
    A = np.asarray(art).astype(np.float32); ah, aw = A.shape[:2]
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
    ytop, ybot = (q[0, 1] + q[1, 1]) / 2, (q[3, 1] + q[2, 1]) / 2
    v = (ys - ytop) / (ybot - ytop)
    xl = q[0, 0] + (q[3, 0] - q[0, 0]) * v; xr = q[1, 0] + (q[2, 0] - q[1, 0]) * v
    u = (xs - (xl + xr) / 2) / ((xr - xl) / 2)           # -1..1 across the visible width
    inside = (v >= 0) & (v <= 1) & (np.abs(u) <= 1)
    ang = np.arcsin(np.clip(u, -1, 1)) / (np.pi / 2)       # -1..1, compressed at edges
    mx = ((ang * span + 1) / 2 * (aw - 1)).astype(np.float32)
    my = (v * (ah - 1)).astype(np.float32)
    px = cv2.remap(A[..., :3], mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT)
    al = cv2.remap(A[..., 3] / 255, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT) * inside
    edge = np.clip((1 - np.abs(u)) * 12, 0, 1) * inside      # soften the silhouette edge
    return _composite(img, px, al * edge, shade, texture, opacity)
