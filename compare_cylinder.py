"""Gets the pressure around the cylinder from each run and saves the comparison to results/."""
import math
import os

# every run I did: (Reynolds number, walls, flow model, mesh size). Mesh 1 is the normal one.
RUNS = [
    (71400, "tunnel", "transition", 0.67),  # coarser mesh
    (71400, "open", "transition", 0.67),
    (71400, "tunnel", "turbulent", 0.67),
    (71400, "open", "turbulent", 0.67),
    (71400, "tunnel", "transition", 1),
    (71400, "open", "transition", 1),
    (71400, "tunnel", "turbulent", 1),
    (71400, "open", "turbulent", 1),
    (71400, "tunnel", "transition", 1.5),  # finer mesh
    (34100, "tunnel", "transition", 1),
    (34100, "open", "transition", 1),
]

# our cylinder is 2 inches wide in a tunnel that is 14 inches high
BLOCKAGE = 2 / 14

# where the holes in our cylinder are, in degrees from the front
TAPS = [0, 18, 36, 54, 72, 90, 108, 126, 144, 162, 180]


def run_folder(re, walls, flow, mesh):
    """Where run_cylinder.sh put this run."""
    return f"runs/cylinder-re{re}-{walls}-{flow}-mesh{mesh}"


def read_columns(path):
    """Reads a file full of numbers. Gives back a list of rows."""
    rows = []
    with open(path) as file:
        for line in file:
            if line.startswith("#"):  # just a heading, skip it
                continue
            row = []
            for word in line.replace(",", " ").split():
                row.append(float(word))
            rows.append(row)
    return rows


def last_folder(folder):
    """There's a folder for each time it saved, and I want the last one."""
    last = "0"
    for name in os.listdir(folder):
        if float(name) > float(last):
            last = name
    return folder + "/" + last


def value_at(points, angle):
    """Reads between two points, because the simulation doesn't have one exactly at our angle."""
    for i in range(len(points) - 1):
        a1, v1 = points[i]
        a2, v2 = points[i + 1]
        if a1 <= angle <= a2:
            return v1 + (v2 - v1) * (angle - a1) / (a2 - a1)
    # past the first or last point, so take the nearest one
    if angle < points[0][0]:
        return points[0][1]
    return points[-1][1]


def read_pressure(re, walls, flow, mesh):
    """The average pressure around the cylinder, as rows of angle and pressure coefficient."""
    folder = last_folder(run_folder(re, walls, flow, mesh) + "/postProcessing/surfacePressure")

    # pressure of the air coming in, far in front of the cylinder
    total = 0
    count = 0
    for x, y, z, pressure in read_columns(folder + "/inlet.xy"):
        total += pressure
        count += 1
    far_away = total / count

    points = []
    for x, y, z, pressure in read_columns(folder + "/cylinder.xy"):
        # 0 degrees is the front, and the front is on the left
        angle = math.degrees(math.atan2(abs(y), -x))
        # speed and density are 1, so half rho V^2 is just 0.5
        points.append((angle, (pressure - far_away) / 0.5))
    points.sort()

    # the top and the bottom have the same angles, so average the two
    both = []
    for i in range(0, len(points), 2):
        angle = (points[i][0] + points[i + 1][0]) / 2
        cp = (points[i][1] + points[i + 1][1]) / 2
        both.append((angle, cp))
    return both


def at_taps(points):
    """The pressure coefficient at our 11 holes."""
    values = []
    for angle in TAPS:
        values.append(value_at(points, angle))
    return values


def wake_average(values):
    """The average behind the cylinder, from the hole at 90 degrees to the one at 180."""
    return sum(values[5:]) / 6


def pressure_drag(values):
    """The drag from the pressure, added up around the cylinder from the 11 holes."""
    drag = 0
    for i in range(10):
        a1 = math.radians(TAPS[i])
        a2 = math.radians(TAPS[i + 1])
        drag += (values[i] * math.cos(a1) + values[i + 1] * math.cos(a2)) / 2 * (a2 - a1)
    return drag


def speed_up(drag):
    """How much faster the air goes because the walls squeeze it. Allen and Vincenti (1944)."""
    return 1 + math.pi ** 2 / 12 * BLOCKAGE ** 2 + drag * BLOCKAGE / 4


