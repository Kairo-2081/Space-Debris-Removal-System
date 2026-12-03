![CASCADE: a fleet that sorts, captures and recycles orbital debris. MechaThon 2026 grand finalist, top 8 of 25.](figures/cover.jpg)

<div align="center">

**[Open the notebook](cascade.ipynb)** · [read it in your browser with light and dark modes](https://kairo-2081.github.io/portfolio/notebook/) · [illustrated blog series](https://kairo-2081.github.io/portfolio/blog/)

</div>

![CASCADE architecture: three motherships support drones that sort, capture and recycle debris](figures/cascade-architecture.png)

## The problem

The competition brief asked for one thing: **break the one-to-one ratio in active debris removal.** Every cleanup spacecraft flown so far has spent nearly all its propellant catching one or two targets. Low Earth orbit now holds about 47,000 tracked objects, an estimated 1.5 million pieces between 1 and 10 cm, and more than 17,600 tonnes of hardware in total (ESA, November 2026). NASA modelling shows that removing about five large objects a year keeps the population roughly stable, but only if one system can keep doing it without going back to Earth.

## Our answer

CASCADE (Constellated, Autonomous, Self-sustaining Chain for Active Debris Elimination) is a fleet, not a single spacecraft:

- **Three kinds of mothership** stay in orbit: Power and Supply (reactor plus solar, refuels everything), Drone Carrier (launches, docks and repairs drones), and Recycling (turns captured aluminium into fuel rods, parts and shielding).
- **Triage before action.** Radar and scanner drones feed one catalogue, and a person approves every capture or destroy call. Only valuable objects cost a chaser any propellant.
- **Soft capture.** A grapple band wraps the target. Its coils slow the spin with eddy currents, and the wrap plus an electroadhesive layer hold it. A weighted tether slows what's left of the spin.
- **Power and propellant from the target.** An electrodynamic tether generates electricity while dragging the debris down, and a metal plasma thruster burns aluminium cut from the debris.
- **Lasers for what can't be grabbed.** Ablation lowers small fragments and de-tumbles fast or non-metallic targets before a chaser moves in.

## What's in the notebook

| Part | Topic | What you can run |
|---|---|---|
| 1 | The problem and the architecture | Debris population, impact energy, Δv for orbit changes, eclipse fraction by altitude |
| 2 | Capturing a tumbling object | Yo-yo despin with a weighted tether |
| 3 | Power and propulsion from debris | Tether voltage, the altitude it costs, rocket-equation comparison |
| 4 | Laser ablation and de-tumbling | Ablation vs light pressure, despin power and time, a triage router |
| 5 | What we got wrong, and recycling | Melting points against the solar furnace |

The notebook is written up after the competition. Every claim was checked against a primary source, and Part 5 lists what we got wrong in the original entry and how it was corrected. Our own calculations are labelled as such; results from other people's work, such as the laser simulation in Part 4, are credited where they appear.

## Run it

You need Python 3.10 or newer. In PowerShell:

```powershell
git clone https://github.com/Kairo-2081/Space-Debris-Removal-System
cd Space-Debris-Removal-System
python -m pip install -r requirements.txt
python -m jupyter lab cascade.ipynb
```

The saved notebook already contains every output, so it also reads fine on GitHub without running anything. Change an input (an altitude, a tether length, a stack mass) and re-run the cell to see what moves.

## Repository layout

```text
.
├── cascade.ipynb     the whole project: write-up, calculations and charts
├── cascade_style.py  the chart style shared by every plot (CASCADE_THEME=dark for dark charts)
├── figures/          diagrams drawn for the blog (the notebook loads them from GitHub)
├── fonts/            Manrope, used by the charts (SIL OFL)
├── requirements.txt
└── LICENSE           MIT for the code and text; fonts under their own licence
```

## Team

**Team Expectro Petroleum**, BUET

- Md. Ruhul Amin (lead)
- Abrar Sarowar Alve
- Dipro Sarker Arnob
- Raian Rashid Mayel: mothership architecture, in-orbit recycling, laser ablation and de-tumbling

## Sources

The full list is at the end of the notebook. The main ones are ESA's Space Debris Office statistics, NASA Orbital Debris Program Office studies (Liou), the RemoveDEBRIS and ELSA-d mission reports, eddy-current detumbling research (Ortiz Gómez and Walker, 2015), NASA Glenn's metal plasma thruster tests, laser ablation coupling measurements from DLR (2023) and Wada et al. (2022), and Dennis Baral's 2025 Master's thesis on laser-ablative de-tumbling.

## License

MIT for the code and text. The fonts are under the SIL Open Font License 1.1 (see `fonts/OFL.txt`).
