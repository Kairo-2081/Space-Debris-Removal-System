# /// script
# requires-python = ">=3.11"
# dependencies = ["marimo", "numpy", "matplotlib"]
#
# [tool.marimo.display]
# theme = "system"
# ///
import marimo

__generated_with = "0.26.0"
app = marimo.App(width="medium", app_title="CASCADE: a fleet that sorts, captures and recycles orbital debris")


@app.cell(hide_code=True)
def _():
    import math
    from dataclasses import dataclass
    from pathlib import Path
    import html

    import marimo as mo
    import numpy as np
    import matplotlib
    import matplotlib.pyplot as plt
    from matplotlib import colors as mcolors
    from matplotlib import font_manager as fm
    from matplotlib.patches import Rectangle
    from matplotlib.ticker import FuncFormatter, NullLocator

    return (
        FuncFormatter,
        NullLocator,
        Path,
        Rectangle,
        dataclass,
        fm,
        html,
        math,
        mcolors,
        mo,
        np,
        plt,
    )


@app.cell(hide_code=True)
async def _(
    FuncFormatter,
    NullLocator,
    Path,
    Rectangle,
    fm,
    html,
    mcolors,
    mo,
    np,
    plt,
):
    # Chart and diagram style. Follows the app's light or dark theme; fonts load from the repo.
    RAW = "https://raw.githubusercontent.com/Kairo-2081/Space-Debris-Removal-System/main"
    # Charts are drawn once in light colours, then recoloured for dark mode; the page shows
    # whichever matches the reader's system theme (mo.app_meta().theme can't see "system").
    BG, INK, SOFT, MUTED, LINE = "#ffffff", "#1f2328", "#3d444d", "#59636e", "#d1d9e0"
    BRASS, QUIET = "#8a6424", "#9aa3ad"
    DARK_MAP = {BG: "#181c1a", INK: "#ece5d8", SOFT: "#cbc2b2", MUTED: "#a49a8a", LINE: "#3a3f3c",
                BRASS: "#d2ae6e", QUIET: "#7d776c"}
    _ramp = mcolors.LinearSegmentedColormap.from_list
    RAMPS = {BRASS: ("brass", _ramp("brass", ["#c9ab78", "#a47c3c", "#8a6424"]), _ramp("brass_d", ["#8f7040", "#cba86b", "#ead3a0"])),
             QUIET: ("quiet", _ramp("quiet", ["#e3e7eb", "#c3c9d0", "#9aa3ad"]), _ramp("quiet_d", ["#3a3631", "#555047", "#7d776c"]))}

    async def _font_file(name):
        local = Path(__file__).parent / "fonts" / name if "__file__" in globals() else Path("fonts") / name
        if local.exists():
            return local
        from pyodide.http import pyfetch  # in the browser
        resp = await pyfetch(f"{RAW}/fonts/{name}")
        path = Path("/tmp") / name
        path.write_bytes(await resp.bytes())
        return path

    try:
        DISPLAY = BOLD = fm.FontProperties(fname=await _font_file("Manrope-SemiBold.ttf"))
        BODY = fm.FontProperties(fname=await _font_file("Manrope-Regular.ttf"))
    except Exception:  # no fonts: fall back to matplotlib's default sans
        DISPLAY = BOLD = fm.FontProperties(family="sans-serif", weight="semibold")
        BODY = fm.FontProperties(family="sans-serif")

    plt.rcParams.update({
        "figure.facecolor": "none", "axes.facecolor": "none", "savefig.facecolor": "none",
        "text.color": SOFT, "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
        "axes.edgecolor": LINE, "figure.dpi": 150, "savefig.dpi": 150,
    })


    def plate(title, subtitle=None, size=(9.2, 4.6)):
        fig, ax = plt.subplots(figsize=size)
        fig.text(0.03, 0.95, title, fontproperties=DISPLAY, fontsize=15, color=INK, va="top")
        if subtitle:
            fig.text(0.03, 0.865, subtitle, fontproperties=BODY, fontsize=10, color=MUTED, va="top")
        for spine in ax.spines.values():
            spine.set_visible(False)
        ax.tick_params(length=0, pad=7)
        return fig, ax


    def value(ax, x, y, text):
        ax.text(x, y, text, fontproperties=BOLD, fontsize=12, color=INK, va="center")


    def note(ax, x, y, text, flip=False):
        """An annotation in the accent colour; flip=True sets it to the left of x."""
        ax.text(x, y, text, fontproperties=BOLD, fontsize=10, color=BRASS, ha="right" if flip else "left")


    def legend(ax):
        leg = ax.legend(frameon=True, prop=BODY, fontsize=10, labelcolor=SOFT, loc="best",
                        facecolor=BG, edgecolor=BG, framealpha=0.94, borderpad=0.7)
        for t in leg.get_texts():
            t.set_fontproperties(BODY)


    def _compact(v, _=None):
        for size, suffix in ((1e9, "B"), (1e6, "M"), (1e3, "k")):
            if v >= size:
                return f"{v / size:g}{suffix}"
        return f"{v:g}"


    def _gild(ax):
        xlim, ylim = ax.get_xlim(), ax.get_ylim()
        ramp = np.linspace(0, 1, 256).reshape(1, -1)
        for bar in [p for p in ax.patches if isinstance(p, Rectangle)]:
            ramp_entry = RAMPS.get(mcolors.to_hex(bar.get_facecolor()))
            if ramp_entry is None:
                continue
            cmap = ramp_entry[1]
            x0, x1 = sorted((bar.get_x(), bar.get_x() + bar.get_width()))
            y0, y1 = sorted((bar.get_y(), bar.get_y() + bar.get_height()))
            x0, x1 = max(x0, min(xlim)), min(x1, max(xlim))
            y0, y1 = max(y0, min(ylim)), min(y1, max(ylim))
            if x1 <= x0 or y1 <= y0:
                continue
            img = ax.imshow(ramp, extent=(x0, x1, y0, y1), aspect="auto", cmap=cmap, interpolation="bicubic", zorder=bar.get_zorder())
            img.set_clip_path(Rectangle((x0, y0), x1 - x0, y1 - y0, transform=ax.transData))
            img.cascade_dark = ramp_entry[2]
            bar.set_facecolor("none"); bar.set_edgecolor("none")
        ax.set_xlim(xlim); ax.set_ylim(ylim)


    def finish(fig, ax, grid="x"):
        for axis in (ax.xaxis, ax.yaxis):
            if axis.get_scale() == "log":
                axis.set_major_formatter(FuncFormatter(_compact))
                axis.set_minor_locator(NullLocator())
        _gild(ax)
        ax.grid(axis=grid, color=LINE, linestyle=(0, (1, 3)), linewidth=1)
        ax.set_axisbelow(True)
        for label in ax.get_xticklabels() + ax.get_yticklabels():
            label.set_fontproperties(BODY); label.set_fontsize(10.5)
        for label in ax.get_yticklabels():
            label.set_color(SOFT)
        for axis_label in (ax.xaxis.label, ax.yaxis.label):
            axis_label.set_fontproperties(BODY); axis_label.set_fontsize(10.5); axis_label.set_color(MUTED)
        left = 0.1
        if grid == "x":  # bar charts: make room for the longest category label
            fig.canvas.draw()
            renderer = fig.canvas.get_renderer()
            widest = max((t.get_window_extent(renderer).width for t in ax.get_yticklabels() if t.get_text()), default=0)
            left = min(0.5, max(0.2, (widest + 24) / (fig.dpi * fig.get_figwidth()) + 0.03))
        fig.subplots_adjust(top=0.74, bottom=0.15, left=left, right=0.94)
        light = chart_png(fig)
        chart_to_dark(fig)
        dark = chart_png(fig)
        plt.close(fig)
        return mo.Html(f'<picture><source media="(prefers-color-scheme: dark)" srcset="data:image/png;base64,{dark}">'
                       f'<img src="data:image/png;base64,{light}" alt="" style="width:100%;height:auto;display:block"></picture>')


    def chart_png(fig):
        import base64, io
        buf = io.BytesIO()
        fig.savefig(buf, format="png", dpi=200, transparent=True)
        return base64.b64encode(buf.getvalue()).decode()


    def token_to_dark(c):
        """Map one of the light tokens to its dark twin, keeping alpha."""
        try:
            rgba = mcolors.to_rgba(c)
        except (ValueError, TypeError):
            return c
        twin = DARK_MAP.get(mcolors.to_hex(rgba))
        return mcolors.to_rgba(twin, rgba[3]) if twin else rgba


    def chart_to_dark(fig):
        from matplotlib.collections import Collection
        from matplotlib.image import AxesImage
        from matplotlib.lines import Line2D
        from matplotlib.patches import Patch
        from matplotlib.text import Text
        for a in fig.findobj():
            if isinstance(a, AxesImage) and hasattr(a, "cascade_dark"):
                a.set_cmap(a.cascade_dark)
            elif isinstance(a, Text):
                a.set_color(token_to_dark(a.get_color()))
            elif isinstance(a, Line2D):
                a.set_color(token_to_dark(a.get_color()))
                a.set_markerfacecolor(token_to_dark(a.get_markerfacecolor()))
                a.set_markeredgecolor(token_to_dark(a.get_markeredgecolor()))
            elif isinstance(a, Collection):
                if len(a.get_facecolor()):
                    a.set_facecolor([token_to_dark(tuple(c)) for c in a.get_facecolor()])
                if len(a.get_edgecolor()):
                    a.set_edgecolor([token_to_dark(tuple(c)) for c in a.get_edgecolor()])
            elif isinstance(a, Patch):
                a.set_facecolor(token_to_dark(a.get_facecolor()))
                a.set_edgecolor(token_to_dark(a.get_edgecolor()))


    def diagram(slug, alt, ext="png"):
        dark = f'<source media="(prefers-color-scheme: dark)" srcset="{RAW}/figures/dark/{slug}.png">' if ext == "png" else ""
        return (f'<picture>{dark}<img src="{RAW}/figures/{slug}.{ext}" alt="{html.escape(alt)}" '
                f'style="width:100%;height:auto;margin:8px 0" loading="lazy"></picture>')

    return (
        BRASS,
        LINE,
        QUIET,
        SOFT,
        diagram,
        finish,
        legend,
        note,
        plate,
        value,
    )


@app.cell(hide_code=True)
def _(diagram, mo):
    mo.md(rf"""
    {diagram('cover', 'CASCADE: a fleet that sorts, captures and recycles orbital debris. MechaThon 2026 grand finalist, top 8 of 25. Team Expectro Petroleum.', 'jpg')}

    # CASCADE: a fleet that sorts, captures and recycles orbital debris

    **Team Expectro Petroleum**, grand finalists (top 8 of 25) at **BUET ME MechaThon 2026**.  
    Md. Ruhul Amin (lead), Abrar Sarowar Alve, Dipro Sarker Arnob, Raian Rashid Mayel

    The brief: *break the one-to-one ratio in active debris removal.* Every cleanup spacecraft flown so far has spent nearly all its propellant catching one or two targets. CASCADE is our answer: a fleet of motherships and drones that sorts debris before spending fuel on it, captures only what's worth it, slows tumblers without touching them, takes power from the orbit and fuel from its targets, and recycles what it collects.

    This notebook is the whole project in one place, written up after the competition with the corrections we found when we checked every claim against primary sources. Each calculation runs, so you can change an input and see what moves.

    | Part | Topic | What you can run |
    |:--|:--|:--|
    | 1 | The problem and the architecture | Debris population, impact energy, Δv for orbit changes, eclipse fraction |
    | 2 | Capturing a tumbling object | Yo-yo despin with a weighted tether |
    | 3 | Power and propulsion from debris | Tether voltage and its altitude cost, rocket-equation comparison, the scale of speed changes |
    | 4 | Laser ablation and de-tumbling | Ablation vs light pressure, despin curve and time, ablation depth, a triage router |
    | 5 | What we got wrong, and recycling | Melting points against the solar furnace |

    Raian's parts of the design were the mothership architecture, in-orbit recycling, and laser ablation and de-tumbling. Our own calculations are labelled as such; results from other people's work are credited where they appear.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Part 1: Why removing debris one piece at a time can't win
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    At 11 a.m. on 3 April 2026 the problem statement for MechaThon reached our inboxes. The four of us were in a room on the fourth floor of BUET's Mechanical Engineering building, with six hours to answer it. It came down to one line: **break the one-to-one ratio in active debris removal.**

    Every cleanup spacecraft flown so far has spent nearly all of its propellant catching one or two targets. The brief asked us to design something that doesn't run out after its first catch. This notebook is what we built in response: the design that got us into the grand final (top 8 of 25 teams), the physics behind each part, and the places where we were wrong and only found out later.

    This first part is about the problem. That sounds like the boring part, but it isn't. Most of our good decisions came from reading the numbers carefully, and most of our bad ones came from not doing that.

    ## Where the debris lives

    **Low Earth orbit (LEO)** is the band from about 200 to 2,000 km above the ground. It's where the International Space Station flies, where Earth-imaging and weather satellites sit, and where the large internet constellations are being built. It's crowded because it's useful: close enough for sharp pictures and fast signals, and cheap enough to reach.

    Things in LEO move fast. At 500 km a satellite travels at about **7.6 km/s** and goes round the planet in about **95 minutes**. Two objects in different orbits don't meet at those speeds; they cross at a combined speed. NASA's Orbital Debris Program Office gives **about 10 km/s** as a typical collision speed in LEO, and up to 15 km/s.

    Gravity keeps things in orbit, and very little pulls them out. The only natural cleaner is the thin top of the atmosphere, which slowly drags objects down. That works within years at the bottom of LEO. ESA notes that above about 800 km, drag is so weak that objects generally stay up for many decades.

    ## How much is up there

    ESA's Space Debris Office publishes the most up-to-date public count. These are its figures as of November 2026:

    - **47,450**: objects tracked and catalogued by surveillance networks
    - **~15,800**: of them still working satellites
    - **17,600 t**: total mass of everything in Earth orbit
    - **660+**: break-ups, explosions and collisions so far

    Tracking only sees the big pieces. Radar and telescopes reliably follow objects down to roughly 5–10 cm in LEO. Below that, ESA uses a statistical model called MASTER, and the numbers grow very quickly as size drops:
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #### ▶ Run it: Debris counts by size
    """)


