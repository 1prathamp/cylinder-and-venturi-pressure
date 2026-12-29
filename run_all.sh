#!/bin/bash
# Runs all sixteen simulations.

# go to the folder this script is in
cd "$(dirname "$0")"

# xargs gives each line below to the run script. -P is how many to keep going at once

# the columns are: speed at the inlet, inches of pipe in front, mesh size
xargs -P 5 -L 1 ./run_venturi.sh <<LIST
16.91 3 1
16.39 3 1
16.39 3 0.67
16.39 3 1.5
16.39 30 1
LIST

# the columns are: Reynolds number, walls, turbulence model, mesh size
xargs -P 4 -L 1 ./run_cylinder.sh <<LIST
71400 tunnel transition
71400 open transition
71400 tunnel turbulent
71400 open turbulent
34100 tunnel transition
34100 open transition
71400 tunnel transition 0.67
71400 open transition 0.67
71400 tunnel turbulent 0.67
71400 open turbulent 0.67
71400 tunnel transition 1.5
LIST
