#!/bin/bash
# Runs one venturi simulation.
# How to use it:  ./run_venturi.sh 16.91           (speed at the inlet in m/s)
#                 ./run_venturi.sh 16.91 30        (same, with 30 inches of pipe in front instead of 3)
#                 ./run_venturi.sh 16.91 3 1.5     (same as the first, plus a finer mesh)
# Load OpenFOAM first:  . /opt/openfoam14/etc/bashrc

# if anything goes wrong, stop right there
set -e

if [ -z "$1" ]; then
    echo "Give me a speed, like this: ./run_venturi.sh 16.91"
    exit 1
fi

# $1, $2 and $3 are what you typed after ./run_venturi.sh
speed=$1
upstream=${2:-3}
mesh=${3:-1}    # 1 is the normal mesh, 1.5 is finer, 0.67 is coarser

# go to the folder this script is in
cd "$(dirname "$0")"

# every run gets its own folder
folder=runs/venturi-$speed-pipe$upstream-mesh$mesh
if [ -e "$folder" ]; then
    echo "$folder is already there. Delete it if you want to run it again."
    exit 1
fi

# copy the setup, so the original stays clean
mkdir -p "$folder"
cp -r venturi/* "$folder"
cd "$folder"

# write my numbers into the settings files (sed is find and replace)
sed -i "s/^internalField .*/internalField   uniform ($speed 0 0);/" 0/U
sed -i "s/^upstream .*/upstream $upstream;/" system/blockMeshDict
sed -i "s/^pipeCells .*/pipeCells $((upstream * 10));/" system/blockMeshDict
sed -i "s/^refine .*/refine $mesh;/" system/blockMeshDict

# each step saves what it prints in a log file, handy when something breaks

# build the mesh, then check it's a good one
blockMesh > log.blockMesh
checkMesh > log.checkMesh

# solve the flow. This is the slow part
foamRun > log.foamRun

echo "$folder done"