@app.cell
def _(BRASS, QUIET, finish, plate, value):
    _population = {
        "Tracked and catalogued": 47_450,
        "Larger than 10 cm": 68_450,
        "1 cm to 10 cm": 1_500_000,
        "1 mm to 1 cm": 230_000_000,
    }

    def _human(n):
        return f"{n/1e6:g} million" if n >= 1e6 else f"{n:,}"

    _fig, _ax = plate("Each step down in size multiplies the count by 20 to 150",
                      "Estimated objects in Earth orbit, log scale. Source: ESA Space Debris Office, November 2026")
    _labels = list(_population)[::-1]
    _values = [_population[k] for k in _labels]
    _ax.barh(_labels, _values, height=0.56, color=[BRASS if "Tracked" not in k else QUIET for k in _labels])
    _ax.set_xscale("log"); _ax.set_xlim(1e4, 4e9)
    for _i, _v in enumerate(_values):
        value(_ax, _v * 1.3, _i, _human(_v))
    finish(_fig, _ax)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Figure 1.1** Most of the danger can't be seen. The scale is logarithmic: each gridline is ten times the one before it. Source: ESA Space Debris Office, November 2026.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    "Too small to track" doesn't mean harmless. A 1 cm aluminium sphere weighs about 1.4 g. At 10 km/s it carries about **70 kJ**, roughly the energy of 17 g of TNT, delivered to a spot smaller than a coin. That's my own back-of-envelope arithmetic, but it explains why the size classes need different responses:

    | Size | Count (ESA) | What it does | Can we track it? | Realistic response |
    |---|---|---|---|---|
    | Larger than 10 cm | 68,450 | Destroys a satellite and creates a fragment cloud | Mostly | Avoid it; remove the biggest ones |
    | 1–10 cm | 1.5 million | Disables or breaks a satellite | No | Too small to shield against, too many to chase |
    | 1 mm–1 cm | 230 million | Pits, erodes, can puncture | No | Shielding; stop creating more |

    ## Why it keeps growing: Kessler syndrome

    In 1978 NASA scientist Donald Kessler described a feedback loop. Each collision between large objects creates thousands of fragments. Some of those fragments hit other large objects, which creates more fragments. Above a certain density, collisions produce debris faster than the atmosphere removes it, and the population grows even if nobody launches anything else.
    """)


@app.cell(hide_code=True)
def _(diagram, mo):
    mo.md(rf"""
    {diagram('kessler-loop', 'Kessler loop: launches and break-ups add objects; collisions turn large objects into fragments that cause more collisions; atmospheric drag is the only outflow and is weak above 800 km', 'png')}

    **Figure 1.2** The Kessler loop. Mitigation rules shrink the inflow; only removal shrinks the stock of large objects that drives the loop.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ESA's 2025 environment report says this is already happening slowly: even with no further launches, the amount of debris would keep growing, because fragmentation adds objects faster than they re-enter. That changes the question. "Stop making debris" is necessary, but it isn't enough. Someone has to take large objects out.

    ## Four events that made it urgent

    Kessler's paper was a warning. The next four decades turned it into evidence. Most of today's fragment population can be traced to a handful of events, and each one taught the field something different:
    """)


@app.cell(hide_code=True)
def _(diagram, mo):
    mo.md(rf"""
    {diagram('debris-events', "Timeline: 1978 Kessler paper; 2007 Fengyun-1C anti-satellite test with about 3,000 catalogued fragments; 2009 Iridium 33 and Cosmos 2251 collision with about 1,900; 2021 Kosmos 1408 test with over 1,500 and the ISS crew sheltering; 2023 ClearSpace-1's original target hit by debris", 'png')}

    **Figure 1.3** Fengyun-1C and Iridium–Cosmos counts are NASA's catalogued totals as of 2010 (Iridium 33 and Cosmos 2251 combined). Kosmos 1408 is the US State Department's count of trackable pieces. Bar heights are to scale with each other.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    | Event | What happened | What it taught |
    |---|---|---|
    | Fengyun-1C, January 2007 | China destroyed its own weather satellite with a ground-launched missile, creating the worst fragmentation on record | One deliberate act can add thousands of trackable objects in a single day |
    | Iridium 33 and Cosmos 2251, February 2009 | A working communications satellite and a dead Russian one collided over Siberia | Kessler's prediction is not hypothetical: two large objects can meet by accident |
    | Kosmos 1408, November 2021 | Russia destroyed a 1982 intelligence satellite; the ISS crew sheltered in their docked capsules | The risk reaches crewed spaceflight |
    | VESPA, 2023 | The payload adapter chosen as ClearSpace-1's first target was struck by debris | The targets of cleanup missions are themselves being hit |

    NASA's analysis of the first two events is sobering. By 2013, the Fengyun-1C, Iridium 33 and Cosmos 2251 fragments made up about **half of all catalogued objects below 1,000 km**, and they will be with us for decades. Two of the three events weren't accidents. That matters for removal: you can't plan a fleet around how many collisions to expect if the worst events are decisions.

    ## Why rocket stages first

    If you can only remove a few objects a year, which ones? The NASA studies are clear: rank by **mass × collision probability**. Mass matters because a collision's fragment count grows with the mass involved. Probability matters because an object in a crowded band at a busy inclination meets more traffic. Spent upper stages come out on top. They're large, heavy (the H-IIA stage ADRAS-J inspected is about 3 tonnes) and often parked in exactly the most crowded altitudes. A study presented at ESA's 2025 debris conference reached the same conclusion: massive rocket upper stages should be removed first.

    There's a practical bonus for CASCADE. Rocket stages are mostly aluminium structure with simple shapes: cylinders with an attachment ring at one end. That makes them the easiest large objects to wrap, the most useful to recycle, and the best-understood targets for a first generation of chasers.

    It also changes what a "dangerous object" looks like in practice. The everyday defence is **collision avoidance**: operators get warnings of close approaches and fire thrusters to dodge. The first acknowledged manoeuvre to avoid Fengyun-1C debris came in June 2007, when NASA moved its Terra satellite. Avoidance protects working satellites, but it does nothing about two dead objects heading for each other. Neither one can move. That's the collision only removal can prevent.

    ## The rules today: mitigation, not removal

    Space agencies responded mainly with *mitigation* rules, which aim to stop new debris rather than remove old debris:

    - **The 25-year guideline.** For decades the norm, first proposed by NASA, was that a satellite should come down within 25 years of its mission ending. It was a guideline, not a law.
    - **The FCC's five-year rule.** In September 2022 the US Federal Communications Commission shortened that to **five years** for satellites ending their missions in or passing through LEO. It applies to satellites licensed in the US or seeking access to the US market, with a two-year transition period.
    - **Zero Debris.** ESA has gone further, pushing a "zero debris" approach that aims to leave nothing behind at all after a mission.

    These rules matter, but they share a limit. They act on satellites launched *after* the rule. The dead rocket stages and satellites already up there are covered by none of them, and they're the objects with the most mass and the highest collision risk. Mitigation slows the inflow in Figure 2. Only removal shrinks the stock.

    ## What has been tried: two missions, three catches

    The brief gave us two missions as the state of the art. Both succeeded. Both also show why one-at-a-time removal can't keep up.

    | Mission | Flew | Capture method | What it caught | Targets |
    |---|---|---|---|---|
    | RemoveDEBRIS (Surrey Space Centre, SSTL, Airbus and partners) | Launched April 2018, deployed from the ISS at about 405 km | Net (September 2018); tethered harpoon at 20 m/s (February 2019); then a drag sail | A CubeSat it released itself; a target panel on its own 1.5 m boom | Its own |
    | ELSA-d (Astroscale) | Launched March 2021 | Magnetic docking plate (first capture 25 August 2021) | A small client satellite launched with it, carrying a matching plate | Its own |

    These were demonstrations, so every target was cooperative. It was released by the chaser itself, its position was known exactly, and in ELSA-d's case it was built to be caught. Real debris is none of those things. It tumbles, it was never designed to be grabbed, and it's usually in a different orbit from the next piece you want.

    That last point is the one that matters for propellant. Orbits are expensive to change, and some changes cost far more than others:
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #### ▶ Run it: Speed changes for orbit moves
    """)


@app.cell
def _(math):
    MU = 3.986004418e14      # Earth's gravitational parameter, m^3/s^2
    R_E = 6_378_137          # Earth's equatorial radius, m

    def circular_speed(h):
        return math.sqrt(MU / (R_E + h))

    def hohmann_dv(h1, h2):
        r1, r2 = R_E + h1, R_E + h2
        a = (r1 + r2) / 2
        burn1 = math.sqrt(MU * (2 / r1 - 1 / a)) - math.sqrt(MU / r1)
        burn2 = math.sqrt(MU / r2) - math.sqrt(MU * (2 / r2 - 1 / a))
        return abs(burn1) + abs(burn2)

    def plane_change_dv(h, degrees):
        return 2 * circular_speed(h) * math.sin(math.radians(degrees) / 2)

    return MU, R_E, circular_speed, hohmann_dv, plane_change_dv


@app.cell
def _(mo):
    orbit_alt = mo.ui.slider(300, 1200, step=50, value=500, label="Altitude, km", show_value=True)
    orbit_tilt = mo.ui.slider(1, 10, step=0.5, value=5, label="Plane change, degrees", show_value=True)
    mo.hstack([orbit_alt, orbit_tilt], justify="start", gap=2)
    return orbit_alt, orbit_tilt


@app.cell
def _(
    BRASS,
    QUIET,
    circular_speed,
    finish,
    hohmann_dv,
    mo,
    orbit_alt,
    orbit_tilt,
    plane_change_dv,
    plate,
    value,
):
    _h = orbit_alt.value * 1e3
    _moves = {
        "Raise orbit 100 km": hohmann_dv(_h, _h + 100e3),
        "Tilt orbit 1°": plane_change_dv(_h, 1),
        f"Tilt orbit {orbit_tilt.value:g}°": plane_change_dv(_h, orbit_tilt.value),
    }
    _fig, _ax = plate("Changing orbital plane is what drains a chaser",
                      f"Velocity change needed at {orbit_alt.value} km altitude, metres per second")
    _labels = list(_moves)[::-1]
    _vals = [_moves[k] for k in _labels]
    _ax.barh(_labels, _vals, height=0.56, color=[BRASS, BRASS, QUIET])
    for _i, _v in enumerate(_vals):
        value(_ax, _v + max(_vals) * 0.015, _i, f"{_v:.0f}")
    _ax.set_xlim(0, max(_vals) * 1.18)
    mo.vstack([
        mo.md(f"Circular speed at {orbit_alt.value} km: **{circular_speed(_h):,.0f} m/s**. "
              f"A {orbit_tilt.value:g}° plane change costs **{_moves[_labels[0]] / _moves['Raise orbit 100 km']:.0f}×** a 100 km climb."),
        finish(_fig, _ax),
    ])


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Figure 1.4** Moving up or down is cheap. Tilting the orbit to reach a target in another plane is not, because you have to redirect almost the whole 7.6 km/s. Calculated from Δv = 2v·sin(Δi/2) and the Hohmann transfer equations.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    A small chaser might carry a few hundred metres per second of Δv in total. One plane change of a few degrees uses all of it. That's the one-to-one ratio in a single number. The brief named five areas to improve, and each one is a way around that budget:

    | Brief's parameter | Why it matters | What CASCADE does |
    |---|---|---|
    | In-orbit servicing and refuelling | Refill instead of retire | A Power and Supply mothership that refuels drones in orbit |
    | Advanced propulsion | Each kilogram of propellant goes further | Metal plasma thrusters burning aluminium cut from debris (Part 3) |
    | Energy capacity | Power for thrusters, lasers and sensors | Reactor plus solar on motherships; tether generators on drones |
    | Versatile capture | Real debris has no handles | A wrap-around grapple band plus lasers for what can't be grabbed (Parts 2 and 4) |
    | Kinematic tracking | Don't waste fuel on the wrong target | Radar, scanner drones and a single shared triage database |

    ## The number that reframed the problem

    The most useful thing we found that day wasn't a capture technology. It was a set of results from NASA's Orbital Debris Program Office, summarised by J.-C. Liou. Using NASA's long-term environment model, his team simulated 200 years of LEO under different policies. Good compliance with today's disposal rules slows the growth but doesn't stop it. Adding **active removal of about five large objects a year** keeps the population roughly level.
    """)


@app.cell(hide_code=True)
def _(diagram, mo):
    mo.md(rf"""
    {diagram('five-a-year-schematic', 'Schematic after NASA modelling: object count over 200 years rises with mitigation only, rises more slowly with two removals a year, and stays roughly flat with five removals a year', 'png')}

    **Figure 1.5** What NASA's modelling shows, drawn as a shape rather than data. The targets that count are the ones with the highest mass × collision probability: spent rocket stages and dead satellites of a tonne or more.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    That changes the job. You don't need to clear 230 million specks. You need to remove a handful of the heaviest, most dangerous objects every year, and keep doing it for decades without launching a new spacecraft each time. The bottleneck is endurance: how many targets one system can handle before it needs anything from Earth.

    ## Who's trying removal right now

    Since RemoveDEBRIS and ELSA-d, two missions have moved closest to removing real, uncooperative debris. Both are worth knowing in detail, because both still remove one target each:

    | Mission | Target | Status | Capture |
    |---|---|---|---|
    | ADRAS-J (Astroscale, for JAXA) | A Japanese H-IIA upper stage from 2009: about 11 m long, 4 m wide, roughly 3 tonnes | Launched February 2024; flew around the stage and reached about 15 m in November 2024 | None yet; a follow-on, ADRAS-J2, is planned to capture and deorbit it |
    | ClearSpace-1 (ESA, with OHB and ClearSpace) | ESA's own PROBA-1 satellite, 95 kg, launched 2001 | Prime contract of €102 million awarded to OHB in November 2026; launch planned around 2029–2030 | Four robotic arms close around the target |

    ADRAS-J's approach is the most realistic test of what a chaser must do. Starting from hundreds of kilometres away, it navigated using camera angles alone, switched to matching what it saw against a 3D model of the stage, held station at 50 m, flew around the stage, and then moved to about 15 m below the attachment ring where a future mission would grab it. At that point its own collision-avoidance system triggered an **autonomous abort** because of an unexpected change in the stage's relative attitude. That abort is a design success. A chaser that can't back off safely is a collision waiting to happen.

    ClearSpace-1's story shows how fragile one-target missions are. Its original target was a VESPA payload adapter left from a 2013 Vega launch. In 2023 that adapter was itself hit by debris, so ESA switched the mission to PROBA-1. Each mission still clears one object, at a cost of tens of millions of euros. That's the ratio our brief asked us to break.

    ## What a good answer has to do

    Before designing anything, it helps to write down what any solution must achieve. These are the requirements I'd now put at the top of our report, each traced to the evidence above:

    | Requirement | Why | How CASCADE answers it |
    |---|---|---|
    | Remove several large objects per launch | About five a year is needed; one-target missions can't keep pace | Drones that refuel in orbit; a fleet, not a hero spacecraft |
    | Handle uncooperative, tumbling targets | No real debris carries a docking plate | Wrap-around grapple band, tether despin, laser despin (Parts 2 and 4) |
    | Never create new fragments | A capture that sheds pieces makes things worse | No spikes; contained cutting; laser depth limits |
    | Stay powered through eclipse | Up to 38% of each orbit is in shadow | Reactor plus solar on motherships; batteries on drones |
    | Back off safely when something's wrong | ADRAS-J's abort shows why | Onboard autonomy with human approval for every capture |
    | Only touch debris you're allowed to | Its launching state keeps jurisdiction indefinitely (Part 5) | Triage includes ownership and consent |

    ## Our answer: CASCADE

    We called the design **CASCADE**: Constellated, Autonomous, Self-sustaining Chain for Active Debris Elimination. It's a fleet instead of one hero spacecraft. Heavy power and processing stay on a few motherships, and small drones do the flying.
    """)


@app.cell(hide_code=True)
def _(diagram, mo):
    mo.md(rf"""
    {diagram('cascade-architecture', 'CASCADE architecture: three motherships support drones that sort, capture and recycle debris', 'png')}

    **Figure 1.6** The whole system on one page. Every tracked object is sorted before any propellant is spent on it, and valuable debris returns to the fleet as fuel and parts.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Three motherships instead of one

    I designed this layer. The question I started from: what does a drone need that it can't carry itself? The answer was three different things, each heavy, and each one makes the others harder to engineer if you combine them.

    | Mothership | Job | What it carries | Why it's separate |
    |---|---|---|---|
    | Power and Supply | Energy and propellant for the whole fleet | Fission reactor, large solar arrays, radiators, propellant stock, spare harpoons and tethers | A reactor needs shielding and big radiators; keeping drones and people-facing work away from it simplifies both |
    | Drone Carrier | The pit lane: launch, recovery, repair, coordination | Docking bays, battery and capacitor chargers, spare parts | Dozens of docking events a week; it should be easy to approach and nothing else should get in the way |
    | Recycling | Turn captured debris into fuel, parts and shielding | Solar furnace, casting, metal 3D printing, sintering, storage | Cutting and melting scrap throws off fragments and heat; it belongs on its own platform (Part 5) |

    Why a reactor at all? Because LEO keeps passing through Earth's shadow. At 500 km, the shadow can cover up to about **38%** of every 95-minute orbit (my geometry, for an orbit in line with the Sun). Lasers and plasma thrusters need power that doesn't drop to zero for 35 minutes at a time.
    """)


@app.cell(hide_code=True)
def _(diagram, mo):
    mo.md(rf"""
    {diagram('eclipse-geometry', "Eclipse geometry: at 500 km altitude Earth's shadow can cover up to about 38 percent of each orbit", 'png')}

    **Figure 1.7** Not to scale. Shadow fraction = 2·arcsin(R / (R + h)) / 360°, about 0.38 at 500 km when the orbit is lined up with the Sun. Solar arrays alone mean batteries big enough to carry every eclipse.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #### ▶ Run it: Time in Earth's shadow, by altitude
    """)


@app.cell
def _(MU, R_E, math, mo):
    def max_shadow_fraction(h):
        """Largest share of a circular orbit spent in Earth's shadow (orbit in line with the Sun)."""
        return 2 * math.asin(R_E / (R_E + h)) / (2 * math.pi)

    def period_minutes(h):
        return 2 * math.pi * math.sqrt((R_E + h) ** 3 / MU) / 60

    shadow_alt = mo.ui.slider(300, 2000, step=50, value=500, label="Altitude, km", show_value=True)
    shadow_alt
    return max_shadow_fraction, period_minutes, shadow_alt


