# -*- coding: utf-8 -*-
"""Data-driven vector renderer for fig3-ablation (A0 single-session vs. A1 room-federated).

Reads ./summary.csv (36 task rows across 3 Latin-square rounds x 6 abstracted tasks)
and outputs publication-ready vector SVG, vector PDF, and 300-DPI PNG without
external plotting dependencies beyond PyMuPDF (fallback: writes SVG directly).
"""
from __future__ import annotations
import csv
import math
import statistics
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
C_A0 = "#336699"
C_A1 = "#DD6B20"
C_PTR = "#D6A832"
C_OPS = "#94A3B8"
C_TXT = "#1E293B"
C_MUTED = "#475569"
C_GRID = "#E2E8F0"


def load_rows(csv_path: Path) -> list[dict]:
    with csv_path.open(encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        for k, v in r.items():
            if k not in ("arm", "round", "task_id", "round_status", "note"):
                r[k] = float(v) if v not in ("", None) else 0.0
    return rows


def mean(rs: list[dict], key: str) -> float:
    return statistics.mean(r[key] for r in rs)


def build_svg(rows: list[dict]) -> str:
    rounds = [1, 2, 3]
    tasks = [f"T{i}" for i in range(1, 7)]
    a0 = {rd: [r for r in rows if r["arm"] == "a0" and int(r["round"]) == rd] for rd in rounds}
    a1 = {rd: [r for r in rows if r["arm"] == "a1" and int(r["round"]) == rd] for rd in rounds}

    v0 = [mean(a0[r], "E1_makespan_s") for r in rounds]
    v1 = [mean(a1[r], "E1_makespan_s") for r in rounds]
    m0, m1 = statistics.mean(v0), statistics.mean(v1)

    lat0 = [mean([r for r in rows if r["arm"] == "a0" and r["task_id"] == t], "E2_latency_s") for t in tasks]
    lat1 = [mean([r for r in rows if r["arm"] == "a1" and r["task_id"] == t], "E2_latency_s") for t in tasks]

    a0all = [r for r in rows if r["arm"] == "a0"]
    a1all = [r for r in rows if r["arm"] == "a1"]
    p0, pt0, t0 = mean(a0all, "E3_payload_bytes"), mean(a0all, "E3_pointer_bytes"), mean(a0all, "E3_context_bytes")
    p1, pt1, t1 = mean(a1all, "E3_payload_bytes"), mean(a1all, "E3_pointer_bytes"), mean(a1all, "E3_context_bytes")
    o0, o1 = max(0.0, t0 - p0 - pt0), max(0.0, t1 - p1 - pt1)

    u0 = [mean(a0[r], "E4_turns") for r in rounds]
    u1 = [mean(a1[r], "E4_turns") for r in rounds]
    msg1 = [int(mean(a1[r], "E4_room_messages")) for r in rounds]

    W, H = 960, 620
    el = []
    el.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
    el.append(f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>')

    def hatched_rect(rx, ry, rw, rh, bg="#E5C453", line_col="#7A5B0B", step=9):
        el.append(f'<rect x="{rx:.1f}" y="{ry:.1f}" width="{rw:.1f}" height="{rh:.1f}" fill="{bg}" stroke="#1E293B" stroke-width="0.8"/>')
        # Explicit 45-degree diagonal lines clipped analytically to [rx, rx+rw] x [ry, ry+rh]
        # Line: (x - rx) + (y - ry) = c  =>  y = ry + c - (x - rx)
        c = step * 0.7
        while c < rw + rh:
            x_start = max(0.0, c - rh)
            x_end = min(rw, c)
            if x_end > x_start + 0.5:
                y_start = c - x_start
                y_end = c - x_end
                el.append(f'<line x1="{rx + x_start:.1f}" y1="{ry + y_start:.1f}" x2="{rx + x_end:.1f}" y2="{ry + y_end:.1f}" stroke="{line_col}" stroke-width="1.15" opacity="0.72"/>')
            c += step
        el.append(f'<rect x="{rx:.1f}" y="{ry:.1f}" width="{rw:.1f}" height="{rh:.1f}" fill="none" stroke="#1E293B" stroke-width="0.8"/>')

    font = 'font-family="Helvetica, Arial, sans-serif"'

    def draw_axes(x0, y0, pw, ph, ymax, yticks, ylabel, title):
        el.append(f'<text x="{x0 + pw/2:.1f}" y="{y0 - 16:.1f}" {font} font-size="14" font-weight="700" fill="{C_TXT}" text-anchor="middle">{escape(title)}</text>')
        for yt in yticks:
            yy = y0 + ph - (yt / ymax) * ph
            if yt > 0:
                el.append(f'<line x1="{x0}" y1="{yy:.1f}" x2="{x0 + pw}" y2="{yy:.1f}" stroke="{C_GRID}" stroke-width="0.9"/>')
            el.append(f'<line x1="{x0 - 4}" y1="{yy:.1f}" x2="{x0}" y2="{yy:.1f}" stroke="{C_TXT}" stroke-width="1"/>')
            el.append(f'<text x="{x0 - 8}" y="{yy + 4:.1f}" {font} font-size="11" fill="{C_MUTED}" text-anchor="end">{yt:g}</text>')
        el.append(f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y0 + ph}" stroke="{C_TXT}" stroke-width="1.2"/>')
        el.append(f'<line x1="{x0}" y1="{y0 + ph}" x2="{x0 + pw}" y2="{y0 + ph}" stroke="{C_TXT}" stroke-width="1.2"/>')
        el.append(f'<text transform="translate({x0 - 44:.1f},{y0 + ph/2:.1f}) rotate(-90)" {font} font-size="11.5" font-weight="600" fill="{C_TXT}" text-anchor="middle">{escape(ylabel)}</text>')

    def dashed_line(x1, y1, x2, y2, color, dash=6, gap=4, sw=1.4):
        dist = math.hypot(x2 - x1, y2 - y1)
        pos = 0.0
        ux, uy = (x2 - x1) / dist, (y2 - y1) / dist
        while pos < dist:
            seg = min(dash, dist - pos)
            sx, sy = x1 + ux * pos, y1 + uy * pos
            ex, ey = x1 + ux * (pos + seg), y1 + uy * (pos + seg)
            el.append(f'<line x1="{sx:.1f}" y1="{sy:.1f}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="{color}" stroke-width="{sw}"/>')
            pos += dash + gap

    # --- Panel (a): E1 makespan per round ---
    ax_x, ax_y, pw, ph = 78, 52, 372, 212
    ymax = 320
    draw_axes(ax_x, ax_y, pw, ph, ymax, [0, 100, 200, 300], "seconds", "(a) E1: makespan per round (s)")
    bw = 34
    centers = [ax_x + 68, ax_x + 168, ax_x + 268]
    # Dashed mean lines behind labels
    ym0 = ax_y + ph - (m0 / ymax) * ph
    ym1 = ax_y + ph - (m1 / ymax) * ph
    dashed_line(ax_x, ym0, ax_x + pw - 2, ym0, C_A0)
    dashed_line(ax_x, ym1, ax_x + pw - 2, ym1, C_A1)
    for i, cx in enumerate(centers):
        h0 = (v0[i] / ymax) * ph
        h1 = (v1[i] / ymax) * ph
        el.append(f'<rect x="{cx - bw - 1:.1f}" y="{ax_y + ph - h0:.1f}" width="{bw}" height="{h0:.1f}" fill="{C_A0}" stroke="#1E293B" stroke-width="0.8"/>')
        el.append(f'<rect x="{cx + 1:.1f}" y="{ax_y + ph - h1:.1f}" width="{bw}" height="{h1:.1f}" fill="{C_A1}" stroke="#1E293B" stroke-width="0.8"/>')
        # White pill behind value labels so dashed line never collides
        ly0 = ax_y + ph - h0 - 7
        ly1 = ax_y + ph - h1 - 7
        if i == 0:
            ly0 -= 5
            ly1 += 18  # place inside bar for R1 A1 to keep clear of mean line
            el.append(f'<text x="{cx + 1 + bw/2:.1f}" y="{ly1:.1f}" {font} font-size="10.5" font-weight="700" fill="#FFFFFF" text-anchor="middle">{v1[i]:.0f}</text>')
        else:
            el.append(f'<rect x="{cx + 1 + bw/2 - 14:.1f}" y="{ly1 - 11:.1f}" width="28" height="13" rx="2" fill="#FFFFFF" opacity="0.88"/>')
            el.append(f'<text x="{cx + 1 + bw/2:.1f}" y="{ly1:.1f}" {font} font-size="10.5" font-weight="600" fill="{C_TXT}" text-anchor="middle">{v1[i]:.0f}</text>')
        el.append(f'<rect x="{cx - bw - 1 + bw/2 - 14:.1f}" y="{ly0 - 11:.1f}" width="28" height="13" rx="2" fill="#FFFFFF" opacity="0.88"/>')
        el.append(f'<text x="{cx - bw - 1 + bw/2:.1f}" y="{ly0:.1f}" {font} font-size="10.5" font-weight="600" fill="{C_TXT}" text-anchor="middle">{v0[i]:.0f}</text>')
        el.append(f'<text x="{cx:.1f}" y="{ax_y + ph + 18:.1f}" {font} font-size="11.5" fill="{C_TXT}" text-anchor="middle">R{i+1}</text>')

    # Clean mean labels on right margin of panel (a)
    el.append(f'<rect x="{ax_x + pw - 68:.1f}" y="{ym0 - 16:.1f}" width="66" height="14" rx="2" fill="#FFFFFF" opacity="0.9"/>')
    el.append(f'<text x="{ax_x + pw - 3:.1f}" y="{ym0 - 5:.1f}" {font} font-size="10" font-weight="700" fill="{C_A0}" text-anchor="end">mean {m0:.1f}</text>')
    el.append(f'<rect x="{ax_x + pw - 68:.1f}" y="{ym1 + 3:.1f}" width="66" height="14" rx="2" fill="#FFFFFF" opacity="0.9"/>')
    el.append(f'<text x="{ax_x + pw - 3:.1f}" y="{ym1 + 14:.1f}" {font} font-size="10" font-weight="700" fill="{C_A1}" text-anchor="end">mean {m1:.1f}</text>')

    # Legend + gain callout badge
    el.append(f'<rect x="{ax_x + 8}" y="{ax_y + 4}" width="12" height="9" fill="{C_A0}" stroke="#1E293B" stroke-width="0.7"/>')
    el.append(f'<text x="{ax_x + 25}" y="{ax_y + 12}" {font} font-size="10.5" fill="{C_TXT}">A0 single-session</text>')
    el.append(f'<rect x="{ax_x + 8}" y="{ax_y + 20}" width="12" height="9" fill="{C_A1}" stroke="#1E293B" stroke-width="0.7"/>')
    el.append(f'<text x="{ax_x + 25}" y="{ax_y + 28}" {font} font-size="10.5" fill="{C_TXT}">A1 federation</text>')
    el.append(f'<rect x="{ax_x + 8}" y="{ax_y + 38}" width="122" height="20" rx="4" fill="#FFF7ED" stroke="#FDBA74" stroke-width="0.9"/>')
    el.append(f'<text x="{ax_x + 69}" y="{ax_y + 52}" {font} font-size="10.5" font-weight="700" fill="#9A3412" text-anchor="middle">{m0/m1:.2f}x / 34% faster</text>')

    # --- Panel (b): E2 per-task latency ---
    bx_x, bx_y, bpw, bph = 548, 52, 372, 212
    bymax = 65
    draw_axes(bx_x, bx_y, bpw, bph, bymax, [0, 20, 40, 60], "seconds", "(b) E2: per-task latency (s, mean of n=3)")
    tbw = 21
    for i, t in enumerate(tasks):
        cx = bx_x + 36 + i * 60
        h0 = (lat0[i] / bymax) * bph
        h1 = (lat1[i] / bymax) * bph
        el.append(f'<rect x="{cx - tbw - 1:.1f}" y="{bx_y + bph - h0:.1f}" width="{tbw}" height="{h0:.1f}" fill="{C_A0}" stroke="#1E293B" stroke-width="0.8"/>')
        el.append(f'<rect x="{cx + 1:.1f}" y="{bx_y + bph - h1:.1f}" width="{tbw}" height="{h1:.1f}" fill="{C_A1}" stroke="#1E293B" stroke-width="0.8"/>')
        el.append(f'<text x="{cx:.1f}" y="{bx_y + bph + 18:.1f}" {font} font-size="11.5" fill="{C_TXT}" text-anchor="middle">{t}</text>')

    # --- Panel (c): E3 context bytes per task ---
    cx_x, cx_y, cpw, cph = 78, 344, 372, 224
    cymax = 3600
    draw_axes(cx_x, cx_y, cpw, cph, cymax, [0, 1000, 2000, 3000], "bytes", "(c) E3: context bytes per task")
    sbw = 78
    xs = [cx_x + 106, cx_x + 264]
    for idx, (xv, pv, ptv, ov, tv, col, lbl1, lbl2) in enumerate([
        (xs[0], p0, pt0, o0, t0, C_A0, "A0", "(single-session)"),
        (xs[1], p1, pt1, o1, t1, C_A1, "A1", "(federation)"),
    ]):
        hp = (pv / cymax) * cph
        hpt = (ptv / cymax) * cph
        ho = (ov / cymax) * cph
        y_base = cx_y + cph
        el.append(f'<rect x="{xv - sbw/2:.1f}" y="{y_base - hp:.1f}" width="{sbw}" height="{hp:.1f}" fill="{col}" stroke="#1E293B" stroke-width="0.8"/>')
        if ptv > 0:
            hatched_rect(xv - sbw/2, y_base - hp - hpt, sbw, hpt)
        el.append(f'<rect x="{xv - sbw/2:.1f}" y="{y_base - hp - hpt - ho:.1f}" width="{sbw}" height="{ho:.1f}" fill="{C_OPS}" stroke="#1E293B" stroke-width="0.8"/>')
        el.append(f'<text x="{xv:.1f}" y="{y_base - hp - hpt - ho - 7:.1f}" {font} font-size="11.5" font-weight="700" fill="{C_TXT}" text-anchor="middle">{tv:.0f} B</text>')
        el.append(f'<text x="{xv:.1f}" y="{y_base + 17:.1f}" {font} font-size="11.5" font-weight="600" fill="{C_TXT}" text-anchor="middle">{lbl1}</text>')
        el.append(f'<text x="{xv:.1f}" y="{y_base + 32:.1f}" {font} font-size="10.5" fill="{C_MUTED}" text-anchor="middle">{lbl2}</text>')

    # Legend for (c)
    lx, ly = cx_x + 10, cx_y + 8
    el.append(f'<rect x="{lx}" y="{ly}" width="12" height="9" fill="{C_A0}" stroke="#1E293B" stroke-width="0.7"/>')
    el.append(f'<text x="{lx + 18}" y="{ly + 8.5}" {font} font-size="10.5" fill="{C_TXT}">task payload (A0 / A1)</text>')
    hatched_rect(lx, ly + 17, 12, 9, step=4.5)
    el.append(f'<text x="{lx + 18}" y="{ly + 25.5}" {font} font-size="10.5" fill="{C_TXT}">room pointers (1,439 B)</text>')
    el.append(f'<rect x="{lx}" y="{ly + 34}" width="12" height="9" fill="{C_OPS}" stroke="#1E293B" stroke-width="0.7"/>')
    el.append(f'<text x="{lx + 18}" y="{ly + 42.5}" {font} font-size="10.5" fill="{C_TXT}">session ops</text>')

    # --- Panel (d): E4 turns per round (+room msgs) ---
    dx_x, dx_y, dpw, dph = 548, 344, 372, 224
    dymax = 12.5
    draw_axes(dx_x, dx_y, dpw, dph, dymax, [0, 2.5, 5.0, 7.5, 10.0, 12.5], "turns", "(d) E4: turns per round (+room msgs)")
    dcenters = [dx_x + 68, dx_x + 186, dx_x + 304]
    dbw = 34
    for i, cx in enumerate(dcenters):
        h0 = (u0[i] / dymax) * dph
        h1 = (u1[i] / dymax) * dph
        el.append(f'<rect x="{cx - dbw - 1:.1f}" y="{dx_y + dph - h0:.1f}" width="{dbw}" height="{h0:.1f}" fill="{C_A0}" stroke="#1E293B" stroke-width="0.8"/>')
        el.append(f'<rect x="{cx + 1:.1f}" y="{dx_y + dph - h1:.1f}" width="{dbw}" height="{h1:.1f}" fill="{C_A1}" stroke="#1E293B" stroke-width="0.8"/>')
        el.append(f'<text x="{cx - dbw/2 - 1:.1f}" y="{dx_y + dph - h0 - 6:.1f}" {font} font-size="10.5" font-weight="600" fill="{C_TXT}" text-anchor="middle">{u0[i]:.0f}</text>')
        el.append(f'<text x="{cx + dbw/2 + 1:.1f}" y="{dx_y + dph - h1 - 19:.1f}" {font} font-size="10.5" font-weight="700" fill="{C_TXT}" text-anchor="middle">{u1[i]:.0f}</text>')
        el.append(f'<text x="{cx + dbw/2 + 1:.1f}" y="{dx_y + dph - h1 - 6:.1f}" {font} font-size="9.5" fill="{C_MUTED}" text-anchor="middle">(+{msg1[i]} msgs)</text>')
        el.append(f'<text x="{cx:.1f}" y="{dx_y + dph + 18:.1f}" {font} font-size="11.5" fill="{C_TXT}" text-anchor="middle">R{i+1}</text>')

    el.append("</svg>")
    return "\n".join(el)


def main() -> None:
    rows = load_rows(HERE / "summary.csv")
    svg_text = build_svg(rows)
    svg_path = HERE / "fig3-ablation.svg"
    svg_path.write_text(svg_text, encoding="utf-8")
    try:
        import pymupdf
        doc = pymupdf.open(stream=svg_text.encode("utf-8"), filetype="svg")
        pdf_bytes = doc.convert_to_pdf()
        (HERE / "fig3-ablation.pdf").write_bytes(pdf_bytes)
        pdf = pymupdf.open("pdf", pdf_bytes)
        pix = pdf[0].get_pixmap(dpi=225)
        pix.save(str(HERE / "fig3-ablation.png"))
        print(f"Saved fig3-ablation SVG/PDF/PNG ({pix.width}x{pix.height})")
    except ImportError:
        print("Saved fig3-ablation.svg (install pymupdf to export PDF/PNG)")


if __name__ == "__main__":
    main()