def without_walls(values):
    """Turns pressures measured in the tunnel into what they would be without the walls."""
    speed = speed_up(pressure_drag(values))
    corrected = []
    for cp in values:
        corrected.append(1 - (1 - cp) / speed ** 2)
    return corrected


def read_lab():
    """Our lab values at the 11 holes, first at 20 Hz and then at 40 Hz."""
    slow = []
    fast = []
    with open("reference/lab-cylinder.csv") as file:
        next(file)  # skip the headings
        for line in file:
            angle, cp_slow, cp_fast = line.split(",")
            slow.append(float(cp_slow))
            fast.append(float(cp_fast))
    return slow, fast


def read_published():
    """Cantwell and Coles (1983), as rows of angle and pressure coefficient."""
    points = []
    with open("reference/cantwell-coles-1983.csv") as file:
        next(file)  # where it's from
        next(file)  # the headings
        for line in file:
            angle, cp = line.split(",")
            points.append((float(angle), float(cp)))
    return points


def read_forces(re, walls, flow, mesh):
    """Average drag, and how many times it shed vortices per time unit (the Strouhal number)."""
    path = run_folder(re, walls, flow, mesh) + "/postProcessing/forceCoeffs/0/forceCoeffs.dat"
    times = []
    drags = []
    lifts = []
    for row in read_columns(path):
        # each row is: time, moment, drag, lift, and then stuff I don't need
        if row[0] > 30:  # skip the start
            times.append(row[0])
            drags.append(row[2])
            lifts.append(row[3])

    # the time steps aren't all the same, so weigh each drag by how long it lasted
    total = 0
    for i in range(1, len(times)):
        total += drags[i] * (times[i] - times[i - 1])
    drag = total / (times[-1] - times[0])

    # every time the lift goes from minus to plus, a new cycle starts
    middle = sum(lifts) / len(lifts)
    starts = []
    for i in range(1, len(lifts)):
        if lifts[i - 1] < middle <= lifts[i]:
            # on the finest mesh the lift wiggles, so ignore crossings less than 3 after the last one
            if len(starts) == 0 or times[i] - starts[-1] > 3:
                starts.append(times[i])
    strouhal = (len(starts) - 1) / (starts[-1] - starts[0])
    return drag, strouhal


def test_formulas():
    """Tries the formulas where I already know the answer, so I know they work."""
    # perfect flow without friction, 1 - 4 sin^2, has no drag at all
    perfect = []
    for angle in TAPS:
        perfect.append(1 - 4 * math.sin(math.radians(angle)) ** 2)
    assert abs(pressure_drag(perfect)) < 0.000001
    # the front stays at 1 whatever the walls do, because the air stops there
    assert abs(without_walls([1.0] * 11)[0] - 1) < 0.000001
    # halfway between two points is the average
    assert value_at([(0, 1.0), (10, 3.0)], 5) == 2.0


def main():
    test_formulas()

    rows = []  # name, then the 11 pressures
    slow, fast = read_lab()
    rows.append(("lab 20 Hz", slow))
    rows.append(("lab 20 Hz without walls", without_walls(slow)))
    rows.append(("lab 40 Hz", fast))
    rows.append(("lab 40 Hz without walls", without_walls(fast)))
    rows.append(("Cantwell and Coles", at_taps(read_published())))

    forces = ["reynolds,walls,flow,mesh,drag,strouhal"]
    for re, walls, flow, mesh in RUNS:
        values = at_taps(read_pressure(re, walls, flow, mesh))
        name = f"OpenFOAM {re} {walls} {flow} mesh {mesh}"
        rows.append((name, values))
        if walls == "tunnel":
            rows.append((name + " without walls", without_walls(values)))
        drag, strouhal = read_forces(re, walls, flow, mesh)
        forces.append(f"{re},{walls},{flow},{mesh},{drag:.3f},{strouhal:.3f}")

    with open("results/cylinder.csv", "w") as file:
        heading = "case"
        for angle in TAPS:
            heading += f",cp_{angle}"
        file.write(heading + ",wake_average\n")
        for name, values in rows:
            line = name
            for value in values:
                line += f",{value:.2f}"
            line += f",{wake_average(values):.2f}"
            print(line)
            file.write(line + "\n")

    with open("results/cylinder-forces.csv", "w") as file:
        for line in forces:
            print(line)
            file.write(line + "\n")


# only run main() when I run this file, not when the plot script borrows its functions
if __name__ == "__main__":
    main()