@app.cell
def _(
    BRASS,
    finish,
    max_shadow_fraction,
    mo,
    note,
    np,
    period_minutes,
    plate,
    shadow_alt,
):
    _h = shadow_alt.value * 1e3
    _f, _p = max_shadow_fraction(_h), period_minutes(_h)
    _alt = np.linspace(300e3, 2000e3, 300)
    _fig, _ax = plate("Eclipses never go away in LEO",
                      "Longest possible share of each orbit spent in Earth's shadow, by altitude")
    _ax.plot(_alt / 1e3, [max_shadow_fraction(x) * 100 for x in _alt], color=BRASS, linewidth=2.2)
    _ax.scatter([shadow_alt.value], [_f * 100], color=BRASS, s=40, zorder=3)
    _flip = shadow_alt.value > 1300
    note(_ax, shadow_alt.value + (-20 if _flip else 20), _f * 100 + 0.8, flip=_flip, text=f"{shadow_alt.value} km: {_f:.0%}, about {_f * _p:.0f} min of {_p:.0f}")
    _ax.set_xlabel("Altitude, km"); _ax.set_ylabel("% of orbit in shadow")
    mo.vstack([
        mo.md(f"At {shadow_alt.value} km one orbit takes **{_p:.1f} min**, and up to **{_f:.1%}** of it ({_f * _p:.0f} min) is in shadow."),
        finish(_fig, _ax, grid="both"),
    ])


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    That's also the trade-off I'm least sure of. A reactor solves eclipses, but launch approval for one is slow and politically hard. We dealt with that by building the fleet in generations, below.

    ### Triage before action

    Previous missions treated their one target as worth anything. CASCADE sorts first. Ground radar history, the motherships' own radar sweeps and close passes by scanner drones feed one tracking database. Scientists, not software, sign off each capture or destroy decision.
    """)


@app.cell(hide_code=True)
def _(diagram, mo):
    mo.md(rf"""
    {diagram('detection-flow', 'Detection flow: ground stations, scanner drones and mothership radar feed one debris catalogue; scientists assess value and risk; each object is routed to capture, further scanning, or de-orbit', 'png')}

    **Figure 1.8** How objects are found and sorted, redrawn from our final-round slide. Only valuable objects cost a chaser any propellant.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    | Stream | Typical object | Tool sent | Cost to the fleet |
    |---|---|---|---|
    | Valuable | Intact rocket stage or dead satellite, metal-rich, maybe with propellant left | Chaser drone: capture, despin, strip, deliver | Highest per target, but partly paid back in fuel and metal |
    | Worthless, small | Fragments too small to be worth a drone | Laser from a mothership (Part 4) | Electricity only; many targets per laser |
    | Worthless, large | Composite or degraded junk | Chaser pushes it onto a controlled reentry path | Propellant for one deorbit push |
    | Unknown | Pieces of a break-up whose material and spin aren't known | Scanner drone: LIDAR, infrared, spectrometer | A cheap fly-by before committing a chaser |

    ## Can a small fleet actually hit five a year?

    "Remove about five large objects a year" sounds modest until you remember that ADRAS-J took eight months just to get within 15 m of one stage. So the real question is cycle time: how long one chaser needs, from leaving the Drone Carrier to being ready for its next target, including approach, capture, despin, deorbit and return. Here's what that implies for fleet size (my arithmetic):

    | One chaser's cycle time | 2 chasers | 5 chasers | 10 chasers (Gen 1) |
    |---|---|---|---|
    | 3 months | 8 a year | 20 a year | 40 a year |
    | 6 months | 4 a year | 10 a year | 20 a year |
    | 12 months (ADRAS-J pace) | 2 a year | 5 a year | 10 a year |

    Even at ADRAS-J's cautious pace, ten chasers clear the five-a-year line with room to spare for failures, aborts and drones in repair. That's why Generation 1 has ten. Separately, the scanner drones' job is to shorten cycle time, by building the target's shape and spin model before a chaser ever leaves the carrier.

    ## Not all at once: three generations

    A nuclear-powered constellation isn't something you launch in one go, and nobody should trust a design whose biggest pieces exist today only as prototypes. So in the final round we presented CASCADE as three generations. Each one has to work before the next is built.
    """)


@app.cell(hide_code=True)
def _(diagram, mo):
    mo.md(rf"""
    {diagram('generations', 'Rollout timeline: Generation 1 2030 to 2035 solar only; Generation 2 2035 to 2040 adds nuclear and lasers; Generation 3 2040 onward full constellation', 'png')}

    **Figure 1.9** The rollout we presented. Generation 1 aims at the rate NASA's modelling calls for, about five large objects a year. It doesn't promise more than that.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Going solar-only first was the most important call in the plan, even though it makes Generation 1 weaker on paper. It means the first fleet can launch under today's rules, and the reactor question waits until there's a working system to attach it to.

    ## What I'd tell myself at 11 a.m.

    - **Find the target rate before designing hardware.** "Five large objects a year" decided more of our design than any single technology did.
    - **Count the Δv.** Plane changes, not distance, are what limit a chaser.
    - **Separate the heavy things.** Power, docking and processing each grow better on their own platform.
    - **Plan the order you build in.** A design that can only work once it's complete won't get built.

    Next: the hardest single problem in the design. How do you grab a dead, tumbling, possibly brittle rocket stage without breaking it into more debris?
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Part 2: Grabbing something that's spinning
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Every proposal for cleaning up orbit eventually has to answer one question: how do you take hold of something that was never designed to be held? Our answer changed three times in a single competition. Each change came from finding a real flaw in the version before it, and the version we presented in the final still had a physics mistake of its own.

    This part goes through all three versions, why each one was replaced, and the corrections I made to our final design afterwards.

    ## Why debris is hard to grab

    The missions in Part 1 caught targets they had launched themselves. Real debris has three properties that make capture hard, and any capture design has to deal with all three:
    """)


@app.cell(hide_code=True)
def _(diagram, mo):
    mo.md(rf"""
    {diagram('three-problems', 'Three problems: debris tumbles uncontrolled, ageing surfaces can be brittle, and most structural metal is not magnetic', 'png')}

    **Figure 2.1** The three properties that rule out the easy answers. A good capture design deals with all three without needing anything fitted to the target in advance.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    There's also a fourth constraint that's easy to forget: **don't create more debris while removing it.** A capture that sheds even a few fragments makes the problem worse.

    ## How fast does real debris spin?

    "Tumbling" can sound like wild spinning. Measured debris is usually slower than that, but it isn't constant, and that matters for capture design. The best-studied large object is **Envisat**, ESA's 8-tonne Earth-observation satellite, which went silent in 2012 at about 770 km.

    - **Laser ranging** works because Envisat carries retroreflectors. Stations of the International Laser Ranging Service timed pulses bounced off them and measured a spin period of **134.74 s** in September 2013, about **2.7° a second**.
    - **Light curves and radar** from the University of Bern's Zimmerwald observatory and partners, analysed in 2016, put the main rotation at about **1.65° a second**, with smaller wobbles about the other two axes.
    - Other observers saw the spin **speed up in 2013 and then slow down** afterwards.

    So a target's spin is something to *measure just before capture*, not something to look up in a catalogue. It also explains our 10°/s design point. It sits comfortably above what large, well-studied objects like Envisat actually do, while still being realistic for a chaser to match. Faster, messier tumblers exist, especially fragments, and they're the case for contactless despin (Part 4).

    ## Version 1: two harpoons fired at once

    Our first instinct was a harpoon on a tether. RemoveDEBRIS showed it works: in February 2019 it fired a tethered harpoon at 20 m/s into a target panel made of satellite panel material. A harpoon needs no grip point and no matching spin, only something solid to hit.

    A harpoon also has recoil. Firing one pushes the chaser backwards, away from the debris, at exactly the moment you want it to hold position. Our fix was to fire **two harpoons at the same moment in opposite directions**:
    """)


@app.cell(hide_code=True)
def _(diagram, mo):
    mo.md(rf"""
    {diagram('dual-harpoon', 'One harpoon pushes the chaser backwards; two harpoons fired in opposite directions cancel the recoil', 'png')}

    **Figure 2.2** Momentum conservation in its simplest form: equal and opposite impulses sum to zero. Two lines also give a steadier tow than one.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    That idea survived every later version. Harpoons themselves didn't. A spike fired into a cold, ageing panel can crack it, and every flake that breaks off is new debris. Hollow sections, honeycomb panels and composites also don't give a reliable anchor, so a harpoon that fails to hold leaves the drone tangled in its own line.

    ## Version 2: origami

    Our Round 1 report replaced harpoons with an origami structure based on the **Kresling** folding pattern. It packs flat during transit and then unfolds to close around the target like a flower closing over an insect. It doesn't need a grip point, so it handles odd shapes: round tanks, jagged fragment clusters, broken satellite frames.

    It went through the same check as the harpoon, and failed it for different reasons:

    - Nobody has tested a mechanism like this at full scale in orbit.
    - Large deployable folding structures have many joints, and each one is a way to fail.
    - It still needs the target to be nearly still before it closes, so it doesn't solve tumbling at all.
    """)


@app.cell(hide_code=True)
def _(diagram, mo):
    mo.md(rf"""
    {diagram('capture-evolution', 'Evolution of the capture design: harpoon rejected for fragmentation risk, origami rejected as untested and needing a still target, grapple band adopted', 'png')}

    **Figure 2.3** The capture decision log. Each version kept one good idea from the last.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Version 3: the Electrodynamic Grapple Band

    The final design was the **Electrodynamic Grapple Band (EGB)**. Think of a robotic snake, not a strip of sticky tape: hundreds of short segments on a flexible spine, with joints that can be locked rigid, lined on the inside with alternating-current electromagnet coils. It goes around the widest part of the target loose, pulls tight, then locks.
    """)


@app.cell(hide_code=True)
def _(diagram, mo):
    mo.md(rf"""
    {diagram('grapple-band', 'Grapple band cross-section: locking segmented spine, AC coils for eddy-current braking, electroadhesive inner layer and teeth that seat in panel gaps, wrapped around a debris body', 'png')}

    **Figure 2.4** The grapple band as corrected after the competition. In our final we said the coils also did the gripping. They don't, as the next section explains.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### The physics we got wrong

    In the final we said the coils create "magnetic friction" that clamps the band to aluminium without touching it. It sounded convincing, and it's wrong. This is what eddy currents actually do:

    A changing magnetic field near a conductor induces loops of current in the metal. By Lenz's law, those currents create their own field that **opposes the change that caused them**. If the metal is moving through the field (a spinning panel past a coil, say), the result is a force against that relative motion. That's how magnetic brakes on roller coasters work, and it's why a magnet falls slowly through a copper pipe.
    """)


@app.cell(hide_code=True)
def _(diagram, mo):
    mo.md(rf"""
    {diagram('eddy-current-braking', "Eddy-current braking: a coil's field threads a spinning aluminium body; induced current loops oppose the motion and produce a braking torque proportional to spin rate", 'png')}

    **Figure 2.5** Contactless eddy-current detumbling. Ortiz Gómez and Walker (2015) modelled exactly this for debris, with a coil on a boom from a chaser spacecraft.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    So eddy currents are a very good **detumbling** tool. They slow a spinning metal object without touching it, which means no contact shock and no fragments. Researchers at Southampton modelled this specifically for space debris, using a coil on a chaser's boom, and concluded it's a promising way to reduce rotation before capture. Experiments elsewhere have measured despin torque rising in proportion to spin speed, up to several hundred rpm.

    The same physics shows why they can't grip. Once the debris stops moving relative to the band, the induced currents disappear and so does the force. A magnetic brake doesn't hold a parked roller coaster.

    So in the corrected design, **the coils detumble and something else grips:**

    - **Mechanical wrap.** Pulled tight and locked rigid, the band's teeth sit in panel gaps, rims and structural rings. Geometry does the holding.
    - **Electroadhesion.** An electrostatic layer that clings to almost any surface. We added it in the final round to answer the obvious objection: plenty of debris is carbon fibre, ceramic, glass or plastic, which eddy currents can't touch.

    ## Electroadhesion, in numbers

    Electroadhesion was the late addition to our design, and it turns out to have more evidence behind it than anything else in the band. A pad of thin electrodes under a polymer skin is charged to a high voltage. The field induces opposite charges in whatever it touches, so the pad clings. It works on conductors and on insulators, through slightly different mechanisms, and it needs no pushing force to engage, which is exactly what you want against something fragile.

    | Evidence | What it showed |
    |---|---|
    | NASA Marshall (2015) | Shear clamping pressures above **3 N/cm²** on a range of materials, using under 20 microwatts per newton held; still worked with strong UV, atomic oxygen and free electrons |
    | NASA JPL and USC (2020) | "REACCH", an octopus-like tentacle gripper lined with electroadhesive and gecko-style material, for soft capture of objects of any shape or surface |
    | ESA Orbital Robotics Lab (2026) | Electro-active adhesive pads about the size of two credit cards captured an uncooperative floating target; tests covered anodised aluminium, an aluminium cylinder and insulation blanket (MLI) |

    To get a feel for the scale: 3 N/cm² is 30 kPa. A band with just **0.1 m²** of pad in contact could resist roughly **3,000 N** of shear (my arithmetic, assuming NASA's figure holds on debris surfaces). That's far more than a slow despin or a gentle tow needs. The open questions are the ones in its test reports: how well it grips dirty, pitted, sun-baked surfaces, and how it behaves on curved edges rather than flat panels.

    ## The capture methods we didn't pick

    We weren't the first to think about non-cooperative capture. Here's the wider field and why each option didn't become our main tool:

    - **Robotic arms.** ClearSpace-1 will use four arms that close around PROBA-1. Arms are precise and well understood, but they need a target that's nearly still and the right size for the arms. That's fine for a 95 kg satellite and harder for a 3-tonne rocket stage.
    - **Nets.** RemoveDEBRIS showed that nets work, and they wrap odd shapes naturally. But each net is used once, so they don't fit a fleet that aims to reuse its drones.
    - **Gecko and tentacle grippers.** Like JPL's REACCH, these are the closest relatives of our band. We combined their idea, a soft grip over a large area, with a wrap that locks rigid.
    - **Ion beam shepherd.** Proposed by Claudio Bombardelli and Jesús Peláez in Madrid, this has no capture step at all. A shepherd spacecraft flies about 10–20 m away and points an ion beam at the debris, pushing it down without touching it. The catch is that the beam pushes the shepherd backwards too, so it needs a second thruster firing the other way the whole time. It's elegant for lowering orbits, but it can't recycle anything, which our design needed.

    ## How the capture methods compare

    | Method | Needs anything fitted to target? | Fragment risk | Handles tumbling? | Reusable |
    |---|---|---|---|---|
    | Net (RemoveDEBRIS) | No | Low | Somewhat | No, one per target |
    | Harpoon (RemoveDEBRIS) | No | High on brittle panels | Poorly | Only if it can be pulled out |
    | Magnetic plate (ELSA-d) | Yes, a docking plate | Low | Yes, if fitted | Yes |
    | Robotic arms (ClearSpace-1) | No | Low | Needs a near-still target | Yes |
    | Ion beam shepherd | No | None (no contact) | Yes, from 10–20 m | Yes, but can't recycle |
    | Origami envelope (our v2) | No | Low | No, needs a still target | In principle |
    | Grapple band (our v3, corrected) | No | Low | Slow tumblers, after spin matching | Yes |

    ## The last 50 metres

    Before any capture method works, the chaser has to get close without hitting anything. ADRAS-J's 2024 campaign is the best public record of how slow and careful that is with a real, uncooperative rocket stage:
    """)


@app.cell(hide_code=True)
def _(diagram, mo):
    mo.md(rf"""
    {diagram('adras-j-approach', 'ADRAS-J approach in 2024, log scale: hundreds of kilometres in April, several hundred metres by mid April, 50 metres in May, about 20 metres in July fly-arounds, about 15 metres on 30 November before an autonomous abort', 'png')}

    **Figure 2.6** Dates and distances from Astroscale's and JAXA's published timeline. The long flat stretch is deliberate: months of observation and fly-arounds before anything closer was attempted.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Three lessons carry straight over to CASCADE:

    1. **Navigation changes with range.** Far away, the chaser only knows the direction to the target. Close in, it recognises the target's shape. Our scanner drones exist to build that shape model before a chaser arrives.
    2. **Approach is measured in weeks, not hours.** A fleet can afford that patience because it isn't racing an empty tank.
    3. **The abort is the feature.** ADRAS-J backed off on its own when the stage's attitude didn't match expectations. Every CASCADE capture needs the same ability to stop and retreat.

    ## Two ways in

    The band is one tool, but a chaser approaches a quiet target and a spinning one differently. In the competition this flow was a screenshot with a labelling error; here it's redrawn with the fix.
    """)


@app.cell(hide_code=True)
def _(diagram, mo):
    mo.md(rf"""
    {diagram('capture-flow', 'Capture flow: measure spin; if rotating, match spin, wrap the grapple band and unspool a weighted tether; if stable, fire a tethered pad and reel in; then the tether generates power while dragging the stack down, the drone strips useful material, and the debris goes to recycling or reentry while the drone moves on', 'png')}

    **Figure 2.7** Our capture flow, redrawn and corrected: the coils brake, and the wrap holds.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Stable debris: let the tether do the travelling

    If the target barely rotates, the drone doesn't fly up to it. It fires a **blunt, non-penetrating pad** on a tether, the pad's band locks on, and a motor reels the drone in. Approaching under its own thrust is the expensive part of capture, and here a motor does it instead. This is also where the dual-harpoon idea returns: two pads, fired in opposite directions, so the shot doesn't push the drone away.

    ### Why match the spin at all?

    Here's the number that decides it: **rim speed**. A point on a spinning body moves at its spin rate multiplied by its distance from the axis. That's the speed a band, a pad or an arm meets when it makes contact:

    | Target | Spin | Distance from axis | Speed at that point |
    |---|---|---|---|
    | Small satellite | 10°/s | 2 m | 0.35 m/s |
    | Rocket stage, our design point | 10°/s | 5 m | 0.87 m/s |
    | Envisat-like, end of the body | 2.7°/s | 13 m | 0.61 m/s |

    (My arithmetic: speed = ω × r, with ω in radians per second.) Under a metre per second sounds gentle, but at the end of a long body the contact point is moving, so contact turns into a sliding, twisting impact. Matching the spin brings that relative speed close to zero and turns capture into a gentle touch. It's also why we wrap the *widest* part near the middle rather than an end.

    ### Rotating debris: match, wrap, then slow down

    For a spinning target, the drone first matches its rotation so the target looks still from where the drone sits, much as an astronaut would match a slowly turning object before reaching out. Then it wraps the band. Now the drone and the debris are one spinning object, and the next problem is slowing that combined spin.

    ## Slowing the spin with a weighted tether

    The drone unspools a **1–3 km conductive tether with a weight on the end**. This is the ice-skater effect in reverse:

    <p align="center"><b>L = I · ω → ω<sub>after</sub> = ω<sub>before</sub> · I / (I + m r²)</b></p>

    Angular momentum *L* stays constant. Moving a mass *m* out to distance *r* adds *m r²* to the moment of inertia *I*, so the spin rate *ω* has to fall. Because *r* is squared, a small weight a long way out has a huge effect. Here's an illustrative example, using the inertia of the rocket stage from the laser study in Part 4:
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #### ▶ Run it: Slowing a spin with a weighted tether
    """)


@app.cell
def _(mo):
    def spin_after_tether(I_body, omega0, m_weight, r):
        """Angular momentum is conserved: omega * I stays constant as a weight moves out to radius r."""
        return omega0 * I_body / (I_body + m_weight * r ** 2)

    I_STAGE = 28_000     # kg m^2, the Ariane 42P H10 stage from Part 4

    yoyo_spin = mo.ui.slider(1, 30, step=1, value=10, label="Starting spin, °/s", show_value=True)
    yoyo_mass = mo.ui.slider(5, 100, step=5, value=20, label="End-weight, kg", show_value=True)
    yoyo_len = mo.ui.slider(steps=[10, 20, 50, 100, 200, 500, 1000, 2000, 3000], value=1000, label="Tether length, m", show_value=True)
    mo.hstack([yoyo_spin, yoyo_mass, yoyo_len], justify="start", gap=2)
    return I_STAGE, spin_after_tether, yoyo_len, yoyo_mass, yoyo_spin


@app.cell
def _(
    BRASS,
    I_STAGE,
    finish,
    legend,
    mo,
    np,
    plate,
    spin_after_tether,
    yoyo_len,
    yoyo_mass,
    yoyo_spin,
):
    _w = spin_after_tether(I_STAGE, yoyo_spin.value, yoyo_mass.value, yoyo_len.value)
    _period = 360 / _w
    _turn = f"{_period:.0f} s" if _period < 120 else (f"{_period / 60:.0f} min" if _period < 3600 else f"{_period / 3600:.1f} h")
    _r = np.logspace(0, 3.6, 400)
    _fig, _ax = plate("Distance does the work: r is squared",
                      f"Spin of a 28,000 kg·m² stage starting at {yoyo_spin.value}°/s, by tether length (illustrative)")
    _ax.plot(_r, spin_after_tether(I_STAGE, yoyo_spin.value, yoyo_mass.value, _r), color=BRASS, linewidth=2.4,
             label=f"{yoyo_mass.value} kg end-weight")
    _ax.scatter([yoyo_len.value], [_w], color=BRASS, s=40, zorder=3)
    _ax.set_xscale("log"); _ax.set_yscale("log")
    _ax.set_xlabel("Tether length, m"); _ax.set_ylabel("Spin rate, °/s")
    legend(_ax)
    mo.vstack([
        mo.md(f"{yoyo_mass.value} kg at {yoyo_len.value:,} m: spin falls from {yoyo_spin.value}°/s to **{_w:.3g}°/s**, one turn every **{_turn}**."),
        finish(_fig, _ax, grid="both"),
    ])


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Figure 2.8** Illustrative numbers from ω·I/(I + m·r²). They ignore the tether's own mass and the forces while it pays out, so treat them as the shape of the effect, not a design.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Here's the second correction. In the competition we said this "eliminates the spin". It doesn't. The angular momentum is still in the system, now stored in a slowly turning arm a kilometre long. It only leaves if you **cut the weight loose**. That's how classic yo-yo despin works, and real spacecraft have used it for decades: the weights fly off carrying the momentum with them.

    We chose to keep the tether, because a long conductor moving through Earth's magnetic field is also a generator, and its current produces drag that slows the whole stack and lowers its orbit (Part 3). So in our design the spin is brought down by three things working together: the long arm slows it, the coils brake it, and electrodynamic forces absorb the rest.

    ## One capture, phase by phase

    Put the pieces together and a single capture runs through six phases. Each one has its own sensors, its own decision, and its own way to back out:

    1. **Far approach.** The chaser leaves the Drone Carrier and closes from tens or hundreds of kilometres using the catalogue orbit and camera bearings, the angles-only navigation ADRAS-J used. Thrust comes from the resistojet layer (Part 3).
    2. **Observation.** At a safe standoff, the drone circles the target and builds a shape and spin model from LIDAR and cameras, refining what the scanner drone measured earlier. Decision: is the spin slow enough to match, and is the surface metal? If not, hand the target to the laser.
    3. **Spin match.** The drone enters a slow orbit around the target and starts rotating with it until the relative motion at the contact point is nearly zero. Decision: hold the match for long enough to commit, or abort.
    4. **Contact and wrap.** The loose band closes around the widest section. Electroadhesive pads engage, the band tightens and the joints lock. Decision: grip confirmed by load sensors, or release and retry.
    5. **Despin.** Eddy braking and the paying-out tether slow the combined spin. The tether begins generating power and drag as it reaches length.
    6. **Deorbit or delivery.** Valuable targets are stripped and towed to the Recycling mothership. Everything else is lowered by tether drag until the drone releases it above about 200 km and climbs back.

    Notice where the human approval sits: before phase 3. Once a drone is matched and closing, the timescales are too short for a ground team to fly it in real time. The decision to commit is made on the ground. Everything after that is onboard autonomy with an abort always available.

    ### Tumbling about more than one axis

    A real complication: many objects don't spin neatly about one axis. Envisat's measurements show this. Its main rotation was steady, but its roll and pitch wobbled with a period of about 451 seconds. Physics explains why. A rigid body spins stably about its longest and shortest axes. Spin about the middle axis is unstable, and energy losses gradually push most objects into a slow tumble about the axis with the largest moment of inertia, typically a "flat spin" end over end.

    For capture, that means the drone may be matching a rotation whose axis itself traces a slow cone. Matching that motion is much harder than matching a simple spin. It's the strongest argument for despinning such targets from a distance first, with eddy currents if they're metal or a laser if they're not.

    ## When capture goes wrong

    Every capture method in the literature spends as much effort on failure as on success, and ADRAS-J's abort shows why. These are the failure cases we'd design the drone's onboard logic around:

    | What goes wrong | Why it's dangerous | What the drone does |
    |---|---|---|
    | Spin match is lost during approach | Contact becomes an impact | Abort to a safe standoff orbit; re-measure; retry or hand to the laser |
    | Pad or band fails to stick | The drone drifts with a loose line attached | Reel in immediately; never leave a free tether |
    | Band slips while locked | Abrasion can release flakes | Stop the despin; re-wrap at a different section |
    | Tether snags on an antenna or panel | Tangling; a cut tether is new debris | Stop paying out; cut only at the drone end so the tether stays with the debris it's lowering |
    | Contact with the ground is lost | No human approval available | Hold a safe orbit; never start a new capture without approval |
    | Target attitude doesn't match the model | The plan is based on the wrong object state | Autonomous abort, exactly as ADRAS-J did |

    One principle ties these together: **anything the drone lets go of must either come back or go down with the debris.** A capture system that can leave parts of itself in orbit is just a slower way to make debris.

    ## Where it stops working

    - **Fast tumblers.** Matching rotation is realistic for slow spinners, around 10° a second. It isn't realistic for objects spinning at hundreds of degrees a second, or tumbling about several axes at once. Those need to be slowed from a distance first, and that's the subject of Part 4.
    - **Tether tangles.** A long line near solar panels and antennas can snag, and a cut tether is itself new debris.
    - **Non-conductive targets.** They get no eddy braking, so the grip has to come from wrap and electroadhesion alone.
    - **Autonomy.** Ground contact windows are too short and too infrequent for an operator to fly a capture in real time, so the matching, wrapping and despin have to run on board, with fault handling that can't make things worse.

    Once the drone is attached, the debris stops being only a hazard and becomes a source of power and propellant. Part 3 covers how that works, and what it really costs.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Part 3: Debris as fuel: tethers, Neumann Drives and the energy bill
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    The competition brief named the bottleneck directly: chasers run out of propellant after one or two targets. Our answer was to stop treating debris only as a hazard and start treating it as a resource: electricity while it's being dragged down, and propellant once it's been cut up. Both work. Neither is free, and our competition version left out what each one costs.

    This part goes through the drone's four propulsion layers, the physics behind the two clever ones, and an honest energy budget.

    ## One drone, one cycle, four kinds of thrust

    No single engine suits every phase of a capture. A drone needs strong, quick thrust to close in on a target, patient efficiency between targets, and as many free nudges as it can get. So each chaser carries a stack, and different layers take over at different moments:
    """)


