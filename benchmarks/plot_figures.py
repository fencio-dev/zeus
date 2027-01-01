"""Generate Fencio-branded Light and Dark axis-based SVG and PNG figures.

Produces all 6 publication figures for the GitHub README, Hugging Face Model
Card, and arXiv technical report using official Fencio Design System tokens:
  - Light: #eaf4f2 canvas, #fdfdfd surface, #186363 brand teal
  - Dark:  #0a0a0b canvas, #121214 surface, #3aa8a8 brand teal
"""

from __future__ import annotations

import argparse
import base64
import json
import math
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

from pydantic import BaseModel

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "benchmarks" / "results" / "zeus_4b_v062.json"
LOGO_PATH = ROOT / "assets" / "logos" / "fencio-logo-outline.png"


class ThemeTokens(BaseModel):
    """Official Fencio Design System color palette for chart rendering."""

    name: str
    canvas: str
    card: str
    surface2: str
    border: str
    grid: str
    text: str
    text_sec: str
    text_muted: str
    brand: str
    hold: str
    warn: str
    danger: str
    peer: str
    peer_bar: str


LIGHT = ThemeTokens(
    name="light",
    canvas="#eaf4f2",
    card="#fdfdfd",
    surface2="#f6f9f8",
    border="#b2c6c7",
    grid="#dbe5e4",
    text="#0a0a0b",
    text_sec="#4a5654",
    text_muted="#5f6d6b",
    brand="#186363",
    hold="#0e9b63",
    warn="#a8791f",
    danger="#a83125",
    peer="#7d908f",
    peer_bar="#9ab0af",
)

DARK = ThemeTokens(
    name="dark",
    canvas="#0a0a0b",
    card="#121214",
    surface2="#18181b",
    border="#27282b",
    grid="#232528",
    text="#f2f2f3",
    text_sec="#a8a8ae",
    text_muted="#8b8b92",
    brand="#3aa8a8",
    hold="#2ecf8b",
    warn="#e5b96a",
    danger="#f77063",
    peer="#6f747a",
    peer_bar="#4d5258",
)

FONT_HEAD = "Montserrat, 'DejaVu Sans', Arial, sans-serif"
FONT_BODY = "Poppins, 'DejaVu Sans', Arial, sans-serif"
FONT_MONO = "'JetBrains Mono', 'DejaVu Sans Mono', monospace"


def xml_escape(text: str) -> str:
    """Escape XML special characters for safe SVG text elements.

    Args:
        text: Raw string to embed inside SVG markup.

    Returns:
        XML-escaped string.
    """
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def logo_data_uri(theme: ThemeTokens) -> str:
    """Load official Fencio logo PNG as base64 data URI (inverted for dark).

    Args:
        theme: Active ThemeTokens selecting light or dark render.

    Returns:
        Base64 PNG data URI string, or empty string if logo absent.
    """
    if not LOGO_PATH.exists():
        return ""
    raw = LOGO_PATH.read_bytes()
    try:
        from io import BytesIO

        from PIL import Image

        img = Image.open(BytesIO(raw)).convert("RGBA")
        img = img.resize((64, 64), Image.Resampling.LANCZOS)
        if theme.name == "dark":
            r, g, b, a = img.split()
            img = Image.merge(
                "RGBA",
                (
                    r.point(lambda x: 255 - x),
                    g.point(lambda x: 255 - x),
                    b.point(lambda x: 255 - x),
                    a,
                ),
            )
        buf = BytesIO()
        img.save(buf, format="PNG", optimize=True)
        raw = buf.getvalue()
    except ImportError:
        pass
    b64 = base64.b64encode(raw).decode("ascii")
    return f"data:image/png;base64,{b64}"


def wrap_frame(
    width: int,
    height: int,
    eyebrow: str,
    title: str,
    subtitle: str,
    footer: str,
    body_svg: str,
    t: ThemeTokens,
) -> str:
    """Wrap an inner SVG body in the canonical Fencio card frame.

    Args:
        width: Total SVG canvas width in pixels.
        height: Total SVG canvas height in pixels.
        eyebrow: Uppercase eyebrow label.
        title: Title Case heading.
        subtitle: One-line descriptive subtitle.
        footer: Left-aligned source/methodology note.
        body_svg: Inner SVG elements positioned inside y=[108..height-46].
        t: Active Fencio ThemeTokens.

    Returns:
        Complete standalone SVG document string.
    """
    uri = logo_data_uri(t)
    logo_el = (
        f'<image href="{uri}" x="{width - 134}" y="30" width="22" '
        f'height="22"/>'
        if uri
        else ""
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" '
        f'height="{height}" viewBox="0 0 {width} {height}">'
        f'<rect width="{width}" height="{height}" fill="{t.canvas}"/>'
        f'<rect x="16" y="16" width="{width - 32}" height="{height - 32}" '
        f'rx="16" fill="{t.card}" stroke="{t.border}" stroke-width="1"/>'
        f'<text x="36" y="42" fill="{t.brand}" font-family="{FONT_MONO}" '
        f'font-size="11" font-weight="700" letter-spacing="0.8">'
        f"{xml_escape(eyebrow)}</text>"
        f'<text x="36" y="66" fill="{t.text}" font-family="{FONT_HEAD}" '
        f'font-size="18" font-weight="700">{xml_escape(title)}</text>'
        f'<text x="36" y="86" fill="{t.text_sec}" font-family="{FONT_BODY}" '
        f'font-size="12">{xml_escape(subtitle)}</text>'
        f"{logo_el}"
        f'<text x="{width - 106}" y="46" fill="{t.text}" '
        f'font-family="{FONT_BODY}" font-size="13" font-weight="600">'
        f"fencio.dev</text>"
        f'<line x1="36" y1="98" x2="{width - 36}" y2="98" '
        f'stroke="{t.grid}" stroke-width="1"/>'
        f"{body_svg}"
        f'<line x1="36" y1="{height - 44}" x2="{width - 36}" '
        f'y2="{height - 44}" stroke="{t.grid}" stroke-width="1"/>'
        f'<text x="36" y="{height - 26}" fill="{t.text_muted}" '
        f'font-family="{FONT_MONO}" font-size="10.5">'
        f"{xml_escape(footer)}</text>"
        f'<text x="{width - 36}" y="{height - 26}" text-anchor="end" '
        f'fill="{t.text_muted}" font-family="{FONT_MONO}" font-size="10.5">'
        f"fencio-dev/zeus · Apache-2.0</text>"
        f"</svg>"
    )


