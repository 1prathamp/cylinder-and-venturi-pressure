"""Plots the pressure around the cylinder, saved as images/cylinder.png."""
import matplotlib
matplotlib.use("Agg")  # no window, just save the file
import matplotlib.pyplot as plt

from compare_cylinder import TAPS, read_lab, read_pressure, read_published, without_walls

BLUE = "#2a55d6"
LIGHT_BLUE = "#8fa8ee"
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

figure, (left, right) = plt.subplots(1, 2, figsize=(10, 5), sharey=True, layout="constrained")

slow, fast = read_lab()


def split(points):
    """Plots want all the angles in one list and all the pressures in another."""
    angles = []
    pressures = []
    for angle, pressure in points:
        angles.append(angle)
        pressures.append(pressure)
    return angles, pressures


# the published measurements go in both pictures, as a grey line
for axes in (left, right):
    angles, pressures = split(read_published())
    axes.plot(angles, pressures, color=GREY, linewidth=2, label="Published, Cantwell and Coles")

# left: our lab, as measured and with the effect of the walls taken out
left.plot(TAPS, fast, "s", color=ORANGE, markersize=8, label="Our lab, 40 Hz")
left.plot(TAPS, slow, "o", color=ORANGE, markersize=8, markerfacecolor="white",
          markeredgewidth=2, label="Our lab, 20 Hz")
left.plot(TAPS, without_walls(fast), "x", color=DARK, markersize=8, markeredgewidth=2,
          label="40 Hz with the walls taken out")
left.set_title("Our lab")

# right: the simulation, with the tunnel walls and with the walls far away
angles, pressures = split(read_pressure(71400, "tunnel", "transition", 1))
right.plot(angles, pressures, color=BLUE, linewidth=2, label="OpenFOAM, in our tunnel")
angles, pressures = split(read_pressure(71400, "open", "transition", 1))
right.plot(angles, pressures, "--", color=LIGHT_BLUE, linewidth=2, label="OpenFOAM, walls far away")
right.plot(TAPS, fast, "s", color=ORANGE, markersize=8, label="Our lab, 40 Hz")
right.set_title("The simulation")

for axes in (left, right):
    axes.set_xlabel("Angle from the front, in degrees")
    axes.set_xticks([0, 36, 72, 108, 144, 180])
    axes.legend(frameon=False, loc="upper right", fontsize=9)
left.set_ylabel("Pressure coefficient")
figure.savefig("images/cylinder.png", dpi=160)