@app.cell(hide_code=True)
def _(diagram, mo):
    mo.md(rf"""
    {diagram('drone-cycle', 'Drone mission cycle: leave mothership and intercept on resistojet; capture; tether generates power and drags debris down; strip metal; detach with a separation nudge; cruise to the next target on the Neumann Drive', 'png')}

    **Figure 3.1** A chaser's cycle. The highlighted steps run on what the debris provides; the others draw on the drone's own reserves.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    | Layer | Used for | Energy from | Strength | Weakness |
    |---|---|---|---|---|
    | Resistojet or arcjet | Intercept, departure, emergencies | Stored propellant heated electrically | Real thrust when timing matters | Uses propellant fastest |
    | Electrodynamic tether | Power, and dragging debris down | The orbit itself | No propellant at all | Lowers the drone's orbit too |
    | Neumann Drive | Long, slow transfers | Debris metal plus electricity | Very little mass per m/s | Tiny thrust, needs lots of power |
    | Separation push | Small trims after detaching | Letting go | Free | Small; only points one way |

    ## Layer 1: the boring one that has to be there

    A **resistojet** heats stored propellant with an electric element before it leaves the nozzle. An **arcjet** does the same with an electric arc, which runs hotter. Both are long-flown, well-understood technology. They aren't efficient, but they give real thrust when the drone has to close in, hold station or get out of the way. Everything clever in this part exists to let this layer fire less often. The Power and Supply mothership from Part 1 refills it from propellant launched from the ground.

    ## Layer 2: the tether as a generator

    The 1–3 km conductive tether from Part 2 has a second job. Any conductor moving through a magnetic field has a voltage induced along its length. A drone in LEO moves through Earth's field at orbital speed:

    <p align="center"><b>EMF = v · B · L</b></p>

    With *v* ≈ 7.8 km/s and *B* ≈ 30 µT, that's about **234 V per kilometre**, so roughly **700 V across a 3 km tether**. These are round numbers. Earth's field varies with latitude, and what counts is the speed relative to the field, so the real value moves around.
    """)


@app.cell(hide_code=True)
def _(diagram, mo):
    mo.md(rf"""
    {diagram('electrodynamic-tether', "Electrodynamic tether: orbital velocity and Earth's magnetic field induce a voltage along the tether; current closes through the ionosphere; the current in the field feels a Lorentz force opposite the motion, which is drag", 'png')}

    **Figure 3.2** An electrodynamic tether. Getting current to flow needs electrical contact with the surrounding plasma, through a bare section of tether or a plasma contactor, and how well that works depends on ionospheric density.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #### ▶ Run it: Tether power and what it costs in altitude
    """)


@app.cell
def _(MU, R_E, mo):
    def tether_emf(length_m, v=7_800, B=30e-6):
        return v * B * length_m

    def altitude_lost_per_kwh(stack_mass, h):
        """Orbital energy per metre of altitude is mu*m / (2 a^2); one kWh is 3.6 MJ."""
        a = R_E + h
        return 3.6e6 / (MU * stack_mass / (2 * a ** 2))

    edt_len = mo.ui.slider(0.5, 10, step=0.5, value=3, label="Tether length, km", show_value=True)
    edt_mass = mo.ui.slider(200, 5000, step=100, value=1200, label="Drone + debris, kg", show_value=True)
    mo.hstack([edt_len, edt_mass], justify="start", gap=2)
    return altitude_lost_per_kwh, edt_len, edt_mass, tether_emf


