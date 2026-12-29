"""Gets the pressure along the venturi tube and saves the comparison to results/venturi.csv."""
import math

from compare_cylinder import last_folder, read_columns, value_at

DENSITY = 1.23  # kg/m^3, the value we used in the lab
INCH = 0.0254   # metres

# every run I did: (speed at the inlet, inches of pipe in front, mesh size). Mesh 1 is the normal one.
RUNS = [
    (16.91, 3, 1),     # the speed our lab formula gave at the throat
    (16.39, 3, 1),     # the speed that gives our measured throat pressure
    (16.39, 3, 0.67),  # coarser mesh
    (16.39, 3, 1.5),   # finer mesh
    (16.39, 30, 1),    # a long pipe in front instead of a short one
]


def read_lab():
    """Our lab values, as rows of position, diameter and pressure compared to the inlet."""
    rows = []
    with open("reference/lab-venturi.csv") as file:
        next(file)  # skip the headings
        for line in file:
            tap, position, diameter, pressure = line.split(",")
            rows.append((float(position), float(diameter), float(pressure)))
    return rows


def read_wall(speed, pipe, mesh):
    """Pressure along the wall in Pa, compared to the inlet hole. Rows of position in inches and pressure."""
    folder = last_folder(f"runs/venturi-{speed}-pipe{pipe}-mesh{mesh}/postProcessing/wallPressure")
    points = []
    for x, y, z, pressure in read_columns(folder + "/tubeWall.xy"):
        # OpenFOAM starts at the edge of the tube, and our first hole is 0.5 inches in
        # it also divides the pressure by the density, so multiply that back
        points.append((x / INCH - 0.5, pressure * DENSITY))
    points.sort()

    inlet = value_at(points, 0)
    compared = []
    for position, pressure in points:
        compared.append((position, pressure - inlet))
    return compared


def area(diameter):
    """Area of the tube in m^2, from its diameter in inches."""
    return math.pi / 4 * (diameter * INCH) ** 2


def perfect_pressure(speed, diameter):
    """Bernoulli with no friction: the pressure compared to the inlet, in Pa."""
    faster = speed * area(3) / area(diameter)
    return 0.5 * DENSITY * (speed ** 2 - faster ** 2)


def lab_flow(pressure, diameter, other_pressure, other_diameter):
    """The air flow in m^3/s from two holes, worked out the way we did it in the lab."""
    ratio = area(diameter) / area(other_diameter)
    speed = math.sqrt(2 * (pressure - other_pressure) / (DENSITY * (ratio ** 2 - 1)))
    return speed * area(diameter)


def flow_at_taps(pressures, diameters):
    """The air flow at each hole. Before the throat we compare with the inlet, after it with the throat."""
    flows = [lab_flow(pressures[0], diameters[0], pressures[1], diameters[1])]
    for i in range(1, 9):
        if i <= 3:
            other = 0
        else:
            other = 3
        flows.append(lab_flow(pressures[i], diameters[i], pressures[other], diameters[other]))
    return flows


def test_formulas():
    """Makes up a perfect tube at 10 m/s. The lab formula should give back the right flow at every hole."""
    diameters = [3, 2.82, 2.28, 2, 2.14, 2.34, 2.52, 2.7, 2.82]
    pressures = []
    for diameter in diameters:
        pressures.append(perfect_pressure(10, diameter))
    for flow in flow_at_taps(pressures, diameters):
        assert abs(flow - 10 * area(3)) < 0.000001


def main():
    test_formulas()

    positions = []
    diameters = []
    lab = []
    for position, diameter, pressure in read_lab():
        positions.append(position)
        diameters.append(diameter)
        lab.append(pressure)

    cases = [("lab", lab)]
    for speed, pipe, mesh in RUNS:
        wall = read_wall(speed, pipe, mesh)
        values = []
        for position in positions:
            values.append(value_at(wall, position))
        cases.append((f"OpenFOAM {speed} m/s pipe {pipe} in mesh {mesh}", values))

        # how much air really goes through, compared to a tube with no friction
        real = speed * area(3)
        perfect = lab_flow(values[3], 2, values[0], 3)
        # and this is how much of the pressure drop comes back by the last hole
        comes_back = 100 * (values[8] - values[3]) / -values[3]
        print(f"{speed} m/s, pipe {pipe}, mesh {mesh}: real flow / perfect flow = {real / perfect:.3f}, "
              f"{comes_back:.1f}% of the drop comes back")

    # Bernoulli without friction, at the speed our throat pressure gives
    perfect_values = []
    lab_speed = lab_flow(lab[3], 2, lab[0], 3) / area(3)
    for diameter in diameters:
        perfect_values.append(perfect_pressure(lab_speed, diameter))
    cases.append((f"Bernoulli {lab_speed:.2f} m/s", perfect_values))

    with open("results/venturi.csv", "w") as file:
        heading = "case,what"
        for position in positions:
            heading += f",at_{position:g}_in"
        file.write(heading + "\n")
        for name, values in cases:
            pressure_line = name + ",pressure_pa"
            flow_line = name + ",flow_the_labs_way_m3s"
            for value in values:
                pressure_line += f",{value:.1f}"
            for flow in flow_at_taps(values, diameters):
                flow_line += f",{flow:.4f}"
            print(pressure_line)
            print(flow_line)
            file.write(pressure_line + "\n" + flow_line + "\n")


# only run main() when I run this file, not when the plot script borrows its functions
if __name__ == "__main__":
    main()
