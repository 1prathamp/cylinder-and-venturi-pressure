"""Plots the pressure along the venturi tube, saved as images/venturi.png."""
import matplotlib
matplotlib.use("Agg")  # no window, just save the file
import matplotlib.pyplot as plt

from compare_venturi import flow_at_taps, perfect_pressure, read_lab, read_wall
from compare_cylinder import value_at

BLUE = "#2a55d6"
ORANGE = "#e0620d"
DARK = "#15171f"
GREY = "#555b6e"

# make the plot look a bit nicer
plt.rcParams.update({
    "font.size": 11, "text.color": DARK, "axes.labelcolor": DARK, "axes.edgecolor": GREY,
    "xtick.color": GREY, "ytick.color": GREY, "axes.spines.top": False,
    "axes.spines.right": False, "axes.grid": True, "axes.grid.axis": "y",
    "grid.color": "#dfe2ea", "axes.axisbelow": True,
})

figure, (top, bottom) = plt.subplots(2, 1, figsize=(9, 7), sharex=True, layout="constrained")

positions = []
diameters = []
lab = []
for position, diameter, pressure in read_lab():
    positions.append(position)
    diameters.append(diameter)
    lab.append(pressure)

# top: the pressure
wall = read_wall(16.39, 3, 1)
x = []
y = []
for position, pressure in wall:
    if position >= -0.5:  # skip the extra pipe in front
        x.append(position)
        y.append(pressure)
top.plot(x, y, color=BLUE, linewidth=2, label="OpenFOAM")

# Bernoulli has no friction in it. 16.91 m/s is what our throat pressure gives
perfect = []
for diameter in diameters:
    perfect.append(perfect_pressure(16.91, diameter))
top.plot(positions, perfect, "--", color=GREY, linewidth=1.5, marker=".", label="Bernoulli, no friction")
top.plot(positions, lab, "s", color=ORANGE, markersize=8, label="Our lab")
top.set_ylabel("Pressure compared to the inlet, in Pa")
top.legend(frameon=False, loc="lower right", fontsize=9)

# bottom: the air flow worked out the lab's way at each hole. It should be the same everywhere
simulated = []
for position in positions:
    simulated.append(value_at(wall, position))
bottom.plot(positions, flow_at_taps(simulated, diameters), "o-", color=BLUE, linewidth=2, markersize=8,
            label="OpenFOAM, worked out the lab's way")
bottom.plot(positions, flow_at_taps(lab, diameters), "s", color=ORANGE, markersize=8, label="Our lab")
real = 16.39 * 3.14159 / 4 * (3 * 0.0254) ** 2
bottom.axhline(real, color=GREY, linestyle="--", linewidth=1.5, label="Real flow in the simulation")
bottom.set_ylim(0, 0.1)
bottom.set_ylabel("Air flow, in m³/s")
bottom.set_xlabel("Distance from the first hole, in inches")
bottom.legend(frameon=False, loc="lower right", fontsize=9)
figure.savefig("images/venturi.png", dpi=160)