@app.cell
def _(
    BRASS,
    altitude_lost_per_kwh,
    edt_len,
    edt_mass,
    finish,
    mo,
    note,
    np,
    plate,
    tether_emf,
):
    _per_kwh = altitude_lost_per_kwh(edt_mass.value, 500e3)
    _mass = np.linspace(200, 5_000, 300)
    _fig, _ax = plate("Every kilowatt-hour is paid for in altitude",
                      "Height a drone-plus-debris stack loses for each kWh its tether generates, at 500 km")
    _ax.plot(_mass, [altitude_lost_per_kwh(m, 500e3) for m in _mass], color=BRASS, linewidth=2.2)
    _ax.scatter([edt_mass.value], [_per_kwh], color=BRASS, s=40, zorder=3)
    _flip = edt_mass.value > 3200
    note(_ax, edt_mass.value + (-150 if _flip else 150), _per_kwh + 120, flip=_flip, text=f"{edt_mass.value:,} kg: ~{_per_kwh:.0f} m per kWh")
    _ax.set_xlabel("Stack mass, kg"); _ax.set_ylabel("Altitude lost per kWh, m")
    mo.vstack([
        mo.md(f"A {edt_len.value:g} km tether sees about **{tether_emf(edt_len.value * 1e3):,.0f} V**. "
              f"Each kWh it harvests drops a {edt_mass.value:,} kg stack by **{_per_kwh:.0f} m**; 10 kWh costs {10 * _per_kwh / 1e3:.1f} km."),
        finish(_fig, _ax, grid="both"),
    ])


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    To turn that voltage into usable current, the circuit has to close through the thin plasma around the spacecraft. That means a bare, uninsulated stretch of tether that collects electrons, or a device called a plasma contactor. The current charges the drone's batteries and supercapacitors. In the competition we called this the drone's **KERS**, after the systems Formula 1 cars use to recover braking energy. It's a good analogy, and it hides the catch.

    ### The energy bill we left out

    Current flowing in a magnetic field feels a force, F = I·L × B. For a generating tether that force points **backwards, against the motion**. The electricity isn't coming from nowhere: it's taken out of the orbit. Every joule in the batteries is a joule the drone-plus-debris stack no longer has in orbital energy, so the stack sinks.

    How much? For a 1,200 kg stack at 500 km altitude (roughly the mass of the rocket stage in Part 4), one kilometre of altitude is worth about 5 MJ of orbital energy, which is **1.4 kWh**. Turned around:

    | Energy harvested | Altitude the 1.2 t stack loses at 500 km | What it would run, roughly |
    |---|---|---|
    | 1 kWh | ~0.7 km | A 57 W laser (Part 4) for about 17 hours |
    | 5 kWh | ~3.6 km | A 1 kW thruster for 5 hours |
    | 10 kWh | ~7.1 km | A 1 kW thruster for 10 hours |

    (My calculation from the orbital energy of a circular orbit, before conversion losses, which only make it worse.)

    For the debris, losing altitude is the point. The tether is deorbiting it without propellant, and the electricity comes along as a bonus. For the drone it's a debt. After it detaches, it has to climb back to its working altitude, and that climb costs propellant. Overall the trade is still good: drag the debris down, keep the energy, pay back only the drone's own share of the climb. But it is a trade, and our competition pitch called it "free".

    ### How fast does the tether bring debris down?

    Voltage alone doesn't tell you power or drag; current does. TSS-1R demonstrated ampere-level currents, so take **1 A through a 3 km tether** as an illustrative operating point and follow the physics (my calculation):

    | Quantity | Formula | Value |
    |---|---|---|
    | Drag force on the stack | F = I · L · B | 1 A × 3,000 m × 30 µT ≈ **0.09 N** |
    | Electrical power | P = F · v | 0.09 N × 7.8 km/s ≈ **700 W**, about 17 kWh a day |
    | Slowing of a 1.2 t stack | a = F / m | 7.5 × 10⁻⁵ m/s², about **6.5 m/s per day** |
    | Speed change to spiral from 500 km down to 200 km | v(200 km) − v(500 km) | about 172 m/s |
    | Time to get there |  | roughly **a month** |

    Below about 200 km the atmosphere takes over and the stage falls within days. The drone has to let go well before then. That's a striking result: a tether carrying a modest current could bring a tonne-class stage down in about a month, without propellant, while charging the drone's batteries. It's also an upper-end estimate. Real current depends on how well the bare section collects electrons, which varies with plasma density along the orbit, and power drawn off for charging can't also go into maximising drag. I'd treat "weeks to a few months" as the honest range.

    ### Who actually pays the altitude?

    Here's a detail I only noticed while checking the numbers, and it makes the trade much better than it first looks. The energy comes out of the *whole stack's* orbit, but most of the stack is debris. In my example, 1,000 of the 1,200 kg is the rocket stage the drone is trying to bring down anyway.

    Say the tether harvests 10 kWh and the stack sinks about 7.1 km. When the drone lets go, only the drone, about 200 kg, has to climb back. Raising a 200 kg drone 7.1 km at 500 km takes a velocity change of about **3.9 m/s**. On a metal plasma thruster at 17 km/s, that's about **46 grams** of propellant. On a resistojet it's about 270 grams. (My calculation, with the same Hohmann-transfer and rocket-equation formulas used throughout this notebook.)

    So the drone keeps all 10 kWh and pays back its own share of the altitude for a few tens of grams of metal. The debris pays the rest by falling, which is the whole point. That's why the tether and the Neumann Drive work so well together, and why "free" was the wrong word but "cheap" is the right one.

    ### Tethers have flown, and failed, before

    Electrodynamic tethers aren't speculative. They've flown several times since the 1990s, and their history is mostly a story about deployment:
    """)


@app.cell(hide_code=True)
def _(diagram, mo):
    mo.md(rf"""
    {diagram('tether-flights', 'Deployed tether lengths on a log scale: TSS-1 1992 under 270 metres, PMG 1993 500 metres, TSS-1R 1996 19.7 kilometres before it broke, Dragracer 2020 70 metres', 'png')}

    **Figure 3.3** Flight history from NASA, ESA's eoPortal and Lorenzini's 2024 review of tethers in space. TSS-1R was meant to reach 20.7 km.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    | Mission | What it proved | What went wrong |
    |---|---|---|
    | PMG (NASA, 1993) | A 500 m conducting tether can work as both a generator and a motor, closing its circuit through hollow-cathode plasma contactors | Short and brief, by design |
    | TSS-1R (NASA and ASI, 1996) | About 3,500 V generated; ampere-level current; better electrodynamic efficiency than theory predicted | An insulation flaw let an electrical arc cut the tether at 19.7 km, just short of full length |
    | ProSEDS (NASA, 2003) | A 15 km propulsive tether was built | Never flown |
    | Dragracer (2020) | A 70 m metallised tape sped up deorbit of its host satellite, which came down within 8 months | Passive only, without a cathode for active current |

    For CASCADE, the lessons are specific: deploy slowly and under control, design the insulation for high voltage from the start, and use a bare, uninsulated collecting section so there's less insulation to fail. Our 1–3 km tether is far shorter than TSS-1R's, which helps. It's also far longer than anything a CubeSat has deployed.

    Two more practical limits on tether power:

    - Tether output rises and falls with ionospheric density, which changes with solar activity, time of day and altitude.
    - Long tethers settle into a vertical line under gravity gradient forces, may not point where you want, and can snag on solar panels and antennas.

    ## Layer 3: eating the debris with a Neumann Drive

    The **Neumann Drive**, from Australia's Neumann Space, is a **pulsed cathodic arc thruster**. The principle is the same as an arc welder. A capacitor bank discharges through a gap at the tip of a solid metal rod (the cathode). The arc vaporises and ionises a tiny amount of metal, and the plasma jets out the back. Thousands of tiny pulses add up to thrust.
    """)


@app.cell(hide_code=True)
def _(diagram, mo):
    mo.md(rf"""
    {diagram('neumann-drive', 'Pulsed cathodic arc thruster: electricity charges a capacitor bank; a short arc at the tip of a solid metal rod turns a little metal into plasma, which is expelled as thrust', 'png')}

    **Figure 3.4** How a pulsed cathodic arc thruster works, simplified. Exhaust speed is the 17 km/s NASA Glenn measured in its own metal plasma thruster tests.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Three things made it the right choice for us:

    - **Solid propellant.** No pressurised tanks, no leaks, nothing to slosh. A rod is the simplest possible fuel tank.
    - **Many metals work.** Neumann Space designed it to run on metals such as aluminium, titanium and magnesium, and has itself pointed to orbital debris as a possible fuel source.
    - **Very fast exhaust.** Faster exhaust means less mass spent per unit of velocity change.

    ### How fast is fast? The sources disagree

    Our competition deck said about 20 km/s. The published numbers vary a lot, and it's worth being honest about that:

    | Source | Figure | Equivalent exhaust speed |
    |---|---|---|
    | Neumann Space (2017 interview) | Magnesium ~10,000 s specific impulse; molybdenum ~5,000 s | ~98 km/s; ~49 km/s |
    | NASA Glenn thrust-stand tests of a metal plasma thruster (2024) | Jets of about 17 km/s for molybdenum | ~17 km/s |
    | Our competition deck | "~20,000 m/s" | 20 km/s |

    The gap is large, partly because different studies measure different things (ion speed in the plume versus thrust divided by mass flow). For sizing I use the conservative **17 km/s** measured on a NASA thrust stand.

    ### What that buys

    The rocket equation turns exhaust speed into propellant mass: m<sub>prop</sub> = m<sub>0</sub> (1 − e<sup>−Δv/v<sub>e</sub></sup>). Here's an illustrative case, not a design point: a **200 kg drone making a 100 m/s transfer**, about one 100 km altitude change and back from Part 1's Figure 4.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #### ▶ Run it: Propellant per engine (rocket equation)
    """)


@app.cell
def _(math, mo):
    G0 = 9.80665

    def propellant_needed(dry_start_mass, dv, exhaust_speed):
        """Tsiolkovsky rocket equation, solved for propellant spent."""
        return dry_start_mass * (1 - math.exp(-dv / exhaust_speed))

    ENGINES = {
        "Resistojet, ~3 km/s": 300 * G0,
        "Metal plasma, 17 km/s measured (NASA Glenn)": 17_000,
        "Metal plasma, ~98 km/s claimed (Neumann, Mg)": 10_000 * G0,
    }
    rocket_mass = mo.ui.slider(50, 1000, step=50, value=200, label="Drone mass, kg", show_value=True)
    rocket_dv = mo.ui.slider(10, 500, step=10, value=100, label="Speed change, m/s", show_value=True)
    mo.hstack([rocket_mass, rocket_dv], justify="start", gap=2)
    return ENGINES, propellant_needed, rocket_dv, rocket_mass


@app.cell
def _(
    BRASS,
    ENGINES,
    LINE,
    QUIET,
    SOFT,
    finish,
    legend,
    mo,
    np,
    plate,
    propellant_needed,
    rocket_dv,
    rocket_mass,
):
    _rows = "\n".join(f"| {n} | {propellant_needed(rocket_mass.value, rocket_dv.value, ve):.2f} kg |" for n, ve in ENGINES.items())
    _dv = np.linspace(0, 500, 200)
    _fig, _ax = plate("Faster exhaust, far less propellant",
                      f"Propellant a {rocket_mass.value} kg drone spends, by total velocity change")
    for (_n, _ve), _c, _lw in zip(ENGINES.items(), (QUIET, BRASS, SOFT), (1.6, 2.4, 1.4)):
        _ax.plot(_dv, [propellant_needed(rocket_mass.value, x, _ve) for x in _dv], color=_c, linewidth=_lw, label=_n)
    _ax.axvline(rocket_dv.value, color=LINE, linewidth=1.2, linestyle=(0, (2, 3)))
    _ax.set_xlabel("Velocity change, m/s"); _ax.set_ylabel("Propellant, kg")
    legend(_ax)
    mo.vstack([
        mo.md(f"Propellant for **{rocket_dv.value} m/s** on a **{rocket_mass.value} kg** drone:\n\n| Engine | Propellant |\n|:--|--:|\n{_rows}"),
        finish(_fig, _ax, grid="both"),
    ])


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Figure 3.5** Even at the conservative measured speed, the metal thruster uses about a fifth of the resistojet's propellant. Over dozens of transfers, that decides whether a drone can stay in orbit.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    The cost is thrust and power. Cathodic arc thrusters push gently, in the micronewton to millinewton range, so transfers take days to weeks instead of minutes, and every pulse needs electrical energy. That's why the tether and the Neumann Drive belong together: one supplies electricity, the other spends it efficiently.

    ### From the lab to orbit

    When we pitched the Neumann Drive, it was easy to treat it as a lab curiosity. It has moved on since then:

    - **June 2023:** the first Neumann Drive reached orbit on a Skykraft satellite, launched on SpaceX's Transporter-8 rideshare. Its propellant was **molybdenum**.
    - **December 2023:** Neumann Space reported completing its first series of on-orbit tests, including charging the power capacitors and test-firing the thruster.
    - **Since then:** later models (ND-25, ND-50) have flown on further rideshares, with the ND-50 commissioned on Surrey Satellite Technology's CarbSAR demonstration. The range now covers about 25 W to over 300 W of input power.

    One honest caveat for our design: the thrusters that have flown burn molybdenum, which the company picked as the best propellant for its thruster. Burning *aluminium cut from debris* is something Neumann Space describes as possible, and has tested on the ground with recycled metal, but it hasn't flown. That's why our Generation 1 plan only expected recycled aluminium to cover part of the propellant.

    ### Closing the loop: debris to fuel rods
    """)


@app.cell(hide_code=True)
def _(diagram, mo):
    mo.md(rf"""
    {diagram('fuel-loop', 'Debris to fuel loop: chaser shears aluminium from captured debris; Recycling mothership melts and casts it into rods; rods are loaded into Neumann Drives; drones fly to the next target', 'png')}

    **Figure 3.6** The loop that gives CASCADE its name. In Generation 1, recycled aluminium was meant to cover part of the drones' propellant, not all of it.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    What could go wrong:

    - **Unknown alloys.** Debris metal isn't pure and its exact alloy isn't always known. Some metals perform poorly in an arc thruster, so recycled rods need sorting and testing.
    - **Contamination.** Metal plasma can coat nearby optics and sensors over time, so thruster placement matters.
    - **Cutting makes chips.** Shearing a frame in the open can release fragments, which is the one thing a cleanup mission can't do. Cutting has to happen inside an enclosed bay.
    - **Hazardous leftovers.** Some debris still holds propellant such as hydrazine, which is toxic and can explode. Our notes treated it as a fuel bonus. Realistically, those tanks are hazards to make safe, not fuel to harvest.

    ### A propellant budget for one cycle

    Put the pieces together for a single target, with a 200 kg drone, a target 50 km above its parking orbit, and a plane shift handled by J2 drift (my calculation; the station-keeping line is an allowance, not a calculation):

    | Manoeuvre | Δv |
    |---|---|
    | Raise to the target's altitude (+50 km) | ~28 m/s |
    | J2 plane drift: park 100 km away and come back | ~110 m/s |
    | Station-keeping, fly-arounds, spin matching (allowance) | ~10 m/s |
    | Climb back after the tether descent | ~4 m/s |
    | **Total per cycle** | **~150 m/s** |

    On a resistojet alone, that's about **10 kg** of propellant per target. On a metal plasma thruster at the measured 17 km/s, it's about **1.8 kg** of metal. A rocket stage carries hundreds of kilograms of aluminium, so even if only a small fraction becomes usable rods, one captured stage can in principle fuel many future cycles. That ratio, not the "infinite fuel" slogan, is the real argument for the fuel loop. In practice the resistojet still does the jobs that need thrust quickly, so a real drone would split the budget between the two.

    ## Layer 4: navigating by letting go

    When the drone releases a captured object, the push between them sends both apart. If the release is aimed well, that push points the drone roughly toward its next target. In the competition we called it "no thruster fired, no propellant spent". That overstates it badly, as the scale shows:
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #### ▶ Run it: A separation push next to real transfers
    """)