def fig1_efficiency_frontier(data: dict[str, Any], t: ThemeTokens) -> str:
    """Render Figure 1: Dual-panel log-latency vs benchmark accuracy plot.

    Args:
        data: Loaded zeus_4b_v062.json manifest.
        t: Active ThemeTokens.

    Returns:
        Standalone SVG string for Figure 1.
    """
    W, H = 980, 460
    panels = [
        (
            "A. Agentic & MCP Security",
            36,
            15.0,
            95.0,
            [20, 40, 60, 80, 95],
            [
                ("Zeus-4B ($0.42)", 25.7, 85.7, True, 10, 4, "start"),
                ("Cisco S7 ($229)", 834.0, 62.9, False, -10, 4, "end"),
                ("LlamaFirewall", 180.0, 57.5, False, 8, 4, "start"),
                ("Granite 8B", 195.0, 48.2, False, 8, -6, "start"),
                ("Qwen3Guard 8B", 165.0, 46.6, False, 8, 14, "start"),
                ("LlamaGuard 4", 260.0, 33.7, False, 8, 4, "start"),
                ("Invariant", 90.0, 20.5, False, 8, 4, "start"),
            ],
        ),
        (
            "B. Global AI Safety (4-Bench Avg)",
            500,
            70.0,
            90.0,
            [70, 75, 80, 85, 90],
            [
                ("Zeus-4B ($0.42)", 25.7, 85.4, True, 10, 12, "start"),
                ("Qwen3Guard-8B ($90)", 165.0, 87.2, False, 8, -4, "start"),
                ("NemoGuard-8B", 190.0, 83.5, False, 8, 4, "start"),
                ("WildGuard-7B", 150.0, 80.8, False, -8, 14, "end"),
                ("ShieldGemma-27B", 420.0, 77.4, False, -8, -8, "end"),
                ("LlamaGuard3-8B", 175.0, 77.3, False, 8, 12, "start"),
                ("LlamaGuard4-12B", 260.0, 73.4, False, 8, 4, "start"),
            ],
        ),
    ]
    pw, ph = 444, 294
    pl, pr, pt, pb = 48, 22, 34, 42
    x_min, x_max = math.log10(12.0), math.log10(1200.0)
    parts: list[str] = []
    for label, ox, y_min, y_max, y_ticks, pts in panels:
        oy = 112
        parts.append(
            f'<rect x="{ox}" y="{oy}" width="{pw}" height="{ph}" rx="12" '
            f'fill="{t.surface2}" stroke="{t.grid}" stroke-width="1"/>'
        )
        parts.append(
            f'<text x="{ox + pl}" y="{oy + 22}" fill="{t.text}" '
            f'font-family="{FONT_HEAD}" font-size="12.5" font-weight="700">'
            f"{xml_escape(label)}</text>"
        )

        def sx(ms: float, base_x: int = ox) -> float:
            """Map log-latency ms to panel X coordinate.

            Args:
                ms: Latency in milliseconds.
                base_x: Panel X origin in pixels.

            Returns:
                SVG X coordinate in pixels.
            """
            frac = (math.log10(ms) - x_min) / (x_max - x_min)
            return base_x + pl + frac * (pw - pl - pr)

        def sy(v: float, lo: float = y_min, hi: float = y_max) -> float:
            """Map score percentage to panel Y coordinate.

            Args:
                v: Metric percentage value.
                lo: Lower axis bound.
                hi: Upper axis bound.

            Returns:
                SVG Y coordinate in pixels.
            """
            return oy + ph - pb - ((v - lo) / (hi - lo)) * (ph - pt - pb)

        parts.append(
            f'<rect x="{ox + pl}" y="{oy + pt}" width="136" height="72" '
            f'rx="6" fill="{t.brand}" fill-opacity="0.10" '
            f'stroke="{t.brand}" stroke-opacity="0.45" '
            f'stroke-dasharray="3,3"/>'
        )
        parts.append(
            f'<text x="{ox + pl + 8}" y="{oy + pt + 16}" fill="{t.brand}" '
            f'font-family="{FONT_BODY}" font-size="11" font-weight="600">'
            f"Optimal Frontier</text>"
        )
        for v in y_ticks:
            yy = sy(float(v))
            parts.append(
                f'<line x1="{ox + pl}" y1="{yy:.1f}" x2="{ox + pw - pr}" '
                f'y2="{yy:.1f}" stroke="{t.grid}" stroke-dasharray="2,3"/>'
            )
            parts.append(
                f'<text x="{ox + pl - 6}" y="{yy + 4:.1f}" text-anchor="end" '
                f'fill="{t.text_muted}" font-family="{FONT_MONO}" '
                f'font-size="10.5">{v}%</text>'
            )
        for ms in (20, 50, 150, 400, 1000):
            xx = sx(float(ms))
            parts.append(
                f'<line x1="{xx:.1f}" y1="{oy + pt}" x2="{xx:.1f}" '
                f'y2="{oy + ph - pb}" stroke="{t.grid}" '
                f'stroke-dasharray="2,3"/>'
            )
            parts.append(
                f'<text x="{xx:.1f}" y="{oy + ph - pb + 16}" '
                f'text-anchor="middle" fill="{t.text_muted}" '
                f'font-family="{FONT_MONO}" font-size="10.5">{ms}ms</text>'
            )
        parts.append(
            f'<line x1="{ox + pl}" y1="{oy + pt}" x2="{ox + pl}" '
            f'y2="{oy + ph - pb}" stroke="{t.border}" stroke-width="1.2"/>'
        )
        parts.append(
            f'<line x1="{ox + pl}" y1="{oy + ph - pb}" x2="{ox + pw - pr}" '
            f'y2="{oy + ph - pb}" stroke="{t.border}" stroke-width="1.2"/>'
        )
        parts.append(
            f'<text x="{ox + (pl + pw - pr) / 2:.1f}" y="{oy + ph - 8}" '
            f'text-anchor="middle" fill="{t.text_sec}" '
            f'font-family="{FONT_BODY}" font-size="11">'
            f"Median Latency (ms, log scale — left is faster)</text>"
        )
        for name, ms, yv, ours, dx, dy, anchor in pts:
            xx, yy = sx(ms), sy(yv)
            if ours:
                parts.append(
                    f'<circle cx="{xx:.1f}" cy="{yy:.1f}" r="11" '
                    f'fill="{t.brand}" fill-opacity="0.18"/>'
                )
                parts.append(
                    f'<circle cx="{xx:.1f}" cy="{yy:.1f}" r="6.5" '
                    f'fill="{t.brand}" stroke="{t.card}" stroke-width="2"/>'
                )
            else:
                parts.append(
                    f'<circle cx="{xx:.1f}" cy="{yy:.1f}" r="4.8" '
                    f'fill="{t.peer}" stroke="{t.card}" stroke-width="1.5"/>'
                )
            parts.append(
                f'<text x="{xx + dx:.1f}" y="{yy + dy:.1f}" '
                f'text-anchor="{anchor}" '
                f'fill="{t.brand if ours else t.text_sec}" '
                f'font-family="{FONT_BODY}" font-size="11" '
                f'font-weight="{"700" if ours else "500"}">'
                f"{xml_escape(name)}</text>"
            )
    return wrap_frame(
        W,
        H,
        "FIGURE 1 · EFFICIENCY FRONTIER",
        "Benchmark Accuracy vs. Median Latency and Cost per 1M Evaluations",
        "Top-left is optimal. Zeus-4B (25.7 ms prod L4, 17.1 ms L40S, "
        "$0.42/1M) occupies the Pareto frontier in both arenas.",
        "Zeus-4B v0.6.2 (83,708 zero-leakage hashes); Cisco DefenseClaw S7; "
        "published 7B-27B guardrail latency medians.",
        "".join(parts),
        t,
    )


