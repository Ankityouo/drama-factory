"""Paint the faces in the top-row turnaround views of a character sheet solid black (DRAMA_SYSTEM.md 3.2).

usage (ComfyUI venv python, it has cv2):
  python paint_faces.py IN.png OUT.png [--chin 0.135] [--debug DBG.png]

Layout: top row = 4 full-body panels (front, left profile, right profile, back), bottom row = 3 close-ups.
For the first three top panels: find the person (pixels that differ from the light-grey backdrop), take the head band
from the top of the hair down to the chin (chin = top + CHIN x body height), find the skin pixels in that band and
fill their convex hull (slightly grown) with #000000. The hair around it stays. The back view and the bottom row
are untouched.
"""
import sys

import cv2
import numpy as np


def grid(img):
    """Return (row_split_y, [x0, x1, ...] column edges of the top row)."""
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)
    h, w = g.shape
    # the horizontal divider: a row that is dark across most of the width, in the middle third
    rows = (g < 90).mean(axis=1)
    cand = [y for y in range(int(h * 0.35), int(h * 0.75)) if rows[y] > 0.6]
    if cand:
        split = int(np.median(cand))
    else:  # fallback: the row with the strongest horizontal edge
        e = np.abs(np.diff(g.mean(axis=1)))
        split = int(h * 0.35) + int(np.argmax(e[int(h * 0.35):int(h * 0.75)]))
    top = g[: split - 5]
    cols = (top < 110).mean(axis=0)
    xs = [x for x in range(int(w * 0.1), int(w * 0.95)) if cols[x] > 0.85]
    edges, last = [], -99
    for x in xs:
        if x - last > 20:
            edges.append(x)
        last = x
    if len(edges) != 3:  # fallback: equal quarters
        edges = [w // 4, w // 2, 3 * w // 4]
    return split, [0] + edges + [w]


def paint_panel(img, x0, x1, y1, chin_k, dbg=None):
    panel = img[:y1, x0:x1]
    lab = cv2.cvtColor(panel, cv2.COLOR_BGR2LAB).astype(np.float32)
    # backdrop colour from the panel's top corners
    bg = np.concatenate([lab[5:40, 5:40].reshape(-1, 3), lab[5:40, -40:-5].reshape(-1, 3)]).mean(axis=0)
    diff = np.linalg.norm(lab - bg, axis=2)
    person = (diff > 18).astype(np.uint8)
    person[:, :6] = 0
    person[:, -6:] = 0
    person = cv2.morphologyEx(person, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    ys, xs = np.nonzero(person)
    if len(ys) < 500:
        return False
    top, bottom = ys.min(), ys.max()
    body = bottom - top
    chin = int(top + chin_k * body)
    band = slice(top, chin)
    ycc = cv2.cvtColor(panel, cv2.COLOR_BGR2YCrCb)
    cr, cb, yy = ycc[..., 1].astype(int), ycc[..., 2].astype(int), ycc[..., 0].astype(int)
    if SKIN:  # adaptive: the character's own skin colour from the big front close-up (separates blonde hair)
        cr0, cb0, tol = SKIN
        skin = ((np.abs(cr - cr0) <= tol) & (np.abs(cb - cb0) <= tol + 2) & (yy > 40)).astype(np.uint8)
    else:
        skin = ((cr > 133) & (cr < 180) & (cb > 77) & (cb < 130) & (yy > 45)).astype(np.uint8)
    skin &= person
    m = np.zeros_like(skin)
    m[band] = skin[band]
    # keep only the head column (around the top of the silhouette)
    hx = xs[ys < top + body * 0.05]
    cx = int(np.median(hx)) if len(hx) else (x1 - x0) // 2
    half = int(body * 0.09)
    m[:, : max(0, cx - half)] = 0
    m[:, cx + half:] = 0
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, labels, stats, _ = cv2.connectedComponentsWithStats(m)
    if n <= 1:
        return False
    big = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    keep = np.isin(labels, [i for i in range(1, n) if stats[i, cv2.CC_STAT_AREA] > stats[big, cv2.CC_STAT_AREA] * 0.08])
    pts = np.column_stack(np.nonzero(keep))[:, ::-1].astype(np.int32)
    hull = cv2.convexHull(pts)
    mask = np.zeros(panel.shape[:2], np.uint8)
    cv2.fillConvexPoly(mask, hull, 255)
    grow = max(2, int(body * 0.006))
    mask = cv2.dilate(mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * grow + 1, 2 * grow + 1)))
    panel[mask > 0] = 0
    if dbg is not None:
        cv2.line(dbg, (x0, chin), (x1, chin), (0, 0, 255), 1)
        cv2.line(dbg, (x0, top), (x1, top), (0, 255, 0), 1)
    return True


SKIN = None


def sample_skin(img, split, tol):
    """Median Cr/Cb of the cheeks/nose in the bottom-row front close-up (first bottom panel)."""
    h, w = img.shape[:2]
    pw = w // 3
    ph = h - split
    ycc = cv2.cvtColor(img, cv2.COLOR_BGR2YCrCb)
    reg = ycc[split + int(ph * 0.42): split + int(ph * 0.58), int(pw * 0.38): int(pw * 0.62)].reshape(-1, 3)
    return int(np.median(reg[:, 1])), int(np.median(reg[:, 2])), tol


def main():
    global SKIN
    args = [a for a in sys.argv[1:] if not a.startswith("--") and not a.replace(".", "").isdigit()]
    chin_k = float(sys.argv[sys.argv.index("--chin") + 1]) if "--chin" in sys.argv else 0.135
    src, dst = args[0], args[1]
    img = cv2.imread(src)
    dbg = img.copy() if "--debug" in sys.argv else None
    split, edges = grid(img)
    if "--grid" in sys.argv:  # manual layout for sheets without dark divider lines: --grid SPLIT,X1,X2,X3
        v = [int(x) for x in sys.argv[sys.argv.index("--grid") + 1].split(",")]
        split, edges = v[0], [0] + v[1:] + [img.shape[1]]
    if "--adaptive" in sys.argv:
        tol = int(sys.argv[sys.argv.index("--adaptive") + 1]) if len(sys.argv) > sys.argv.index("--adaptive") + 1 \
            and sys.argv[sys.argv.index("--adaptive") + 1].isdigit() else 7
        SKIN = sample_skin(img, split, tol)
        print("skin Cr/Cb/tol", SKIN)
    done = []
    for i in range(3):
        done.append(paint_panel(img, edges[i] + 4, edges[i + 1] - 4, split - 4, chin_k, dbg))
    cv2.imwrite(dst, img)
    if dbg is not None:
        cv2.imwrite(sys.argv[sys.argv.index("--debug") + 1], dbg)
    print("split", split, "edges", edges, "painted", done)


if __name__ == "__main__":
    main()