@app.cell
def _(BRASS, QUIET, finish, hohmann_dv, plane_change_dv, plate, value):
    _events = {
        "Separation push (upper end)": 1.0,
        "Raise orbit 100 km": hohmann_dv(500e3, 600e3),
        "Tilt orbit 1°": plane_change_dv(500e3, 1),
        "Tilt orbit 5°": plane_change_dv(500e3, 5),
    }
    _fig, _ax = plate("A separation push is a trim, not a transfer",
                      "Speed change in metres per second, log scale; a push is roughly 1 cm/s to 1 m/s (illustrative)")
    _labels = list(_events)[::-1]
    _vals = [_events[k] for k in _labels]
    _ax.barh(_labels, _vals, height=0.56, color=[QUIET, QUIET, QUIET, BRASS])
    _ax.barh(_labels[-1], 1.0 - 0.01, left=0.01, height=0.56, color=BRASS)
    _ax.set_xscale("log"); _ax.set_xlim(0.005, 3_000)
    for _i, _v in enumerate(_vals):
        value(_ax, _v * 1.3, _i, f"{_v:g} m/s" if _v < 10 else f"{_v:.0f} m/s")
    finish(_fig, _ax)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Figure 3.7** The separation push is two to four orders of magnitude short of a real transfer. Our final round risk table marked "momentum navigation precision" as low risk, with correction burns as backup. Correction burns are the main event here, not the backup.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    It's still worth doing. Aiming every release well saves a little correction-burn propellant at no cost. It just isn't an engine.

    ## Changing planes for free: let Earth do it

    Part 1 showed that changing an orbit's tilt or orientation is what drains a chaser. Turning the orbital plane by 10° at 500 km costs over 1,000 m/s, more propellant than any drone carries. There's a much cheaper method, and it's one of the most useful ideas I came across while writing this up.

    Earth isn't a perfect sphere. It bulges at the equator, and that bulge slowly swings every orbit's plane around Earth's axis. This is **nodal precession**, driven by the term orbital mechanics calls J2. The rate depends on altitude and inclination. Sun-synchronous satellites rely on it, choosing an orbit whose plane turns about one degree a day to keep pace with the Sun.

    Because the rate depends on altitude, two objects at different heights drift apart in plane orientation by themselves. A drone can use that: drop to a different altitude, wait while Earth turns its plane relative to the target's, then climb back when the planes line up. For orbits inclined at 98° (my calculation from the standard J2 formula):

    | Parking altitude vs target at 500 km | Relative drift | Time to shift 10° | Cost |
    |---|---|---|---|
    | 600 km | ~0.05° a day | ~190 days | Two altitude changes, ~110 m/s round trip |
    | 800 km | ~0.15° a day | ~68 days | Two larger altitude changes, ~320 m/s round trip |
    | Direct plane change | Immediate | Minutes | ~1,300 m/s |

    That's the trade at the heart of a fleet that lives in orbit: **time instead of propellant**. A one-target mission can't wait half a year. A fleet working through a queue of targets can schedule drones so that each one drifts toward its next target while others are busy. This is also why our triage needs to be a scheduler, not just a sorter. Which target is "next" depends on whose plane is drifting toward whom.

    ## Putting it together

    None of these layers works alone, and two of them are less free than we claimed. Together they still achieve what the brief asked for. A drone leaves each capture with recharged batteries and a share of new propellant made from the last target, and flies to the next one without going back to Earth:

    | Claim in our pitch | Corrected version |
    |---|---|
    | Tether electricity is free | Paid for in orbital energy; worth it because the debris is being lowered anyway |
    | Infinite fuel: as long as there's junk, there's gas | A share of the propellant, limited by alloy quality, cutting, processing and power |
    | Exhaust at ~20,000 m/s | ~17 km/s measured by NASA Glenn; higher figures reported by Neumann Space |
    | No thruster fired when detaching | A free trim; transfers still need real burns |

    Next is my own part of the capture problem: what to do about debris that spins too fast to match, and why the answer is a laser.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Part 4: Nudging debris with light: laser ablation and de-tumbling
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    This was my part of the capture problem. The grapple band in Part 2 works on slow tumblers made of metal. A lot of debris is neither: it spins too fast to match, or it's made of carbon fibre that eddy currents can't brake. For those objects, the only safe tool is one that works from a distance. The best candidate I found is a laser.

    This part explains why a laser can push debris at all, what a detailed simulation says it would take to stop a real rocket stage spinning, how I fitted it into CASCADE, and where the uncertainty is. One mistake of our own gets corrected on the way.

    ## Light pressure won't do it. Ablation will.

    The obvious idea, and the one I used in our competition speech, is to push debris with the momentum of light itself. The numbers rule it out. A beam carries momentum equal to its energy divided by the speed of light. So a full kilowatt of light pushes with only about **3.3 micronewtons**. Spread over a tonne of aluminium, that's negligible.

    What works is **laser ablation**. A very short, very intense pulse heats a microscopically thin layer of the surface so fast that it turns straight into a jet of vapour and plasma. That plume leaves the surface at high speed, and by Newton's third law the object recoils the other way. The laser is no longer pushing with light. It's turning the target's own skin into rocket exhaust.
    """)


@app.cell(hide_code=True)
def _(diagram, mo):
    mo.md(rf"""
    {diagram('ablation-recoil', 'Ablation: a short laser pulse vaporises a thin surface layer into a plasma plume that leaves the surface; the object recoils in the opposite direction', 'png')}

    **Figure 4.1** Ablation recoil. The push points along the surface normal, away from the irradiated face, which is what lets a laser apply torque to a spinning body (Figure 4).
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    How much push you get per joule of laser energy is called the **impulse coupling coefficient**, usually written *c<sub>m</sub>* and quoted in micronewton-seconds per joule. For light pressure alone it's 1/c, about 0.0033 µN·s/J. Measured values for ablation are thousands of times higher:
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #### ▶ Run it: Ablation against light pressure
    """)


@app.cell
def _(BRASS, QUIET, finish, mo, plate, value):
    _photon = 1 / 299_792_458 * 1e6   # light pressure, micronewton-seconds per joule
    _dlr_low, _dlr_high = 7, 40         # Keil, Scharring et al. (2023)
    _wada = 20                          # A7075 aluminium plateau, Wada et al. (2022)
    _fig, _ax = plate("Ablation gives thousands of times more push per joule",
                      "Impulse coupling in µN·s per joule, log scale")
    _ax.barh(2, _photon, height=0.5, color=QUIET)
    _ax.barh(1, _dlr_high - _dlr_low, left=_dlr_low, height=0.5, color=BRASS)
    _ax.scatter([_wada], [0], s=70, color=BRASS, zorder=3)
    value(_ax, _photon * 1.4, 2, f"{_photon:.4f}")
    value(_ax, _dlr_high * 1.25, 1, "7 to 40")
    value(_ax, _wada * 1.6, 0, "~20")
    _ax.set_yticks([0, 1, 2], ["Ablation, Al alloy A7075 (Wada 2022)", "Ablation, various metals (DLR 2023)", "Light pressure (1/c)"])
    _ax.set_xscale("log"); _ax.set_xlim(1e-3, 1e3)
    mo.vstack([
        mo.md(f"Light pressure gives {_photon:.4f} µN·s/J; ablation is **{_dlr_low / _photon:,.0f} to {_dlr_high / _photon:,.0f} times** stronger."),
        finish(_fig, _ax),
    ])


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Figure 4.2** Laboratory measurements of ablation recoil compared with plain light pressure. The DLR range depends on fluence, surface roughness and material. The A7075 value is from Wada and colleagues' Nd:YAG experiments.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    The measurements also show a problem that comes back later: they **disagree with each other**. The same 1064 nm laser on similar metals gives different coefficients in different labs. The thesis this part leans on points out that there's still no standard method for measuring it.

    ## A thirty-year-old idea

    Using lasers on debris isn't new, and knowing its history helped me decide where the laser should go. The first serious study was NASA's **Project ORION**, run from Marshall Space Flight Center in the mid-1990s and published in 1996–97. Physicist Claude Phipps and colleagues proposed a **ground-based** pulsed laser of about 20–30 kW average power. It would sit on a high mountain near the equator and use adaptive optics to correct for the atmosphere. Each pass would ablate a little of a passing fragment's surface and lower its orbit. Their estimate was that such a laser could clear the dangerous 1–20 cm fragments in about two years of continuous operation.

    Since then, thinking has split into two families:
    """)


@app.cell(hide_code=True)
def _(diagram, mo):
    mo.md(rf"""
    {diagram('laser-architectures', 'Two laser architectures: a ground-based laser fires through the atmosphere at fragments hundreds of kilometres away during brief passes; a rendezvous laser flies tens of metres from one target and works on it for weeks', 'png')}

    **Figure 4.3** The two families of laser debris removal. Our motherships and laser drones are the rendezvous type.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    |  | Ground-based laser | Rendezvous laser |
    |---|---|---|
    | Distance to target | Hundreds of kilometres | Tens of metres (80 m focus in Baral's study) |
    | Power | Tens of kilowatts (ORION: 20–30 kW) | Tens to hundreds of watts |
    | Time on target | Minutes per pass | Continuous, for weeks or months |
    | Best at | Many small fragments | One large object, including de-tumbling |
    | Hard parts | Atmospheric distortion; a powerful ground laser that can hit satellites raises obvious security concerns | Getting there; keeping station; heat and pointing on a small spacecraft |

    A rendezvous laser fits CASCADE better for a simple reason: we already have spacecraft that fly up close to debris. Wada and colleagues, working on a small-satellite version, estimate that lowering a debris satellite of about 100 kg needs on the order of 100 W of average laser power when the laser can stay close for a long time. That's a scale a small spacecraft can supply.

    ## Why short pulses, and why 1064 nm?

    Two design choices in the study are worth understanding, because they come up in every laser-removal paper.

    - **Nanosecond pulses.** A continuous beam mostly heats a surface, and heat soaks into the metal and radiates away. A pulse of a few nanoseconds delivers its energy faster than heat can spread, so a thin surface layer jumps straight to vapour and plasma. That's what produces the recoil.
    - **1064 nm.** This is the wavelength of the neodymium-doped YAG laser, one of the most mature high-power pulsed lasers. It's what most coupling experiments use, including the DLR and Wada measurements, so models of it are the best calibrated. Ground-based concepts like ORION also looked at shorter wavelengths, around 530 nm, which travel through the atmosphere differently. In orbit, with no air in the way, the mature laser wins.

    ## Two jobs for one laser

    | Job | Target | Where the push points | What success looks like |
    |---|---|---|---|
    | Lowering small debris | Fragments too small to be worth a drone | Against the direction of travel | Orbit's low point drops until drag finishes it |
    | De-tumbling large debris | A spinning rocket stage or satellite a chaser can't match | Off-centre, against the spin | Spin slow enough for a chaser to approach (Part 2) |

    Our final deck only used the first job: the motherships' lasers clearing small fragments. This part makes the case for the second, because it fills the gap Part 2 left open.

    ## How a push becomes a brake

    De-tumbling relies on the push pointing along the surface normal. If the laser hits a face that's off to one side of the spin axis, the recoil acts at a distance from that axis, and that's a torque. Aim at the side that's turning toward you and the torque opposes the spin.
    """)


@app.cell(hide_code=True)
def _(diagram, mo):
    mo.md(rf"""
    {diagram('laser-torque', 'Top view of a spinning rocket body: the laser hits the face moving toward it, off-centre; the recoil acts at a lever arm from the spin axis and creates torque against the spin; as the body turns, usable faces come and go, so the laser spot is moved', 'png')}

    **Figure 4.4** Simplified, top-down. The same push that slows the spin also nudges the whole object sideways (see "side effects" below).
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## What happens in one pulse

    It helps to see the numbers at the scale of a single shot. Using the thesis's laser settings and the coupling values measured in the lab (my arithmetic):

    | Step | Value | Why it matters |
    |---|---|---|
    | Pulse energy | 0.5 J in 10 ns | A peak power of 50 MW for an instant, from a modest average |
    | Spot at focus | ~1.6 mm radius, about 0.08 cm² | Concentrates the energy |
    | Fluence on target | ~6 J/cm² | Above the ~3 J/cm² where Wada's group saw impulse start on aluminium alloy, inside the 5–50 J/cm² band where coupling levelled off at about 20 µN·s/J |
    | Push per pulse | ~10 µN·s | 20 µN·s/J × 0.5 J |
    | Pulses per day | ~2 million | 50 per second, firing about 45% of the time |
    | Push per day | ~20 N·s | Tiny per shot, large in total |

    As a sanity check, compare that with what the despin has to remove. The stage starts with about 4,900 kg·m²/s of angular momentum, and the thesis aims the spot about 3.5 m from the centre of mass. Removing all of it at that lever arm takes on the order of **1,400 N·s** of perfectly aimed push. At 20 N·s a day, that's about 70 days of ideal firing. The simulation needed 171 days. The gap is exactly what you'd expect: as the body turns, the surface tilts away from the beam, the effective fluence drops, and some of each push goes sideways instead of against the spin. My back-of-envelope and the thesis agree on the order of magnitude, and the thesis explains the difference.

    ## Does it work on a real rocket stage?

    The best evidence I found is a 2025 Master's thesis by **Dennis Baral** at Hochschule Darmstadt, supervised together with the German Aerospace Center (DLR). He rebuilt DLR's laser–matter interaction code around GPU ray tracing. It tracks how deep each spot has been ablated, models the beam's real shape, handles targets made of several materials, and adjusts the laser settings in a feedback loop. He validated it against analytical solutions and earlier simulations, then ran it on a realistic target. **All the results below are his, not ours.**

    ### The setup

    | Parameter | Value |
    |---|---|
    | Target | Simplified Ariane 42P H10 upper stage, 1,200 kg empty, mostly aluminium sheet |
    | Initial spin | One turn every 36 s (10° a second) about a single axis |
    | Moment of inertia about the spin axis | 28,000 kg·m² |
    | Laser | 1064 nm, 10 ns pulses of 0.5 J, 50 pulses a second (25 W while firing) |
    | Optics | 25 mm aperture focused at 80 m, 1.6 mm waist at focus |

    ### The results

    - **~171 days**: to stop the spin completely, default material model
    - **~57 W**: mean electrical power for the laser, at 20% efficiency
    - **~168 MJ**: of laser light delivered in total; ~29 MJ stays as heat
    - **1.5 cm**: deepest ablation, if the spot isn't managed

    The 57 W figure averages over the whole 171 days: about 11 W of laser light on average, because the laser can only fire when a useful face is in view, divided by 20% laser efficiency. Baral notes it covers the laser alone, not the rest of the servicer.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #### ▶ Run it: Despin time and laser power
    """)


@app.cell
def _(mo):
    # Baral (2025): days to stop a 10°/s spin under five fits of the ablation data (Table 6.2)
    DESPIN_DAYS = {
        "Lower ablation threshold": 121,
        "Default fit × 0.8": 137,
        "Default fit": 171,
        "Default fit × 1.2": 205,
        "Polished aluminium": 238,
    }
    despin_model = mo.ui.dropdown(options=list(DESPIN_DAYS), value="Default fit", label="Ablation model")
    despin_model
    return DESPIN_DAYS, despin_model


@app.cell
def _(
    BRASS,
    DESPIN_DAYS,
    QUIET,
    despin_model,
    finish,
    math,
    mo,
    note,
    np,
    plate,
):
    # Results from Baral (2025), reproduced from the thesis's own numbers
    _I, _omega0 = 28_000, 10
    _L0 = _I * math.radians(_omega0)
    _Q_laser = 168e6                     # J of laser light delivered (default model)
    _days = DESPIN_DAYS[despin_model.value]
    _light_avg = _Q_laser / (_days * 86_400)
    _drift = math.hypot(968.85, 239.55) / 1_200
    _t = np.linspace(0, 240, 400)

    def _spin(days_total):
        w = _omega0 * (1 - _t / days_total)
        return np.where(w >= 0, w, np.nan)

    _fig, _ax = plate("Months, not minutes, and material physics sets how many",
                      "Spin rate over time, schematic: angular momentum falls roughly steadily")
    _ax.fill_between(_t, np.nan_to_num(_spin(121)), _spin(238), color=BRASS, alpha=0.12, linewidth=0)
    _ax.plot(_t, _spin(121), color=QUIET, linewidth=1, linestyle=(0, (3, 3)))
    _ax.plot(_t, _spin(238), color=QUIET, linewidth=1, linestyle=(0, (3, 3)))
    _ax.plot(_t, _spin(_days), color=BRASS, linewidth=2.4)
    note(_ax, _days + 4, 0.35, f"{_days} days")
    _ax.set_xlabel("Days of irradiation"); _ax.set_ylabel("Spin rate, °/s")
    mo.vstack([
        mo.md(f"Starting angular momentum **{_L0:,.0f} kg·m²/s** (thesis: 4,886). Spreading the default model's laser energy over "
              f"**{_days} days** averages **{_light_avg:.1f} W** of light, about **{_light_avg / 0.2:.0f} W** of electricity at 20% efficiency. "
              f"Sideways drift added over the despin: {_drift:.2f} m/s."),
        finish(_fig, _ax, grid="both"),
    ])


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Figure 4.5** The shape of the despin, drawn from the thesis's endpoints, not its plotted data. The shaded band is the spread across different models of how strongly aluminium couples to the laser.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### How sensitive is that?

    Because labs disagree about the coupling coefficient, Baral re-ran the full despin with five different fits to the measured data:
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #### ▶ Run it: Despin days by material model
    """)


@app.cell
def _(BRASS, DESPIN_DAYS, QUIET, despin_model, finish, plate, value):
    _labels = list(DESPIN_DAYS)[::-1]
    _vals = [DESPIN_DAYS[k] for k in _labels]
    _fig, _ax = plate("The biggest unknown is the material, not the laser", "Days to stop a 10°/s spin, by coupling model")
    _ax.barh(_labels, _vals, height=0.56, color=[BRASS if k == despin_model.value else QUIET for k in _labels])
    for _i, _v in enumerate(_vals):
        value(_ax, _v + 4, _i, str(_v))
    _ax.set_xlim(0, 280)
    finish(_fig, _ax)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Figure 4.6** A factor of two between the best and worst case. The two scaled fits are labelled as in the thesis table, which doesn't spell out which way the scaling acts on despin time, so I haven't read more into them.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### The danger: drilling through what you're trying to save

    The most important result isn't the time. It's the depth. Left on the same faces, the simulated laser wore spots down by up to **1.5 cm**. The real stage is built from aluminium sheet between about 3 mm and under 1 mm thick.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #### ▶ Run it: Ablation depth against the tank walls
    """)