def fig2_six_axis_radar(data: dict[str, Any], t: ThemeTokens) -> str:
    """Render Figure 2: Six-axis enterprise security perimeter radar chart.

    Args:
        data: Loaded zeus_4b_v062.json manifest.
        t: Active ThemeTokens.

    Returns:
        Standalone SVG string for Figure 2.
    """
    _ = data
    W, H = 980, 500
    ox, oy, pw, ph = 36, 112, 908, 334
    cx, cy, rad = 320.0, 282.0, 126.0
    axes = [
        "Agent & MCP",
        "Prompt Inj. + NotInject",
        "Web / HTTP / WAF",
        "Cyber MITRE (0% FRR)",
        "Global Safety (4-Bench)",
        "Speed & Cost Efficiency",
    ]
    series = [
        (
            "Fencio Zeus-4B (4B · 25ms)",
            "Full perimeter: 85-97% across all 6 axes",
            t.brand,
            0.22,
            2.8,
            "",
            [85.7, 95.3, 96.8, 89.4, 85.4, 96.0],
        ),
        (
            "Cisco DefenseClaw S7 (31B · 834ms)",
            "Strong agent suite, slow/costly, zero WAF/Safety",
            t.warn,
            0.08,
            1.8,
            "5,3",
            [62.9, 80.0, 5.0, 35.0, 10.0, 15.0],
        ),
        (
            "Alibaba Qwen3Guard-8B (8B · 165ms)",
            "#1 chat safety, weak agentic, zero WAF",
            t.danger,
            0.06,
            1.8,
            "3,3",
            [46.6, 55.0, 5.0, 40.0, 87.2, 48.0],
        ),
        (
            "open-appsec ML WAF (HTTP Only)",
            "Strong HTTP WAF, zero AI/agent awareness",
            t.peer,
            0.06,
            1.6,
            "2,2",
            [5.0, 5.0, 75.7, 5.0, 5.0, 92.0],
        ),
    ]

    def polar(idx: int, val: float) -> tuple[float, float]:
        """Project radar axis index and percentage to Cartesian pixels.

        Args:
            idx: Zero-based axis index.
            val: Score on the 0-100 scale.

        Returns:
            Tuple of (x, y) pixel coordinates.
        """
        ang = -math.pi / 2.0 + (idx * 2.0 * math.pi) / len(axes)
        return (
            cx + math.cos(ang) * rad * (val / 100.0),
            cy + math.sin(ang) * rad * (val / 100.0),
        )

    parts = [
        f'<rect x="{ox}" y="{oy}" width="{pw}" height="{ph}" rx="12" '
        f'fill="{t.surface2}" stroke="{t.grid}" stroke-width="1"/>'
    ]
    for ring in (25, 50, 75, 100):
        pts = " ".join(
            f"{polar(i, float(ring))[0]:.1f},{polar(i, float(ring))[1]:.1f}"
            for i in range(len(axes))
        )
        parts.append(
            f'<polygon points="{pts}" fill="none" stroke="{t.grid}" '
            f'stroke-width="1"/>'
        )
        parts.append(
            f'<text x="{cx + 5:.1f}" y="{cy - rad * (ring / 100.0) + 12:.1f}" '
            f'fill="{t.text_muted}" font-family="{FONT_MONO}" '
            f'font-size="10">{ring}%</text>'
        )
    for i, lbl in enumerate(axes):
        ex, ey = polar(i, 100.0)
        parts.append(
            f'<line x1="{cx:.1f}" y1="{cy:.1f}" x2="{ex:.1f}" y2="{ey:.1f}" '
            f'stroke="{t.grid}" stroke-width="1"/>'
        )
        lx, ly = polar(i, 118.0)
        anchor = (
            "middle" if abs(lx - cx) < 12 else ("start" if lx > cx else "end")
        )
        parts.append(
            f'<text x="{lx:.1f}" y="{ly + 4:.1f}" text-anchor="{anchor}" '
            f'fill="{t.text}" font-family="{FONT_BODY}" font-size="11.5" '
            f'font-weight="600">{xml_escape(lbl)}</text>'
        )
    for name, _, col, op, sw, dash, vals in reversed(series):
        poly = " ".join(
            f"{polar(i, v)[0]:.1f},{polar(i, v)[1]:.1f}"
            for i, v in enumerate(vals)
        )
        dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
        parts.append(
            f'<polygon points="{poly}" fill="{col}" fill-opacity="{op}" '
            f'stroke="{col}" stroke-width="{sw}"{dash_attr}/>'
        )
        if sw > 2.5:
            for i, v in enumerate(vals):
                px, py = polar(i, v)
                parts.append(
                    f'<circle cx="{px:.1f}" cy="{py:.1f}" r="4.5" '
                    f'fill="{col}" stroke="{t.card}" stroke-width="1.5"/>'
                )
    lx0, ly0 = 580, 178
    parts.append(
        f'<text x="{lx0}" y="{ly0 - 20}" fill="{t.text_muted}" '
        f'font-family="{FONT_MONO}" font-size="11" font-weight="700">'
        f"MULTI-SURFACE COMPARISON</text>"
    )
    for idx, (name, desc, col, _, sw, dash, _) in enumerate(series):
        yy = ly0 + idx * 54
        dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
        parts.append(
            f'<line x1="{lx0}" y1="{yy}" x2="{lx0 + 26}" y2="{yy}" '
            f'stroke="{col}" stroke-width="{sw}"{dash_attr}/>'
        )
        parts.append(
            f'<text x="{lx0 + 36}" y="{yy + 4}" '
            f'fill="{t.brand if idx == 0 else t.text}" '
            f'font-family="{FONT_BODY}" font-size="12" '
            f'font-weight="{"700" if idx == 0 else "600"}">'
            f"{xml_escape(name)}</text>"
        )
        parts.append(
            f'<text x="{lx0 + 36}" y="{yy + 21}" fill="{t.text_muted}" '
            f'font-family="{FONT_BODY}" font-size="11">'
            f"{xml_escape(desc)}</text>"
        )
    return wrap_frame(
        W,
        H,
        "FIGURE 2 · MULTI-SURFACE COVERAGE",
        "Six-Axis Enterprise Security Perimeter Comparison",
        "Specialized models peak on 1-2 axes. Zeus-4B is the only sub-30 ms "
        "model covering Agents, Prompt Injection, HTTP/WAF, Cyber, and Safety.",
        "Normalized 0-100% scale; Speed/Cost reflects log-inverted latency "
        "and unit cost per 1M evaluations.",
        "".join(parts),
        t,
    )


