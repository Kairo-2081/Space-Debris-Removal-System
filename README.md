![CASCADE: a fleet that sorts, captures and recycles orbital debris. MechaThon 2026 grand finalist, top 8 of 25.](figures/cover.jpg)

<div align="center">

**A fleet of motherships and drones that clears low Earth orbit and turns what it catches into its own fuel.**

[![Run in your browser](https://img.shields.io/badge/Run_in_your_browser-no_install-8a6424?style=for-the-badge)](https://kairo-2081.github.io/portfolio/notebook/)
[![Read the blog series](https://img.shields.io/badge/Read_the_blog_series-5_parts-1f2328?style=for-the-badge)](https://kairo-2081.github.io/portfolio/blog/)

[![marimo](https://img.shields.io/badge/marimo-reactive_notebook-1f2328)](https://marimo.io)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-3776AB)](https://www.python.org)
[![License: MIT](https://img.shields.io/badge/license-MIT-59636e)](LICENSE)
[![বাংলায় পড়ুন](https://img.shields.io/badge/%E0%A6%AC%E0%A6%BE%E0%A6%82%E0%A6%B2%E0%A6%BE%E0%A6%AF%E0%A6%BC_%E0%A6%AA%E0%A6%A1%E0%A6%BC%E0%A7%81%E0%A6%A8-Bangla_edition-8a6424)](https://kairo-2081.github.io/portfolio/blog/bn/)

</div>

| At a glance | |
|:--|:--|
| **Competition** | BUET ME MechaThon 2026 |
| **Result** | Grand finalists, top 8 of 25 teams |
| **Team** | Team Expectro Petroleum, BUET |
| **What's here** | The full design as a reactive Python notebook: write-up, calculations, 12 charts, 28 diagrams and live controls |

## The problem

The brief asked for one thing: **break the one-to-one ratio in active debris removal.** Every cleanup spacecraft flown so far has spent nearly all its propellant catching one or two targets.

| Number | What it counts |
|--:|:--|
| **47,450** | objects tracked and catalogued |
| **~1.5 million** | pieces between 1 and 10 cm, too small to track, big enough to break a satellite |
| **17,600+ t** | of hardware in Earth orbit |
| **~5 a year** | large objects to remove to keep the population roughly stable (NASA modelling) |

Counts from ESA's Space Debris Office, November 2026. The catch in the last line: five a year, every year, from a system that never goes home to refuel.

## Our answer

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="figures/dark/cascade-architecture.png">
  <img alt="CASCADE architecture: three motherships support drones that detect, triage, capture and recycle debris" src="figures/cascade-architecture.png">
</picture>

CASCADE (Constellated, Autonomous, Self-sustaining Chain for Active Debris Elimination) is a fleet, not a hero spacecraft.

- **Three motherships stay in orbit.** Power and Supply refuels everything. Drone Carrier launches, docks and repairs drones. Recycling turns captured aluminium into fuel rods, parts and shielding.
- **Triage comes before propellant.** Radar and scanner drones feed one catalogue, and a person approves every capture. Only objects worth it cost a chaser any fuel.
- **Capture is soft.** A grapple band wraps the target. Its coils slow the spin with eddy currents, the wrap and an electroadhesive layer hold it, and a weighted tether takes off what's left of the spin.
- **The target pays for the trip.** An electrodynamic tether generates power while dragging the debris down, and a metal plasma thruster burns aluminium cut from earlier targets.
- **Lasers handle what can't be grabbed.** Ablation lowers small fragments and slows fast or non-metallic tumblers before a chaser moves in.

### One capture, start to finish

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="figures/dark/capture-flow.png">
  <img alt="Capture flow: measure spin; if rotating, match spin, wrap the grapple band and unspool a weighted tether; if stable, fire a tethered pad and reel in; then the tether generates power while dragging the stack down, the drone strips useful material, and the debris goes to recycling or reentry" src="figures/capture-flow.png">
</picture>

### Each target pays toward the next

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="figures/dark/fuel-loop.png">
  <img alt="Debris to fuel loop: the chaser shears aluminium from captured debris; the Recycling mothership melts and casts it into rods; rods are loaded into Neumann Drives; drones fly to the next target" src="figures/fuel-loop.png">
</picture>

## Play with it

The notebook is written in [marimo](https://marimo.io): plain Python, but reactive. Move a control and every number and chart that depends on it updates. The [browser version](https://kairo-2081.github.io/portfolio/notebook/) runs the same Python inside your browser, so there is nothing to install.

| Part | Topic | What you can change |
|:--|:--|:--|
| 1 | The problem and the architecture | Altitude and plane change for the speed-change chart; altitude for time in Earth's shadow |
| 2 | Capturing a tumbling object | Starting spin, end-weight and tether length for yo-yo despin |
| 3 | Power and propulsion from debris | Tether length and stack mass; drone mass and speed change for the rocket equation |
| 4 | Laser ablation and de-tumbling | The ablation model behind despin time and power; size, spin and material for the triage router |
| 5 | What we got wrong, and recycling | Furnace temperature against the melting points |

## What we got wrong

After the competition we checked every claim in our report, slides and speech against a primary source. The design held up; several of our claims didn't. Part 5 covers each one; the main corrections:

| We said | What's true |
|:--|:--|
| 130 million untracked fragments, "millimetre to metre class" | An ESA model estimate for 1 mm to 1 cm only; now about 230 million |
| The grapple band grips aluminium by "magnetic friction" | Eddy currents slow a spin; the grip comes from the wrap and electroadhesion |
| A long tether "eliminates" spin | It slows spin; momentum only leaves if the weight is released |
| Tether power is free | It comes out of the orbit: the stack pays in altitude |
| "Infinite fuel" from debris | A share of the propellant, limited by alloys, cutting and power |
| Lasers push debris with photon momentum | Ablation recoil does it, thousands of times more strongly |
| A 700 °C solar furnace melts aluminium and titanium | Aluminium melts at 660 °C, titanium at about 1,668 °C |
| Debris is worth $570 billion to $1.2 trillion | No source we could find; dropped |

Our own calculations are labelled as such in the notebook; results from other people's work, such as the laser simulation in Part 4, are credited where they appear.

## Run it on your machine

You need Python 3.11 or newer. In PowerShell:

```powershell
git clone https://github.com/Kairo-2081/Space-Debris-Removal-System
cd Space-Debris-Removal-System
python -m pip install -r requirements.txt
python -m marimo run cascade.py
```

`marimo run` opens the notebook as an app with its controls. Use `python -m marimo edit cascade.py` to change the code.

## Repository layout

```text
.
├── cascade.py        the whole project as a marimo notebook: write-up, calculations, charts and controls
├── figures/          diagrams, light and dark/ (the notebook loads them from GitHub)
├── fonts/            Manrope, used by the charts (SIL OFL)
├── requirements.txt
└── LICENSE           MIT for the code and text; fonts under their own licence
```

## Team

**Team Expectro Petroleum**, BUET

| Member | Role |
|:--|:--|
| Md. Ruhul Amin | Team lead |
| Abrar Sarowar Alve | Team member |
| Dipro Sarker Arnob | Team member |
| Raian Rashid Mayel | Mothership architecture, in-orbit recycling, laser ablation and de-tumbling |

## Sources

The full list is at the end of `cascade.py`. The main ones are ESA's Space Debris Office statistics, NASA Orbital Debris Program Office studies (Liou), the RemoveDEBRIS and ELSA-d mission reports, eddy-current detumbling research (Ortiz Gómez and Walker, 2015), NASA Glenn's metal plasma thruster tests, laser ablation coupling measurements from DLR (2023) and Wada et al. (2022), and Dennis Baral's 2025 Master's thesis on laser-ablative de-tumbling.

## License

MIT for the code and text. The fonts are under the SIL Open Font License 1.1 (see `fonts/OFL.txt`).