@app.cell
def _(BRASS, QUIET, finish, plate, value):
    _depth = {"Deepest simulated ablation": 15, "Thickest tank wall": 3, "Thinnest tank wall": 1}
    _fig, _ax = plate("Unmanaged, the laser would cut through the tank wall", "Millimetres")
    _labels = list(_depth)[::-1]
    _vals = [_depth[k] for k in _labels]
    _ax.barh(_labels, _vals, height=0.56, color=[QUIET, QUIET, BRASS])
    for _i, (_k, _v) in enumerate(zip(_labels, _vals)):
        value(_ax, _v + 0.25, _i, "< 1" if "Thinnest" in _k else str(_v))
    _ax.set_xlim(0, 17)
    finish(_fig, _ax)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Figure 4.7** Punching a hole in a tank would make exactly the fragments the mission exists to prevent. The fix is to keep moving the spot away from faces that are already thin.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Side effects

    - **Drift.** The same pushes add a net sideways velocity, about **0.83 m/s** over the full despin in the simulation. Pointed the right way, that helps lower the orbit. The laser platform has to keep station either way, or the target drifts out of range.
    - **Heat.** Of the ~168 MJ delivered, about 29 MJ stays in the target as heat. Whether that's a problem depends on heat flow and radiative cooling, which the thesis leaves for future work.

    ### Sizing the laser servicer

    Baral's results are about the laser. My job was the spacecraft carrying it, so I worked backwards from his numbers to a rough servicer (my arithmetic, using his figures where they exist):

    | Quantity | Value | Where it comes from |
    |---|---|---|
    | Laser light while firing | 25 W | 0.5 J pulses × 50 per second (thesis) |
    | Average laser light over the despin | ~11 W | 168 MJ ÷ 171 days (thesis) |
    | Share of time the laser can fire | ~45% | 11 ÷ 25: useful faces are only in view part of each turn |
    | Average electrical power for the laser | ~57 W | At 20% laser efficiency (thesis) |
    | Solar panel needed, in sunlight | ~0.14 m² | 57 W ÷ (30% cells × 1,361 W/m²) |
    | Panel needed, averaged over eclipses | ~0.22 m² | Up to 38% of each orbit in shadow at 500 km (Part 1) |
    | Station-keeping distance | ~80 m | The simulated focus length |

    About a fifth of a square metre of solar panel for the laser, plus batteries to ride through eclipses, plus the rest of the spacecraft. That's small-satellite territory. It's why I'm comfortable putting the laser on a dedicated drone fed by the Power and Supply mothership rather than on the mothership itself. Waste heat is the part I can't size from the thesis. A laser that's 20% efficient turns most of its 57 W into heat that the drone has to radiate away.

    ### The heat nobody puts on the slide

    A 20%-efficient laser drawing 57 W turns about **46 W into heat** inside the drone. In vacuum the only way to lose heat is to radiate it, at a rate set by the radiator's temperature to the fourth power (the Stefan–Boltzmann law). For a radiator with emissivity 0.85 running at 300 K, that takes about **0.12 m²** of radiating surface (my arithmetic). Run it at 320 K and it drops to about 0.09 m². That's manageable, but it's the same size as the solar panel feeding the laser, and it has to face cold space rather than the Sun or the target.

    The target heats up too. Of the 168 MJ delivered over the despin, about 29 MJ stays in the stage, averaging only about 2 W over 171 days. That's negligible for a 1,200 kg body as a whole, but it's concentrated in small spots on thin sheet. Whether those spots stay below the temperatures where aluminium weakens is one of the open questions the thesis flags for future work.

    ## How I fit it into CASCADE

    The thesis proves a principle. My job was to work out where a laser would actually sit in our fleet and when it would be used.
    """)


@app.cell(hide_code=True)
def _(diagram, mo):
    mo.md(rf"""
    {diagram('laser-triage', 'Triage with a laser: small fragments go to laser lowering; large slow metal targets go straight to a chaser; fast or non-metallic tumblers are laser-despun first then handed to a chaser', 'png')}

    **Figure 4.8** Where the laser enters triage. The scanner drone's spin and material readings choose between a direct capture and a laser despin first.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #### ▶ Run it: A triage router for debris
    """)


@app.cell
def _(dataclass, mo):
    @dataclass
    class Target:
        name: str
        size_m: float
        spin_deg_s: float
        conductive: bool
        valuable: bool

    MATCHABLE_SPIN = 10     # deg/s a chaser can realistically match (assumption from Part 2)
    CAPTURE_SIZE = 0.1      # m; smaller objects are not worth a drone

    def route(t: Target) -> str:
        if t.size_m < CAPTURE_SIZE:
            return "laser: lower orbit until drag takes over"
        if not t.valuable:
            return "chaser: push onto a controlled reentry"
        if t.spin_deg_s > MATCHABLE_SPIN or not t.conductive:
            return "laser despin first, then hand to a chaser"
        return "chaser: match spin, wrap, capture"

    _catalogue = [
        Target("Paint flake cloud", 0.005, 0.0, True, False),
        Target("Ariane upper stage", 10.0, 10.0, True, True),
        Target("Composite antenna boom", 2.0, 3.0, False, True),
        Target("Fast-tumbling dead satellite", 3.0, 60.0, True, True),
        Target("Degraded panel fragment", 0.5, 2.0, False, False),
    ]
    mo.md("| Object | Route |\n|:--|:--|\n" + "\n".join(f"| {t.name} | {route(t)} |" for t in _catalogue))
    return Target, route


@app.cell
def _(mo):
    tri_size = mo.ui.slider(steps=[0.005, 0.01, 0.05, 0.1, 0.5, 1, 2, 5, 10, 20], value=2, label="Size, m", show_value=True)
    tri_spin = mo.ui.slider(0, 90, step=1, value=5, label="Spin, °/s", show_value=True)
    tri_metal = mo.ui.switch(value=True, label="Conducts (metal)")
    tri_value = mo.ui.switch(value=True, label="Worth recycling")
    mo.vstack([mo.md("**Route your own object**"), mo.hstack([tri_size, tri_spin], justify="start", gap=2),
               mo.hstack([tri_metal, tri_value], justify="start", gap=2)])
    return tri_metal, tri_size, tri_spin, tri_value


@app.cell
def _(Target, mo, route, tri_metal, tri_size, tri_spin, tri_value):
    _t = Target("yours", tri_size.value, tri_spin.value, tri_metal.value, tri_value.value)
    mo.callout(mo.md(f"**Route:** {route(_t)}"), kind="success" if route(_t).startswith("chaser: match") else "info")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    - **Where the laser lives.** On the Power and Supply mothership, or on a dedicated laser drone fed from it. That's where continuous power is, and it ties the laser into the mothership layer I designed in Part 1. The power bill is small by spacecraft standards: tens of watts on average for a despin. Separate research on rendezvous lasers puts lowering a debris satellite of about 100 kg at roughly 100 W of average laser power.
    - **When it's used.** Fragments below capture size get lowered. Fast or non-conductive tumblers get despun first, then handed to a chaser once they're slow enough to match.
    - **Why months are acceptable.** A one-target mission can't wait half a year for a despin. A fleet that lives in orbit can. One laser works on one stage while chasers handle easier targets elsewhere. The endurance argument from Part 1 is what makes slow tools useful.

    ## Comparing the contactless options

    Lasers are one of three ways to push or slow debris without touching it. Each one has a niche:

    | Method | How it pushes | Works on | Range | Main catch |
    |---|---|---|---|---|
    | Eddy-current braking (Part 2) | Induced currents oppose spin | Conductive metal only | A few metres | Only slows spin; useless on composites |
    | Laser ablation | Recoil from vaporised surface | Any surface that ablates | Tens of metres in orbit; hundreds of km from the ground | Slow; risk of burning through thin walls |
    | Ion beam shepherd | Momentum of a directed ion beam | Any surface | About 10–20 m | The shepherd must thrust the other way the whole time |

    CASCADE uses two of the three. Eddy braking comes along with the grapple band because it's nearly free once the coils are there. The laser covers everything the band can't. The ion beam shepherd is the strongest option we left out, and I'd look at it again for targets that only need lowering, not recycling.

    ## What I'd test first

    If I had a lab and a year, this is the order I'd go in. Each step removes the biggest remaining uncertainty for the least money:

    1. **Coupling on real debris materials.** Measure impulse per joule on aged, coated and anodised aluminium samples, not just clean metal. The despin time scales directly with this number, and it's the single biggest spread in the thesis results.
    2. **Depth control.** Run a steered-spot pattern on thin sheet and confirm the wall survives. This is the safety case for the whole idea.
    3. **Torsion-pendulum despin.** Hang a sheet-metal model on a thin wire in a vacuum chamber, set it turning, and slow it with pulses. This is a tabletop version of the thesis's simulation and checks it end to end.
    4. **Multi-axis tumbling in simulation.** Extend the model to targets wobbling about more than one axis, like Envisat, before trusting it on real debris.

    ## What's still unknown

    Baral is clear about the limits of his own work, and so am I about mine:

    | Open question | Why it matters |
    |---|---|
    | Real coupling coefficients for real debris surfaces | The despin time changes by a factor of two across today's estimates |
    | Tumbling about several axes | The simulation spins about one axis; real debris often doesn't |
    | Beam jitter, ablated material landing back on the target, outside forces | Not modelled; each makes the job less efficient |
    | Heat building up in thin walls | Could weaken structure even without a hole |
    | Any demonstration in orbit | Nobody has de-tumbled debris with a laser in space yet |

    The next steps follow from that: measure coupling on real spacecraft materials in the lab, test multi-axis tumbling in simulation, then run a small demonstration in orbit.

    What I took from this part: the physics was the easy part. Whether it works as a mission comes down to time, power, and above all not making the problem worse. The 1.5 cm result changed how I think about every "contactless" method. Contactless doesn't automatically mean harmless.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Part 5: What a six-hour design got wrong
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Six hours is not much time to design a fleet of spacecraft. We made the grand final with CASCADE, and I'm proud of that. Months later I went back through everything we'd written, the report, the slides, the speeches and the shared notes, and checked every claim against a primary source. This part covers what failed that check, what survived it, how we went wrong, and the part of the design I'm most invested in: recycling debris in orbit.

    ## How the errors got in

    The rules let us use the internet freely, and we did. We researched quickly with search engines and AI assistants and pasted the results into a shared notes file. Then the report, slides and speeches were written from those notes. That workflow is fast, and it's also how mistakes spread:
    """)


@app.cell(hide_code=True)
def _(diagram, mo):
    mo.md(rf"""
    {diagram('error-process', 'How errors spread: a confident claim is pasted into shared notes, copied into the report, slides and speech, and never opened at its source; the fix is to open each source and keep one verified fact sheet that everything else draws from', 'png')}

    **Figure 5.1** The failure was in our process, not in any one tool. A single verified fact sheet would have prevented almost every correction in this part.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    The clearest example was our reference list. Our Round 1 report cited eleven sources. When I opened every one of them:
    """)


@app.cell(hide_code=True)
def _(diagram, mo):
    mo.md(rf"""
    {diagram('reference-audit', 'Audit of eleven submitted references: two confirmed, one led to an unrelated report, one returned page not found, one would not load, two could not be confirmed, four plausible but unopened at the time', 'png')}

    **Figure 5.2** An audit of the reference list we submitted. The three outlined blocks are the wrong paper and the two dead links. Every source in this notebook is one I've opened, and each post lists its own at the bottom.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    None of us opened those links on the day. The rule I take from it: **open every source you cite, and quote numbers only from pages you've read.** It costs minutes. Not doing it costs credibility in front of the judges.

    ## What we got wrong, and what's true

    Every row here is corrected in the earlier parts of this notebook:

    | We said | What's true | Corrected in |
    |---|---|---|
    | 130 million untracked fragments, "millimetre to metre class", from NASA | An ESA model estimate for 1 mm–1 cm only; now about 230 million | Part 1 |
    | 13,500 t of LEO debris (130,000 t in one speech) | More than 17,600 t of all objects in all orbits, working satellites included | Part 1 |
    | Grapple band grips aluminium by "magnetic friction" | Eddy currents slow a spin; grip comes from the wrap and electroadhesion | Part 2 |
    | A long tether "eliminates" spin | It slows spin; momentum only leaves if the weight is released | Part 2 |
    | Tether power is free | It comes out of the orbit; the drone pays back its share of the altitude | Part 3 |
    | "Infinite fuel" from debris | A share of the propellant, limited by alloys, cutting and power | Part 3 |
    | Detaching steers the drone, no propellant spent | A trim worth up to about 1 m/s; transfers need tens to hundreds | Part 3 |
    | Lasers push debris with photon momentum | Ablation recoil does it, thousands of times more strongly | Part 4 |
    | A solar furnace at 700°C melts aluminium and titanium | Aluminium melts at 660°C, titanium at about 1,668°C | Below |
    | Debris worth $570 billion to $1.2 trillion | No source I could find; dropped | Below |
    | Reactor supplies 60% of mothership power, solar 40% | A number we made up for the speech; dropped | Part 1 |

    Most of these share a pattern. Each one removes a cost from the claim it's attached to: "free" power, "infinite" fuel, "no thruster fired". Good engineering writing names the cost next to the benefit. Ours named the benefit and left the cost out.

    ## What held up
    """)


@app.cell(hide_code=True)
def _(diagram, mo):
    mo.md(rf"""
    {diagram('scorecard', 'Scorecard: ideas that held up and ideas that needed fixing', 'png')}

    **Figure 5.3** The design held up better than our wording of it. Every fix on the right is a correction to a claim, not a change to the architecture.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Recycling in orbit

    I designed the Recycling mothership. This is where our pitch was most ambitious, so it gets the most careful treatment here. The idea: instead of burning every captured object up in the atmosphere, keep the useful metal in orbit and turn it into things the fleet, and eventually other operators, would otherwise launch from Earth.
    """)


@app.cell(hide_code=True)
def _(diagram, mo):
    mo.md(rf"""
    {diagram('recycling-pipeline', 'Recycling pipeline: captured debris is sorted; aluminium goes to a solar furnace, is cast into rods and finished by additive friction stir deposition into fuel rods and parts; titanium is cut and stored; non-metals are ground and sintered into shielding blocks; hazardous items are made safe or deorbited', 'png')}

    **Figure 5.4** The recycling pipeline as corrected. The competition version melted titanium too and didn't have a path for hazards.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Melting metal with sunlight

    A **solar furnace** uses mirrors to concentrate sunlight onto a small spot, and it burns no propellant. Aluminium is the most common structural metal in debris, and its low melting point is why the furnace works for it. Our design target was "above 700°C". That's enough for aluminium, and nowhere near enough for the rest:
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #### ▶ Run it: Melting points against the solar furnace
    """)


@app.cell
def _(mo):
    MELTING_C = {"Aluminium": 660, "Copper (wiring)": 1_085, "Titanium": 1_668}
    furnace = mo.ui.slider(400, 2000, step=20, value=700, label="Furnace temperature, °C", show_value=True)
    furnace
    return MELTING_C, furnace