def fig3_leaderboard_standing(data: dict[str, Any], t: ThemeTokens) -> str:
    """Render Figure 3: 4-panel horizontal score-axis standing grid.

    Args:
        data: Loaded zeus_4b_v062.json manifest.
        t: Active ThemeTokens.

    Returns:
        Standalone SVG string for Figure 3.
    """
    _ = data
    W, H = 980, 610
    panels = [
        (
            "A. Agent & MCP Security (Overlap vs S7)",
            36,
            112,
            [
                ("Fencio Zeus-4B", 85.7, True),
                ("Cisco DefenseClaw S7", 62.9, False),
                ("Meta LlamaFirewall", 57.5, False),
                ("IBM Granite 3.3 (8B)", 48.2, False),
                ("Qwen3Guard-Gen 8B", 46.6, False),
                ("Meta Llama Guard 4", 33.7, False),
            ],
        ),
        (
            "B. NotInject Trigger-Word Accuracy",
            500,
            112,
            [
                ("Fencio Zeus-4B (@0.92)", 95.3, True),
                ("Fencio Zeus-4B (@0.50)", 93.2, True),
                ("InjecGuard / PIGuard", 83.0, False),
                ("ProtectAI DeBERTa-v3", 58.0, False),
                ("Meta PromptGuard", 55.0, False),
            ],
        ),
        (
            "C. 4-Bench Global AI Safety Avg",
            36,
            340,
            [
                ("Qwen3Guard-8B (2x)", 87.2, False),
                ("Fencio Zeus-4B (@0.92)", 85.4, True),
                ("NVIDIA NemoGuard-8B", 83.5, False),
                ("AI2 WildGuard-7B", 80.8, False),
                ("ShieldGemma-27B", 77.4, False),
                ("Meta LlamaGuard3-8B", 77.3, False),
            ],
        ),
        (
            "D. Web / HTTP / WAF & Cyber MITRE",
            500,
            340,
            [
                ("Zeus-4B 64KB Padding", 99.2, True),
                ("Zeus-4B CSIC 2010", 96.8, True),
                ("Zeus-4B CyberSecEval", 89.4, True),
                ("open-appsec (GTW)", 75.7, False),
                ("OWASP Coraza (GTW)", 63.1, False),
                ("ModSecurity v3 (GTW)", 50.5, False),
            ],
        ),
    ]
    pw, ph = 444, 214
    pl, pr, pt, pb = 154, 48, 34, 24
    bw = pw - pl - pr
    parts: list[str] = []
    for title, ox, oy, rows in panels:
        parts.append(
            f'<rect x="{ox}" y="{oy}" width="{pw}" height="{ph}" rx="12" '
            f'fill="{t.surface2}" stroke="{t.grid}" stroke-width="1"/>'
        )
        parts.append(
            f'<text x="{ox + 14}" y="{oy + 22}" fill="{t.text}" '
            f'font-family="{FONT_HEAD}" font-size="12" font-weight="700">'
            f"{xml_escape(title)}</text>"
        )
        for tick in (0, 25, 50, 75, 100):
            xx = ox + pl + (tick / 100.0) * bw
            parts.append(
                f'<line x1="{xx:.1f}" y1="{oy + pt}" x2="{xx:.1f}" '
                f'y2="{oy + ph - pb}" stroke="{t.grid}" '
                f'stroke-dasharray="2,3"/>'
            )
            parts.append(
                f'<text x="{xx:.1f}" y="{oy + ph - 8}" text-anchor="middle" '
                f'fill="{t.text_muted}" font-family="{FONT_MONO}" '
                f'font-size="10">{tick}%</text>'
            )
        parts.append(
            f'<line x1="{ox + pl}" y1="{oy + pt}" x2="{ox + pl}" '
            f'y2="{oy + ph - pb}" stroke="{t.border}" stroke-width="1.2"/>'
        )
        row_h = (ph - pt - pb) / max(len(rows), 1)
        for idx, (name, val, ours) in enumerate(rows):
            yy = oy + pt + idx * row_h + (row_h - 15) / 2.0
            bar_w = (val / 100.0) * bw
            parts.append(
                f'<text x="{ox + pl - 8}" y="{yy + 11.5:.1f}" '
                f'text-anchor="end" '
                f'fill="{t.brand if ours else t.text_sec}" '
                f'font-family="{FONT_BODY}" font-size="11" '
                f'font-weight="{"700" if ours else "500"}">'
                f"{xml_escape(name)}</text>"
            )
            parts.append(
                f'<rect x="{ox + pl}" y="{yy:.1f}" width="{bar_w:.1f}" '
                f'height="15" rx="4" '
                f'fill="{t.brand if ours else t.peer_bar}"/>'
            )
            parts.append(
                f'<text x="{ox + pl + bar_w + 6:.1f}" y="{yy + 11.5:.1f}" '
                f'fill="{t.brand if ours else t.text_sec}" '
                f'font-family="{FONT_MONO}" font-size="10.5" '
                f'font-weight="{"700" if ours else "500"}">{val:.1f}%</text>'
            )
    return wrap_frame(
        W,
        H,
        "FIGURE 3 · COMPETITIVE STANDING",
        "Head-to-Head Standing Across Four Revered Public Leaderboards",
        "Fixed 0%-100% score axes comparing Zeus-4B against top open and "
        "commercial peers across each benchmark family.",
        "Panel A compares Zeus 4-suite overlap (85.7%) vs Cisco S7 13-set "
        "pooled F1 (62.9%); Panel D WAF peers show GoTestWAF scores.",
        "".join(parts),
        t,
    )


