#!/bin/bash
# Runs one cylinder simulation.
# How to use it:  ./run_cylinder.sh 71400 tunnel transition        (Reynolds number, walls, turbulence model)
#                 ./run_cylinder.sh 71400 open turbulent 0.67      (same, plus a coarser mesh)
# Load OpenFOAM first:  . /opt/openfoam14/etc/bashrc

# if anything goes wrong, stop right there
set -e

# $1, $2, $3 and $4 are what you typed after ./run_cylinder.sh
re=$1
walls=$2
flow=$3
mesh=${4:-1}    # 1 is the normal mesh, 1.5 is finer, 0.67 is coarser

# tunnel puts the walls where ours were. open moves them far away
if [ "$walls" = tunnel ]; then
    half=3.5; cells=20; grading=1
elif [ "$walls" = open ]; then
    half=20; cells=45; grading=15
else
    echo "Tell me what to run, like this: ./run_cylinder.sh 71400 tunnel transition"
    exit 1
fi

# turbulent is turbulent from the very front. transition can start out laminar
if [ "$flow" = turbulent ]; then
    model=kOmegaSST
elif [ "$flow" = transition ]; then
    model=kOmegaSSTLM
else
    echo "The last word should be turbulent or transition"
    exit 1
fi

# go to the folder this script is in
cd "$(dirname "$0")"

# every run gets its own folder
folder=runs/cylinder-re$re-$walls-$flow-mesh$mesh
if [ -e "$folder" ]; then
    echo "$folder is already there. Delete it if you want to run it again."
    exit 1
fi

# copy the setup, so the original stays clean
mkdir -p "$folder"
cp -r cylinder/* "$folder"
cd "$folder"

# write my numbers into the settings files (sed is find and replace)
sed -i "s/^Re .*/Re $re;/" constant/physicalProperties
sed -i "s/model .*/model $model;/" constant/momentumTransport
sed -i "s/^half .*/half $half;/" system/blockMeshDict
sed -i "s/^sideCells .*/sideCells $cells;/" system/blockMeshDict
sed -i "s/^sideGrading .*/sideGrading $grading;/" system/blockMeshDict
sed -i "s/^refine .*/refine $mesh;/" system/blockMeshDict

# each step saves what it prints in a log file, handy when something breaks

# build the mesh, then check it's a good one
blockMesh > log.blockMesh
checkMesh > log.checkMesh

# cut the mesh into 2 pieces, so 2 processor cores can share the work
decomposePar > log.decomposePar

# solve the flow. This is the slow part. Without --bind-to none, every run you
# start at the same time gets squeezed onto the same 2 cores
mpirun --bind-to none -np 2 foamRun -parallel > log.foamRun

# glue the 2 pieces back together, then delete them
reconstructPar -latestTime > log.reconstructPar
rm -r processor*

# where each cell is and how fast the flow spins there, for the wake picture
foamPostProcess -solver incompressibleFluid -latestTime -funcs '(writeCellCentres vorticity)' > log.foamPostProcess

echo "$folder done"