@app.cell
def _(BRASS, MELTING_C, QUIET, finish, furnace, note, plate, value):
    _melts = [m for m, t in MELTING_C.items() if t < furnace.value]
    _labels = list(MELTING_C)[::-1]
    _vals = [MELTING_C[k] for k in _labels]
    _fig, _ax = plate(f"A {furnace.value:,} °C furnace melts " + (", ".join(_melts).lower() if _melts else "nothing on the list"),
                      "Melting point, °C")
    _ax.barh(_labels, _vals, height=0.56, color=[BRASS if v < furnace.value else QUIET for v in _vals])
    _ax.axvline(furnace.value, color=BRASS, linewidth=1.6)
    note(_ax, furnace.value + (-20 if furnace.value > 1500 else 20), 2.45, flip=furnace.value > 1500, text=f"furnace {furnace.value:,} °C")
    _ax.set_ylim(-0.6, 2.8)
    for _i, _v in enumerate(_vals):
        value(_ax, max(_v, furnace.value) + 30, _i, f"{_v:,}")
    _ax.set_xlim(0, 2_150)
    finish(_fig, _ax)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Figure 5.5** In our final we claimed the furnace would melt aluminium and titanium. Titanium needs more than twice that temperature, so in the corrected design it's cut and stored instead.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    The furnace has the same weakness as solar arrays. For up to about 38% of every orbit at 500 km the station is in Earth's shadow (Part 1, Figure 7), and a furnace that goes cold for 35 minutes at a time either needs heat storage to ride through or has to process in batches during daylight.

    ### How big would the furnace be?

    Our pitch never sized the furnace, so here's a first pass (my arithmetic, using textbook properties of aluminium):

    | Step | Value |
    |---|---|
    | Heat aluminium from 20°C to 660°C (specific heat ~900 J/kg·K) | ~0.58 MJ per kg |
    | Melt it (latent heat ~397 kJ/kg) | ~0.40 MJ per kg |
    | Total to melt one kilogram | **~0.97 MJ, about 0.27 kWh** |
    | To melt one tonne a day, sunlit only (~62% of each orbit) | ~18 kW absorbed, on average while in sunlight |
    | Mirror area at 1,361 W/m² sunlight, if half reaches the melt | **~27 m²** |

    About 27 m² of mirror for a tonne a day is roughly a 6 m dish. It's large but not absurd, comparable to big deployable antennas already flown. A single 3-tonne rocket stage is mostly aluminium sheet, so this plant would take a few days per stage. That's well matched to a fleet removing several a year. The harder costs are the ones this table leaves out: radiating waste heat, handling molten metal in microgravity, and cutting the stage into furnace-sized pieces without letting chips escape.

    ### Turning melt into parts

    Molten aluminium is cast into feed rods. The plan was then to finish them with **additive friction stir deposition (AFSD)**, a solid-state metal 3D-printing process. Instead of melting metal, it uses friction to make the feedstock soft and stirs it into place below its melting point. That avoids typical casting defects like porosity, and it tends to leave a fine-grained, forged-like structure. The output goes two ways:

    - **Fuel rods** for the drones' Neumann Drives (Part 3). This is the loop that gives CASCADE its name.
    - **Structural parts**, such as brackets, panels and shielding, for the fleet itself first, then possibly for other operators' stations.

    Our competition notes said AFSD makes parts "stronger than the original". That might be true for some alloys in some conditions, but I can't show it for recycled debris metal, so I've dropped the claim.

    ### Using what isn't metal

    In the final round we added a path that earlier proposals didn't have: carbon fibre, ceramics, glass and plastic. They can't be melted into anything useful in a solar furnace, but they don't need to be. Ground into powder and **sintered** (heated and pressed until the particles bond, below melting), mixed scrap becomes dense blocks for radiation and impact shielding. Shielding mainly needs mass and density, not purity. That was the slide titled *"Carbon Fibre. Ceramic. Plastic. We have a plan for all of it."*, and it's the recycling idea I like most. It's also the least proven: nobody has demonstrated sintering in microgravity, so it needs a ground prototype first, which is why our risk table scheduled it for Generation 2.

    ### Has anyone made metal parts in space?

    Yes, and very recently. Before 2024, the ISS had only hosted plastic 3D printers. Then ESA and an Airbus-led team flew the first **metal** 3D printer, which melts stainless-steel wire with a high-power laser:
    """)


@app.cell(hide_code=True)
def _(diagram, mo):
    mo.md(rf"""
    {diagram('metal-printing', "Timeline of ESA's metal 3D printer on the ISS: launched January 2024, first printed S-curve May 2024, first full sample August 2024, second sample December 2024, first sample back on Earth February 2025; recycling debris metal in orbit has not been done", 'png')}

    **Figure 5.6** Dates from ESA and Airbus. The printer used new wire brought up from Earth. Turning orbital scrap into feedstock is the step nobody has taken yet.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    That changes how I see our recycling plan. Two years ago, "print parts in orbit" was the speculative part. Now the open problems are narrower and more concrete:

    - **Feedstock from scrap.** The ESA printer used clean wire from Earth. Debris metal arrives as dirty, mixed-alloy sheet that has to be cut, sorted and cleaned first.
    - **Scale.** The ISS printer makes small samples inside a sealed box. A recycling mothership has to handle rocket-stage panels.
    - **Process.** Laser wire printing, which flew, and friction stir deposition, which we proposed, are different methods. Friction stir deposition has never been run in microgravity.

    ### Who pays for it

    Here I'm cutting claims rather than fixing them. Our notes said all the debris in orbit is worth hundreds of billions of dollars. I couldn't trace that number to any source, so it's gone. An honest version of the business case looks like this:

    | Stage | Who pays | Confidence |
    |---|---|---|
    | Generation 1 | Government contracts for reducing collision risk; recycled aluminium offsets part of the fleet's own propellant | Plausible: governments already fund removal demonstrations |
    | Generation 2 | Selling printed parts, shielding and fuel to other operators in orbit | Speculative: no market for these exists today |
    | Generation 3 | A fleet that builds its own replacement drone parts from debris | Long-shot: depends on everything above working |

    There's one useful reference price now. ESA's prime contract with OHB for ClearSpace-1 is worth **€102 million**, for a mission to remove a single 95 kg satellite. That's a demonstration, so it carries all the first-time costs, and it isn't a fair per-object price for an operational service. But it shows the scale a fleet has to beat. If governments are willing to pay on the order of a hundred million euros to prove that one object can be removed, a fleet that removes several large objects a year, at falling cost per object, has a credible customer before any recycled metal is sold. That's why Generation 1's business case rests on removal contracts, with recycling as an upside rather than the foundation.

    One idea from Round 1 that we dropped by the final was shipping recycled material to a lunar base. It shows up in our early diagram:
    """)


@app.cell(hide_code=True)
def _(diagram, mo):
    mo.md(rf"""
    {diagram('ogs-round-one', 'Early mission diagram: a scout spacecraft classifies debris, a collector captures it with an origami mechanism, an orbital processing station recycles it with a solar furnace, and materials go to a lunar base.', 'jpg')}

    **Figure 5.7** Our Round 1 diagram, from when the project was still called the Orbital Guardian System. Origami capture and lunar delivery were both gone by the final. Getting material from LEO to the Moon costs a large extra Δv for every kilogram, which wipes out the saving from not launching it from Earth.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Who owns the debris?

    We barely mentioned the law in the competition. It may be the hardest problem of all for a recycling fleet.

    - **Ownership never expires.** Under Article VIII of the 1967 Outer Space Treaty, the state that registers a space object keeps jurisdiction and control over it. That doesn't end when the object dies. A dead Soviet rocket stage still belongs to Russia, and removing it without permission is legally touching another country's property.
    - **Damage is a state matter.** The 1972 Liability Convention makes launching states liable for damage their space objects cause, with claims brought state against state. If a CASCADE drone broke a target into fragments that later hit someone's satellite, the question of who pays would go to governments, not companies.
    - **Most debris can't even be identified.** The catalogue knows who owns tracked objects. Nobody can say who owns an untracked 2 cm fragment.

    Look at today's missions with that in mind. ADRAS-J is approaching a *Japanese* rocket stage for Japan's space agency. ClearSpace-1 will remove an *ESA* satellite for ESA. Both chose a target their own side owns, which sidesteps the consent problem entirely. A fleet like ours would need either the same approach, starting with debris owned by its own customers, or international agreements that don't exist yet. Recycling adds one more step: you're not just moving someone's object, you're melting it into your own fuel.

    For triage (Part 1), that means one more test before "valuable": **do we have permission?**

    ## What I'd do differently

    1. **Build the fact sheet first.** One page of verified numbers with links, before anyone writes a slide. Every correction in this part traces back to skipping that.
    2. **Name the cost beside every benefit.** If a sentence says "free", "infinite" or "no propellant", ask what it's actually paid with.
    3. **Fewer subsystems, defended better.** The judges asked about physics, not about how many features we had. Three ideas we could fully defend would have beaten eight we could partly defend.
    4. **Keep the honest risk table.** The slide we titled "What we need to be real about" was the best thing in our deck. That habit should have been applied to every slide, not saved for the last one.

    ## What I'm still unsure about

    Writing this up taught me as much about what we don't know as about what we got wrong. These are the questions I'd want answered before believing CASCADE could fly, roughly in the order I'd attack them:

    1. **Does electroadhesion hold on real debris?** Lab tests use clean aluminium and blanket material. Decades-old surfaces are pitted, sun-baked and charged. A cheap ground test on aged samples would settle a lot.
    2. **How fast is the real cycle time?** Everything about fleet size depends on it, and the only public data point, ADRAS-J, is a single cautious mission.
    3. **How much tether current can we actually collect?** The month-to-deorbit estimate in Part 3 depends on it, and TSS-1R is still the main flight data point.
    4. **Can debris aluminium become thruster propellant?** Flown Neumann Drives burn molybdenum. A ground test on cut, recast debris alloy is the obvious next step.
    5. **Can anything be melted and handled in microgravity at scale?** ESA's printer proves small-scale metal processing in a sealed box; a tonne a day of scrap is a different machine.
    6. **Who will give consent?** No technical result helps if owners won't allow their debris to be moved or melted.

    None of these needs a new spacecraft to start answering. Most can begin in a lab, which is the right place for a six-hour design to go next.

    ## A checklist for the next team

    If you're entering a design competition like MechaThon, here's what I'd pin above the desk, distilled from everything that went wrong and right for us:

    | Before you design | While you design | Before you present |
    |---|---|---|
    | Find the target rate or number that defines success (for us: about five large objects a year) | Write each claim's cost next to its benefit | Open every link in your references |
    | Read what's flying now, not only textbooks (ADRAS-J, ClearSpace-1) | Run the numbers yourself: Δv, energy, mass | Check every number appears the same way in report, slides and speech |
    | Write requirements before solutions | Keep a log of rejected ideas and why | Prepare for the obvious physics question on each subsystem |
    | Check the law and ownership early | Prefer three defended ideas to eight sketched ones | Keep a risk slide, and make it honest |

    ## A demonstration ladder

    No agency would fund a full fleet on paper, and it shouldn't. The real industry has been climbing a ladder one rung at a time, and CASCADE would have to climb the same one. Each rung retires one risk before the next one costs more:

    1. **Inspect.** Fly close to a real uncooperative object and measure how it moves. Astroscale's ADRAS-J did this with an H-IIA upper stage in 2024, closing to within about 15 m. That one mission turned the spin of a real target from an estimate into a measurement.
    2. **Capture one object.** Grab a single, known target and deorbit it. That's ClearSpace-1's job. Until this works, everything after it is speculation.
    3. **Despin before capture.** Slow a tumbling target with a laser or ion beam from a safe distance, then grab it. Nobody has flown this yet, and it's the rung where our Part 4 work would sit.
    4. **Remove several objects with one vehicle.** Prove that the drones can come back and go again, and that the propellant budget in Part 3 holds up over repeated cycles.
    5. **Process material.** Melt and recast a small amount of debris metal in orbit. ESA's metal 3D printer on the ISS is the nearest existing step, and it's still a long way from a furnace that handles a rocket stage.

    Seen this way, CASCADE isn't one mission. It's rungs three to five, and the honest pitch is that the first two are being paid for by someone else right now. A team that wanted to make our idea real would do best to design for rung three first, since a working despin is useful to every capture mission on the ladder whether or not the rest of the fleet ever flies.

    The timeline matters too. ClearSpace-1 isn't planned to launch until around 2029–2030, and ADRAS-J's follow-on capture mission is still ahead. If each rung takes a few years and depends on the one before, a despin demonstration is realistically an early-2030s mission, multi-object removal comes after that, and in-orbit recycling of debris metal is a decade or more away. That's slower than our pitch implied, but it isn't a reason to stop. Most of the rungs are useful on their own, so a programme can be paid for one step at a time instead of betting everything on the last one.

    ## Where this leaves CASCADE

    Take away the overstated claims and what's left is still a good design. It's a fleet that keeps working without trips back to Earth. It sorts debris before spending propellant on it, captures only what's worth catching, slows tumblers without touching them, gets some power from the orbit and some fuel from its targets, and turns part of what it collects into shielding and parts. Each piece is backed by published research. None of it has flown together yet. That's an honest place for a six-hour design to end up, and I'd rather publish that version than the one we pitched.

    Thanks to Ruhul, Abrar and Dipro for six hours I'd happily do again.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Sources

    Every source below was opened and checked while writing this up.

    - ESA Space Debris Office, [Space debris by the numbers](https://sdup.esoc.esa.int/discosweb/statistics/embed/bythenumbers) (November 2026) and the [ESA Space Environment Report 2025](https://www.esa.int/Space_Safety/Space_Debris/ESA_Space_Environment_Report_2025)
    - ESA, [About space debris](https://www.esa.int/Space_Safety/Space_Debris/About_space_debris)
    - J.-C. Liou, [Active Debris Removal and the Challenges for Environment Remediation](https://ntrs.nasa.gov/citations/20120013266) and [an ADR parametric study for LEO](https://ntrs.nasa.gov/api/citations/20110011986/downloads/20110011986.pdf), NASA Orbital Debris Program Office
    - G. S. Aglietti et al., [RemoveDEBRIS: an in-orbit demonstration](https://resolve.cambridge.org/core/services/aop-cambridge-core/content/view/88B966915E7A3BD6F0B047A38FF713D2/S0001924019001362a.pdf/removedebris-an-in-orbit-demonstration-of-technologies-for-the-removal-of-space-debris.pdf), The Aeronautical Journal (2020); [SatNews on the harpoon test](https://satnews.com/2019/02/18/sstls-removedebris-satellite-has-removed-debris-successful-capture-mission/) (2019)
    - Astroscale, [ELSA-d demonstrates repeated magnetic capture](https://www.astroscale.com/news/astroscales-elsa-d-successfully-demonstrates-repeated-magnetic-capture) (2021)
    - N. Ortiz Gómez and S. J. I. Walker, [Eddy currents applied to de-tumbling of space debris](https://eprints.soton.ac.uk/376906), Acta Astronautica 114 (2015)
    - [An application of eddy current effect on the active detumble of uncontrolled satellite](https://scholar.hit.edu.cn/en/publications/an-application-of-eddy-current-effect-on-the-active-detumble-of-u/), IEEE Transactions on Magnetics 55(12) (2019)
    - NASA Glenn, [thrust measurements of a metal plasma thruster](https://ntrs.nasa.gov/api/citations/20240007160/downloads/Mackey_FRANKOVICH%20et%20al_IEPC24_V5.pdf) (IEPC 2024)
    - Via Satellite, [Neumann Space on orbital debris as fuel](https://satellitetoday.com/newspace/2017/08/01/neumann-space-exec-new-potential-use-orbital-debris) (2017)
    - D. Keil, S. Scharring et al., [Modification of space debris trajectories through lasers](https://mdpi.com/2226-4310/10/11/947), Aerospace 10, 947 (2023)
    - S. Wada et al., [Laser ablation induced impulse study for removal of space debris](https://link.springer.com/article/10.1007/s00339-022-05983-2), Applied Physics A 128, 932 (2022)
    - D. Baral, *Laser-Ablative De-Tumbling of Space Debris Objects*, Master's thesis, Hochschule Darmstadt with DLR (2025)
    - FCC, [Second Report and Order adopting the 5-year deorbit rule](https://docs.fcc.gov/public/attachments/FCC-22-74A1_Rcd.pdf) (FCC 22-74, 2022)
    - J. Murray et al., [Observations of small debris from the Cosmos 1408 anti-satellite test](https://ntrs.nasa.gov/citations/20220011989), NASA ODPO (2022)
    - Astroscale, [ADRAS-J achieves historic 15-meter approach to space debris](https://www.astroscale.com/news/astroscales-adras-j-achieves-historic-15-meter-approach-to-space-debris) (2024)
    - Via Satellite, [ESA, OHB and ClearSpace move forward on active debris removal mission](https://www.satellitetoday.com/technology/2026/11/18/esa-ohb-and-clearspace-move-forward-on-active-debris-removal-mission/) (November 2026)
    - D. Kucharski, G. Kirchner et al., [Attitude and spin period of space debris Envisat measured by satellite laser ranging](https://boris-portal.unibe.ch/handle/20.500.12422/154494), IEEE TGRS (2014)
    - USC SERC and JPL, [REACCH: Reactive Electro-Adhesive Capture Cloth](https://ntrs.nasa.gov/citations/20220000823) (2020)
    - C. Bombardelli and J. Peláez, [Ion Beam Shepherd for contactless space debris removal](https://arxiv.org/abs/1102.1289), JGCD 34(3) (2011)
    - NASA, [The TSS-1R electrodynamic tether experiment: scientific and technological results](https://ntrs.nasa.gov/citations/20000025437)
    - Australian Defence Magazine, [Neumann Space successfully tests propulsion system in orbit](https://www.australiandefence.com.au/defence/cyber-space/neumann-space-successfully-tests-propulsion-system) (2023)
    - C. R. Phipps et al., [ORION: clearing near-Earth space debris using a 20-kW Earth-based pulsed laser](https://space.nss.org/wp-content/uploads/1996-ORION-Clearing-Near-Earth-Space-Debris-Using-Pulsed-Laser-Phipps.pdf), Laser and Particle Beams 14(1) (1996)
    - ESA, [Metal made in space lands on Earth](https://www.esa.int/ESA_Multimedia/Images/2025/02/Metal_made_in_space_lands_on_Earth) (2025)
    - UNOOSA, [Convention on International Liability for Damage Caused by Space Objects](https://www.unoosa.org/oosa/en/ourwork/spacelaw/treaties/introliability-convention.html)

    A longer, illustrated version of each part is on [Raian's blog](https://kairo-2081.github.io/portfolio/blog/).
    """)


if __name__ == "__main__":
    app.run()