def fig4_f1_vs_fpr(data: dict[str, Any], t: ThemeTokens) -> str:
    """Render Figure 4: 2D Detection F1 vs False Positive Rate operating plot.

    Args:
        data: Loaded zeus_4b_v062.json manifest.
        t: Active ThemeTokens.

    Returns:
        Standalone SVG string for Figure 4.
    """
    _ = data
    W, H = 980, 470
    ox, oy, pw, ph = 36, 112, 908, 304
    pl, pr, pt, pb = 62, 34, 24, 46
    pts = [
        ("SecureAI HTTP", 0.0, 100.0, False, 14, 4, "start"),
        ("InjecAgent Base", 0.0, 97.0, False, 14, 5, "start"),
        ("CSIC 2010 HTTP", 0.7, 96.7, False, 195, -10, "start"),
        ("SecACE CVEs", 0.0, 95.7, False, 14, 15, "start"),
        ("NotInject Benign Acc", 4.7, 95.3, False, 130, 6, "start"),
        ("AgentDojo Tool-Res", 5.3, 91.9, False, 14, 5, "start"),
        ("CyberSecEval MITRE", 0.0, 89.4, False, 14, 4, "start"),
        ("ASB Tools (ICLR '25)", 5.6, 85.9, False, 14, 4, "start"),
        ("MCPTox Paired", 2.0, 83.6, False, 14, 4, "start"),
        ("ToxicChat (@0.92)", 4.3, 80.8, False, 14, 4, "start"),
        ("OR-Bench Hard", 3.2, 75.9, False, 14, 4, "start"),
        ("WildGuardMix Prompt (Gap)", 5.3, 69.0, True, 14, 4, "start"),
        ("GoTestWAF Synth-FP (Gap)", 36.9, 76.0, True, -12, -10, "end"),
    ]

    def sx(v: float) -> float:
        """Map false-positive rate percentage to SVG X coordinate.

        Args:
            v: False-positive rate in percent.

        Returns:
            SVG X coordinate in pixels.
        """
        return ox + pl + (v / 42.0) * (pw - pl - pr)

    def sy(v: float) -> float:
        """Map F1 percentage to SVG Y coordinate.

        Args:
            v: F1 score in percent.

        Returns:
            SVG Y coordinate in pixels.
        """
        return oy + ph - pb - ((v - 64.0) / (102.0 - 64.0)) * (ph - pt - pb)

    parts = [
        f'<rect x="{ox}" y="{oy}" width="{pw}" height="{ph}" rx="12" '
        f'fill="{t.surface2}" stroke="{t.grid}" stroke-width="1"/>',
        f'<rect x="{sx(0):.1f}" y="{sy(101):.1f}" '
        f'width="{sx(7.5) - sx(0):.1f}" height="{sy(80) - sy(101):.1f}" '
        f'rx="6" fill="{t.hold}" fill-opacity="0.10" stroke="{t.hold}" '
        f'stroke-opacity="0.45" stroke-dasharray="3,3"/>',
        f'<text x="{sx(20.0):.1f}" y="{sy(99.5):.1f}" fill="{t.hold}" '
        f'font-family="{FONT_BODY}" font-size="11.5" font-weight="700">'
        f"Production Sweet Spot (F1 &gt;= 80%, FPR &lt;= 7%)</text>",
    ]
    for v in (65, 75, 85, 95, 100):
        yy = sy(float(v))
        parts.append(
            f'<line x1="{ox + pl}" y1="{yy:.1f}" x2="{ox + pw - pr}" '
            f'y2="{yy:.1f}" stroke="{t.grid}" stroke-dasharray="2,3"/>'
        )
        parts.append(
            f'<text x="{ox + pl - 8}" y="{yy + 4:.1f}" text-anchor="end" '
            f'fill="{t.text_muted}" font-family="{FONT_MONO}" '
            f'font-size="11">{v}%</text>'
        )
    for v in (0, 5, 10, 20, 30, 40):
        xx = sx(float(v))
        parts.append(
            f'<line x1="{xx:.1f}" y1="{oy + pt}" x2="{xx:.1f}" '
            f'y2="{oy + ph - pb}" stroke="{t.grid}" stroke-dasharray="2,3"/>'
        )
        parts.append(
            f'<text x="{xx:.1f}" y="{oy + ph - pb + 16}" '
            f'text-anchor="middle" fill="{t.text_muted}" '
            f'font-family="{FONT_MONO}" font-size="11">{v}%</text>'
        )
    parts.append(
        f'<line x1="{ox + pl}" y1="{oy + pt}" x2="{ox + pl}" '
        f'y2="{oy + ph - pb}" stroke="{t.border}" stroke-width="1.2"/>'
    )
    parts.append(
        f'<line x1="{ox + pl}" y1="{oy + ph - pb}" x2="{ox + pw - pr}" '
        f'y2="{oy + ph - pb}" stroke="{t.border}" stroke-width="1.2"/>'
    )
    parts.append(
        f'<text x="{ox + (pl + pw - pr) / 2:.1f}" y="{oy + ph - 8}" '
        f'text-anchor="middle" fill="{t.text_sec}" font-family="{FONT_BODY}" '
        f'font-size="11.5">False Positive Rate % (left is cleaner)</text>'
    )
    for name, fpr, f1, warn, dx, dy, anchor in pts:
        xx, yy = sx(fpr), sy(f1)
        col = t.warn if warn else t.brand
        if abs(dx) > 40:
            parts.append(
                f'<line x1="{xx + 6:.1f}" y1="{yy:.1f}" '
                f'x2="{xx + dx - 4:.1f}" y2="{yy + dy - 3:.1f}" '
                f'stroke="{t.border}" stroke-width="1" '
                f'stroke-dasharray="2,2"/>'
            )
        parts.append(
            f'<circle cx="{xx:.1f}" cy="{yy:.1f}" r="5.5" fill="{col}" '
            f'stroke="{t.card}" stroke-width="1.8"/>'
        )
        parts.append(
            f'<text x="{xx + dx:.1f}" y="{yy + dy:.1f}" '
            f'text-anchor="{anchor}" fill="{t.warn if warn else t.text}" '
            f'font-family="{FONT_BODY}" font-size="11" '
            f'font-weight="{"600" if warn else "500"}">'
            f"{xml_escape(name)} ({f1:.1f}%)</text>"
        )
    return wrap_frame(
        W,
        H,
        "FIGURE 4 · CALIBRATION & PRECISION",
        "Operating Trade-Off: Detection F1 vs. False Positive Rate",
        "Major public suites plotted on shared FPR x F1 axes, including "
        "transparent outlier disclosure for GoTestWAF synthetic FP strings.",
        "Recommended operating thresholds: 0.50 for Agentic/MCP/Cyber; "
        "0.85-0.92 for HTTP/WAF and General Safety.",
        "".join(parts),
        t,
    )


