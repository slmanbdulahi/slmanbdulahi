"""Clean geometric redraw of the THIS Somalia mark (same rays, arch and waves as the supplied raster)."""
import math, sys
CX, CY = 757, 862
RAYS = [(90, 820, 112, 120), (63, 770, 118, 132), (44, 770, 118, 134), (24, 720, 118, 132), (4, 745, 118, 132), (-11, 690, 112, 124)]
RIN = 362

# left-half rays measured from the supplied mark: inner end, outer end, inner width, outer width (right half mirrors)
RAYS2 = [((757, 500), (757, 40), 104, 118), ((652, 522), (522, 188), 104, 124), ((532, 604), (268, 296), 100, 124),
         ((442, 716), (150, 556), 96, 118), ((402, 846), (22, 798), 92, 116), ((400, 984), (102, 1042), 70, 96)]


def ray(p0, p1, w0, w1, mx=False):
    (x0, y0), (x1, y1) = p0, p1
    if mx:
        x0, x1 = 2 * CX - x0, 2 * CX - x1
    dx, dy = x1 - x0, y1 - y0; n = math.hypot(dx, dy); px, py = -dy / n, dx / n
    p = [(x0 + px * w0 / 2, y0 + py * w0 / 2), (x1 + px * w1 / 2, y1 + py * w1 / 2), (x1 - px * w1 / 2, y1 - py * w1 / 2), (x0 - px * w0 / 2, y0 - py * w0 / 2)]
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in p) + "Z"

def mirror(d):
    return d  # placeholder

def paths():
    out = []
    for i, (p0, p1, w0, w1) in enumerate(RAYS2):
        out.append(ray(p0, p1, w0, w1))
        if i:
            out.append(ray(p0, p1, w0, w1, True))
    arch = ("M435,1228 V885 C435,800 488,745 560,690 L726,566 Q757,544 788,566 L954,690 C1026,745 1079,800 1079,885 V1228 H941 V900 "
            "C941,842 905,806 860,775 L775,716 Q757,704 739,716 L654,775 C609,806 573,842 573,900 V1228 Z")
    out.append(arch)
    out.append("M138,1382 Q757,1150 1376,1382 Q1366,1388 1352,1386 Q757,1246 162,1386 Q148,1388 138,1382 Z")
    out.append("M243,1455 Q757,1262 1271,1455 Q1262,1461 1250,1459 Q757,1350 264,1459 Q252,1461 243,1455 Z")
    return out

def svg(fill="#0E3D6B", bg=None):
    b = f'<rect width="100%" height="100%" fill="{bg}"/>' if bg else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1514 1480">{b}'
            + "".join(f'<path d="{d}" fill="{fill}"/>' for d in paths()) + "</svg>")

if __name__ == "__main__":
    open(sys.argv[1], "w").write(svg(*(sys.argv[2:] or [])))
