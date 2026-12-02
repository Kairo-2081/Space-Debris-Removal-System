"""Plotting style for the CASCADE notebook.

Every chart is drawn as a "technical plate" in the same midnight-and-brass style as
the blog version of this write-up: a rounded dark card, a Bodoni title, brass corner
marks and brass-gradient bars. Import everything with `from cascade_style import *`.
"""
import math
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
from matplotlib import colors as mcolors
from matplotlib import font_manager as fm
from matplotlib.lines import Line2D
from matplotlib.patches import FancyBboxPatch, Rectangle
from matplotlib.ticker import FuncFormatter, NullLocator

__all__ = [
    "math", "np", "plt",
    "BG", "INK", "SOFT", "MUTED", "LINE", "BRASS", "QUIET",
    "DISPLAY", "BODY", "BOLD",
    "plate", "value", "note", "legend", "finish",
]

FONTS = Path(__file__).resolve().parent / "fonts"
DISPLAY = fm.FontProperties(fname=FONTS / "BodoniModa-Medium.ttf")
BODY = fm.FontProperties(fname=FONTS / "Manrope-Regular.ttf")
BOLD = fm.FontProperties(fname=FONTS / "Manrope-SemiBold.ttf")

# The portfolio's design tokens
BG, INK, SOFT, MUTED, LINE = "#14110f", "#ece5d8", "#cbc2b2", "#9d9383", "#2e2923"
BRASS, QUIET = "#cba86b", "#4a443b"

_BRASS_RAMP = mcolors.LinearSegmentedColormap.from_list("brass", ["#8f7040", "#cba86b", "#ead3a0"])
_QUIET_RAMP = mcolors.LinearSegmentedColormap.from_list("quiet", ["#36312b", "#4a443b", "#5e574d"])

plt.rcParams.update({
    "figure.facecolor": "none", "axes.facecolor": "none", "savefig.facecolor": "none",
    "text.color": SOFT, "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
    "axes.edgecolor": LINE, "figure.dpi": 110,
})

try:  # sharp output in Jupyter and on GitHub, without cropping the card
    from IPython import get_ipython
    _ip = get_ipython()
    if _ip is not None:
        _ip.run_line_magic("config", "InlineBackend.figure_formats = ['retina']")
        _ip.run_line_magic("config", "InlineBackend.print_figure_kwargs = {'bbox_inches': None}")
except Exception:
    pass


def plate(title, subtitle=None, size=(9.2, 4.6)):
    """Start a chart framed like the blog's plates: dark rounded card, Bodoni title, brass corners."""
    fig, ax = plt.subplots(figsize=size)
    card = FancyBboxPatch((0.004, 0.006), 0.992, 0.988, boxstyle="round,pad=0,rounding_size=0.022",
                          transform=fig.transFigure, facecolor=BG, edgecolor=LINE, linewidth=0.8, zorder=-10)
    fig.patches.append(card)
    fig.text(0.045, 0.93, title, fontproperties=DISPLAY, fontsize=18, color=INK, va="top")
    if subtitle:
        fig.text(0.045, 0.835, subtitle, fontproperties=BODY, fontsize=9.2, color=MUTED, va="top")
    for x0, y0, dx, dy in ((0.02, 0.965, 0.026, -0.055), (0.98, 0.035, -0.026, 0.055)):
        fig.add_artist(Line2D([x0, x0 + dx], [y0, y0], color=BRASS, linewidth=1, alpha=0.75))
        fig.add_artist(Line2D([x0, x0], [y0, y0 + dy], color=BRASS, linewidth=1, alpha=0.75))
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.tick_params(length=0, pad=7)
    return fig, ax


def value(ax, x, y, text):
    """A number set beside a bar."""
    ax.text(x, y, text, fontproperties=BOLD, fontsize=11.5, color=INK, va="center")


def note(ax, x, y, text):
    """A brass annotation."""
    ax.text(x, y, text, fontproperties=BOLD, fontsize=9, color=BRASS)


def legend(ax):
    leg = ax.legend(frameon=False, prop=BODY, fontsize=9, labelcolor=SOFT, loc="best")
    for text in leg.get_texts():
        text.set_fontproperties(BODY)


def _compact(v, _=None):
    for size, suffix in ((1e9, "B"), (1e6, "M"), (1e3, "k")):
        if v >= size:
            return f"{v / size:g}{suffix}"
    return f"{v:g}"


def _gild(ax):
    """Replace flat bar fills with the blog's brass (or quiet) gradient."""
    xlim, ylim = ax.get_xlim(), ax.get_ylim()
    ramp = np.linspace(0, 1, 256).reshape(1, -1)
    for bar in [p for p in ax.patches if isinstance(p, Rectangle)]:
        fill = mcolors.to_hex(bar.get_facecolor())
        cmap = {BRASS: _BRASS_RAMP, QUIET: _QUIET_RAMP}.get(fill)
        if cmap is None:
            continue
        x0, x1 = sorted((bar.get_x(), bar.get_x() + bar.get_width()))
        y0, y1 = sorted((bar.get_y(), bar.get_y() + bar.get_height()))
        # keep the fill inside the plot area (a log axis puts a bar's zero at minus infinity)
        x0, x1 = max(x0, min(xlim)), min(x1, max(xlim))
        y0, y1 = max(y0, min(ylim)), min(y1, max(ylim))
        if x1 <= x0 or y1 <= y0:
            continue
        image = ax.imshow(ramp, extent=(x0, x1, y0, y1), aspect="auto", cmap=cmap,
                          interpolation="bicubic", zorder=bar.get_zorder())
        image.set_clip_path(Rectangle((x0, y0), x1 - x0, y1 - y0, transform=ax.transData))
        bar.set_facecolor("none")
        bar.set_edgecolor("none")
    ax.set_xlim(xlim); ax.set_ylim(ylim)


def finish(fig, ax, grid="x"):
    """Apply the plate's type and grid, gild the bars, and show the chart."""
    for axis in (ax.xaxis, ax.yaxis):
        if axis.get_scale() == "log":
            axis.set_major_formatter(FuncFormatter(_compact))
            axis.set_minor_locator(NullLocator())
    _gild(ax)
    ax.grid(axis=grid, color=LINE, linestyle=(0, (1, 3)), linewidth=1)
    ax.set_axisbelow(True)
    for label in ax.get_xticklabels() + ax.get_yticklabels():
        label.set_fontproperties(BODY); label.set_fontsize(9.5)
    for label in ax.get_yticklabels():
        label.set_color(SOFT)
    for axis_label in (ax.xaxis.label, ax.yaxis.label):
        axis_label.set_fontproperties(BODY); axis_label.set_fontsize(9.5); axis_label.set_color(MUTED)
    fig.subplots_adjust(top=0.74, bottom=0.15, left=0.27 if grid == "x" else 0.1, right=0.94)
    plt.show()