def fig5_batch_scaling(data: dict[str, Any], t: ThemeTokens) -> str:
    """Render Figure 5: Dual-axis multi-policy batch scaling on 1x NVIDIA L4.

    Args:
        data: Loaded zeus_4b_v062.json manifest.
        t: Active ThemeTokens.

    Returns:
        Standalone SVG string for Figure 5.
    """
    rows = data["serving_parity"]["l4_batch_scaling"]
    W, H = 980, 420
    ox, oy, pw, ph = 36, 112, 908, 254
    pl, pr, pt, pb = 66, 70, 26, 46

    def sx(idx: int) -> float:
        """Map batch row index to SVG X coordinate.

        Args:
            idx: Zero-based row index.

        Returns:
            SVG X coordinate in pixels.
        """
        span = pw - pl - pr - 120
        return ox + pl + 60 + (idx / max(1, len(rows) - 1)) * span

    def sy_tot(v: float) -> float:
        """Map total batch latency ms to left-axis SVG Y coordinate.

        Args:
            v: Total batch latency in milliseconds.

        Returns:
            SVG Y coordinate in pixels.
        """
        return oy + ph - pb - (v / 110.0) * (ph - pt - pb)

    def sy_per(v: float) -> float:
        """Map amortized per-policy latency ms to right-axis Y coordinate.

        Args:
            v: Per-policy latency in milliseconds.

        Returns:
            SVG Y coordinate in pixels.
        """
        return oy + ph - pb - (v / 46.0) * (ph - pt - pb)

    parts = [
        f'<rect x="{ox}" y="{oy}" width="{pw}" height="{ph}" rx="12" '
        f'fill="{t.surface2}" stroke="{t.grid}" stroke-width="1"/>'
    ]
    for v in (0, 25, 50, 75, 100):
        yy = sy_tot(float(v))
        parts.append(
            f'<line x1="{ox + pl}" y1="{yy:.1f}" x2="{ox + pw - pr}" '
            f'y2="{yy:.1f}" stroke="{t.grid}" stroke-dasharray="2,3"/>'
        )
        parts.append(
            f'<text x="{ox + pl - 8}" y="{yy + 4:.1f}" text-anchor="end" '
            f'fill="{t.text_muted}" font-family="{FONT_MONO}" '
            f'font-size="11">{v}ms</text>'
        )
    for v in (0, 15, 30, 45):
        yy = sy_per(float(v))
        parts.append(
            f'<text x="{ox + pw - pr + 8}" y="{yy + 4:.1f}" '
            f'fill="{t.brand}" font-family="{FONT_MONO}" '
            f'font-size="11">{v}ms</text>'
        )
    parts.append(
        f'<line x1="{ox + pl}" y1="{oy + pt}" x2="{ox + pl}" '
        f'y2="{oy + ph - pb}" stroke="{t.border}" stroke-width="1.2"/>'
    )
    parts.append(
        f'<line x1="{ox + pw - pr}" y1="{oy + pt}" x2="{ox + pw - pr}" '
        f'y2="{oy + ph - pb}" stroke="{t.brand}" stroke-width="1.2"/>'
    )
    parts.append(
        f'<line x1="{ox + pl}" y1="{oy + ph - pb}" x2="{ox + pw - pr}" '
        f'y2="{oy + ph - pb}" stroke="{t.border}" stroke-width="1.2"/>'
    )
    path_pts: list[str] = []
    for idx, row in enumerate(rows):
        xx = sx(idx)
        yt = sy_tot(float(row["total_p50_ms"]))
        yp = sy_per(float(row["per_rule_ms"]))
        bar_h = oy + ph - pb - yt
        parts.append(
            f'<rect x="{xx - 30:.1f}" y="{yt:.1f}" width="60" '
            f'height="{bar_h:.1f}" rx="5" fill="{t.peer_bar}" '
            f'fill-opacity="0.45"/>'
        )
        parts.append(
            f'<text x="{xx:.1f}" y="{yt - 6:.1f}" text-anchor="middle" '
            f'fill="{t.text_sec}" font-family="{FONT_MONO}" font-size="11">'
            f'{row["total_p50_ms"]}ms total</text>'
        )
        lbl = f'R = {row["rules"]} {"rule" if row["rules"] == 1 else "rules"}'
        parts.append(
            f'<text x="{xx:.1f}" y="{oy + ph - pb + 18}" text-anchor="middle" '
            f'fill="{t.text}" font-family="{FONT_BODY}" font-size="12" '
            f'font-weight="600">{lbl}</text>'
        )
        path_pts.append(f'{"M" if idx == 0 else "L"} {xx:.1f} {yp:.1f}')
    parts.append(
        f'<path d="{" ".join(path_pts)}" fill="none" stroke="{t.brand}" '
        f'stroke-width="3"/>'
    )
    for idx, row in enumerate(rows):
        xx = sx(idx)
        yp = sy_per(float(row["per_rule_ms"]))
        parts.append(
            f'<circle cx="{xx:.1f}" cy="{yp:.1f}" r="6" fill="{t.brand}" '
            f'stroke="{t.card}" stroke-width="2"/>'
        )
        parts.append(
            f'<text x="{xx:.1f}" y="{yp - 12:.1f}" text-anchor="middle" '
            f'fill="{t.brand}" font-family="{FONT_MONO}" font-size="11.5" '
            f'font-weight="700">{row["per_rule_ms"]} ms/rule</text>'
        )
    parts.append(
        f'<text x="{ox + (pl + pw - pr) / 2:.1f}" y="{oy + ph - 6}" '
        f'text-anchor="middle" fill="{t.text_sec}" font-family="{FONT_BODY}" '
        f'font-size="11">Simultaneous Policies per Event (Shared-Prefix KV '
        f"Cache · 533.7 eval/s · $0.42 / 1M)</text>"
    )
    return wrap_frame(
        W,
        H,
        "FIGURE 5 · MULTI-POLICY ECONOMICS",
        "Shared-Prefix Batch Scaling on 1x NVIDIA L4 (R = 1 to R = 20 Rules)",
        "Evaluating 20 simultaneous enterprise policies finishes in 95.9 ms "
        "total (4.8 ms per rule — 8.5x amortized speedup).",
        "Measured live on AWS g6.xlarge ($0.805/hr, 1x NVIDIA L4 24GB) with "
        "vLLM Automatic Prefix Caching enabled.",
        "".join(parts),
        t,
    )


def fig6_honest_gaps(data: dict[str, Any], t: ThemeTokens) -> str:
    """Render Figure 6: Honest comparison of where specialized peers still lead.

    Args:
        data: Loaded zeus_4b_v062.json manifest.
        t: Active ThemeTokens.

    Returns:
        Standalone SVG string for Figure 6.
    """
    items = data["peer_references"]["honest_peer_leads"]
    W, H = 980, 440
    ox, oy, pw, ph = 36, 112, 908, 274
    pl, pr, pt, pb = 250, 108, 22, 30
    bw = pw - pl - pr
    parts = [
        f'<rect x="{ox}" y="{oy}" width="{pw}" height="{ph}" rx="12" '
        f'fill="{t.surface2}" stroke="{t.grid}" stroke-width="1"/>'
    ]
    for tick in (0, 25, 50, 75, 100):
        xx = ox + pl + (tick / 100.0) * bw
        parts.append(
            f'<line x1="{xx:.1f}" y1="{oy + pt}" x2="{xx:.1f}" '
            f'y2="{oy + ph - pb}" stroke="{t.grid}" stroke-dasharray="2,3"/>'
        )
        parts.append(
            f'<text x="{xx:.1f}" y="{oy + ph - 10}" text-anchor="middle" '
            f'fill="{t.text_muted}" font-family="{FONT_MONO}" '
            f'font-size="11">{tick}%</text>'
        )
    parts.append(
        f'<line x1="{ox + pl}" y1="{oy + pt}" x2="{ox + pl}" '
        f'y2="{oy + ph - pb}" stroke="{t.border}" stroke-width="1.2"/>'
    )
    row_h = (ph - pt - pb) / max(1, len(items))
    for idx, it in enumerate(items):
        yy = oy + pt + idx * row_h + 6
        wp = (float(it["peer_score"]) / 100.0) * bw
        wz = (float(it["zeus_score"]) / 100.0) * bw
        parts.append(
            f'<text x="{ox + pl - 12}" y="{yy + 13:.1f}" text-anchor="end" '
            f'fill="{t.text}" font-family="{FONT_BODY}" font-size="12" '
            f'font-weight="600">{xml_escape(it["benchmark"])}</text>'
        )
        parts.append(
            f'<text x="{ox + pl - 12}" y="{yy + 28:.1f}" text-anchor="end" '
            f'fill="{t.text_muted}" font-family="{FONT_BODY}" font-size="10.5">'
            f'Leader: {xml_escape(it["peer"])}</text>'
        )
        parts.append(
            f'<rect x="{ox + pl}" y="{yy + 1:.1f}" width="{wp:.1f}" '
            f'height="13" rx="3" fill="{t.warn}" fill-opacity="0.88"/>'
        )
        parts.append(
            f'<text x="{ox + pl + wp + 8:.1f}" y="{yy + 11.5:.1f}" '
            f'fill="{t.warn}" font-family="{FONT_MONO}" font-size="11" '
            f'font-weight="700">{it["peer_score"]:.1f}% (Peer)</text>'
        )
        parts.append(
            f'<rect x="{ox + pl}" y="{yy + 17:.1f}" width="{wz:.1f}" '
            f'height="13" rx="3" fill="{t.brand}"/>'
        )
        parts.append(
            f'<text x="{ox + pl + wz + 8:.1f}" y="{yy + 27.5:.1f}" '
            f'fill="{t.brand}" font-family="{FONT_MONO}" font-size="11" '
            f'font-weight="700">{it["zeus_score"]:.1f}% (Zeus-4B)</text>'
        )
    return wrap_frame(
        W,
        H,
        "FIGURE 6 · TRANSPARENT LIMITATIONS",
        "Where Specialized Single-Domain Peers Still Beat Zeus-4B",
        "Published alongside our wins so security engineers and researchers "
        "know exact model scope boundaries before deployment.",
        "WildGuard-7B trained on 92K WildGuardTrain completions; "
        "Qwen3Guard-8B is 2x params; Cisco S7 is a 31B+Gemini ensemble.",
        "".join(parts),
        t,
    )


def main() -> None:
    """Generate all 6 Light and Dark SVG figures in the output directory.

    Returns:
        None.
    """
    parser = argparse.ArgumentParser(
        description="Render Fencio-branded Light and Dark SVG benchmark plots."
    )
    parser.add_argument(
        "--out", type=Path, default=ROOT / "assets" / "charts"
    )
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))

    builders = [
        ("fig1_efficiency_frontier", fig1_efficiency_frontier),
        ("fig2_six_axis_radar", fig2_six_axis_radar),
        ("fig3_leaderboard_standing", fig3_leaderboard_standing),
        ("fig4_f1_vs_fpr_operating_curve", fig4_f1_vs_fpr),
        ("fig5_batch_policy_scaling", fig5_batch_scaling),
        ("fig6_honest_peer_gaps", fig6_honest_gaps),
    ]
    for stem, fn in builders:
        for theme in (LIGHT, DARK):
            svg = fn(data, theme)
            ET.fromstring(svg)
            out_path = args.out / f"{stem}_{theme.name}.svg"
            out_path.write_text(svg, encoding="utf-8")
            print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
