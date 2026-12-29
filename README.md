# Pressure around a cylinder and along a venturi

Air flowing past a cylinder in a wind tunnel and through a venturi tube, simulated in OpenFOAM and compared with my team's own lab measurements. Behind the cylinder we measured up to 43% more suction than published data. The tunnel walls explain part of that, roughly 40% to 65% depending on how I work it out, and the rest is still open. In the venturi, two of our nine holes gave half the air flow of the others. The simulation shows no such dip, so the shape of the tube is not the reason.

![Pressure around the cylinder in our lab, in the simulation and in published data](images/cylinder.png)

## Question

In a fluid mechanics lab at Purdue, my team measured the pressure at 11 holes around a cylinder in the von Kármán wind tunnel, and at 9 holes along a venturi tube. Two things looked odd:

1. **The cylinder.** The suction behind it was stronger than published measurements, most of all at the higher speed. Our cylinder was 2 inches wide in a 14 inch tunnel, so it blocked a seventh of it. The air has to speed up to squeeze past. Is that enough to explain it?
2. **The venturi.** The same air goes through the whole tube, so every hole should give the same flow. The first two gave 0.037 m³/s and most of the others about 0.07. Why?

The pressure coefficient, Cp, is the pressure compared to the air far ahead, divided by ½ρV². It is 1 where the air stops and negative where there is suction.

## Setup

**The cylinder**

| Setting | Value | Why |
| --- | --- | --- |
| Diameter and air speed | Both 1 | The pressure coefficient depends only on the Reynolds number and on how close the walls are |
| Reynolds numbers | 34,100 and 71,400 | Our 20 Hz and 40 Hz fan settings, 9.88 and 20.68 m/s |
| Walls | 3.5 D from the middle, or 20 D | The first is our tunnel. The second is almost open air |
| Turbulence model | k-omega SST with transition, or without | The first can start out laminar at the front, like the real flow should. The second is turbulent from the start |
| Mesh | 44,400 cells in the tunnel, 56,400 in open air | Checked against a coarser and a finer mesh |
| Time | 80 time units of D / V, averaged over the last 50 | The wake needs time to start swinging regularly |
| Incoming turbulence | 1% | A guess. We did not measure it |

**The venturi**

| Setting | Value | Why |
| --- | --- | --- |
| Shape | 3 in, down to 2 in, back up to 3 in, as a 5 degree slice | The tube is round, so one slice is enough |
| Air speed at the inlet | 16.39 m/s | Gives the same pressure at the throat as we measured |
| Turbulence model | k-omega SST | It can be used right up to the wall |
| Mesh | 22,000 cells | Checked against 9,882 and 49,560 cells |
| Pipe in front | 3 in, or 30 in as a test | We don't know what the air looks like when it comes in |
| Incoming turbulence | 5% | A guess here too |

## Results

### The cylinder

The table shows the average Cp behind the cylinder, from the hole at 90 degrees to the one at 180. More negative means more suction.

| | 20 Hz, Re 34,100 | 40 Hz, Re 71,400 |
| --- | --- | --- |
| Our lab | -1.31 | -1.62 |
| Our lab, walls taken out with a formula | -1.05 | -1.30 |
| Published, Re 140,000 | -1.13 | -1.13 |
| OpenFOAM in our tunnel, with transition | -1.71 | -1.42 |
| OpenFOAM in open air, with transition | -1.51 | -1.25 |
| OpenFOAM in our tunnel, turbulent from the start | | -1.47 |
| OpenFOAM in open air, turbulent from the start | | -1.27 |

**The walls matter.** In all three pairs of runs, moving the walls in from 20 D to where ours were makes the suction 13% to 16% stronger. A formula from 1944 for exactly this problem (Allen and Vincenti) goes the same way, but it is stronger: on the same runs it says 21% to 25%.

**They do not explain everything.** At 40 Hz, our wake is 0.49 below the published one. The formula removes 0.32 of that, and the simulation's own wall effect would remove about 0.2. So something else is going on too.

**The front matches well.** At 40 Hz, the simulation in our tunnel is within 0.19 of our measurements from the front to 72 degrees. Behind the cylinder it is not that good, and between 126 and 180 degrees we measured clearly more suction.

**The 20 Hz run does not match.** The simulation says the slower flow should have more suction behind the cylinder, and we measured less. I do not know which one is right. One clue is the hole at the very front, where the air stops and Cp has to be 1. We got 0.90 at 20 Hz and 1.04 at 40 Hz. If I scale both so the front is 1, the two wakes become -1.45 and -1.56, much closer to each other. That would mean the air speed or the reference pressure was a bit off, but I have not tested it.

![The spinning flow behind the cylinder in four runs](images/wake.png)

The picture shows one moment of each run, not the same moment of the swing. The top and bottom edges are where our tunnel walls were.

### The venturi

![Pressure and air flow along the venturi tube](images/venturi.png)

*The spikes in the simulated pressure are at the sharp corners of the tube I drew. The real corners may be rounder.*

| Distance from the first hole | Our lab | OpenFOAM | Bernoulli, no friction |
| --- | --- | --- | --- |
| 0 in | 0 Pa | 0 Pa | 0 Pa |
| 1 in | -12 Pa | -42 Pa | -49 Pa |
| 2.5 in | -309 Pa | -338 Pa | -351 Pa |
| 4.34 in, the throat | -714 Pa | -714 Pa, set to match | -714 Pa, set to match |
| 6.5 in | -425 Pa | -542 Pa | -503 Pa |
| 8 in | -387 Pa | -378 Pa | -299 Pa |
| 9.5 in | -186 Pa | -272 Pa | -177 Pa |
| 11 in | -160 Pa | -202 Pa | -92 Pa |
| 12 in | -108 Pa | -168 Pa | -49 Pa |

**The first two holes.** Worked out the lab's way, the simulation gives 0.071 m³/s there and 0.069 to 0.077 at the other holes. The real flow in it is 0.075. So the lab's method works at those holes, and the tube's shape does not cause our 0.037. The likely reason is the size of the numbers: those two holes are almost the same width, so the pressure between them is tiny. A reading that is off by 30 Pa, or 0.004 psi, is enough. I cannot check that without the instrument.

**The hole at 6.5 inches.** We measured -425 Pa, which is higher than even Bernoulli gives with no friction at all. Friction can only push it lower. That hole also gave the highest flow of the nine, 0.090 m³/s, so I think that reading is off.

**Getting the pressure back.** By the last hole, 85% of the pressure drop had come back in our tube and 77% in the simulation. With no friction it would be 93%.

## Check

**The cylinder against published data.** Cantwell and Coles measured a cylinder at Re 140,000, twice our highest. The published data gives a drag coefficient of 1.23 and a Strouhal number of 0.179, which is how often the vortices come off.

| OpenFOAM in open air | Average Cp behind | Drag | Strouhal number |
| --- | --- | --- | --- |
| Published, Re 140,000 | -1.13 | 1.23 | 0.179 |
| Re 71,400 with transition | -1.25 | 1.13 | 0.232 |
| Re 71,400 turbulent from the start | -1.27 | 1.01 | 0.250 |
| Re 34,100 with transition | -1.51 | 1.48 | 0.236 |

This is not a close match. The vortices come off 30% to 40% too often, and the suction at 72 degrees is much too strong, about -1.8 to -2.0 instead of -1.2. A real wake at these speeds is 3D and mine is 2D, which is my main suspect, but I have not run it in 3D. So I trust the difference between two runs, like walls or no walls, more than any single number.

**The mesh.** The cylinder is not fully settled. For the main case, in our tunnel with transition, 19,746, 44,400 and 99,900 cells give an average Cp behind the cylinder of -1.31, -1.42 and -1.48. The steps are getting smaller but have not stopped, and more cells would probably bring it a bit closer to our -1.62. The pressures in front hardly move. The effect of the walls is steadier: with transition it is 13% on the coarse mesh and 14% on the normal one, and 12% and 16% without. I did not run the open air case on the finest mesh.

**The wiggles.** On the finest mesh, and a little in the turbulent tunnel run, the drag jitters quickly on top of the slow swing. It looks like a leftover of the calculation and not real air. The average drag over the first and second half of the averaging time differs by 3%.

**The venturi.** The three meshes agree within 2 Pa at every hole. A 30 inch pipe in front changes the pressures by at most 8 Pa. The finest run was still moving by 0.2% every 100 steps when it reached my limit. I have no published measurements for this exact tube, so its only check is our lab.

All the numbers are in [results/](results).

## Runs that went wrong

1. **The runs that blew up.** With a fixed time step, the turbulent run in open air exploded right at the start. Fix: let OpenFOAM choose the step.
2. **The runs that blew up again.** I got impatient and let the air cross 4 cells in one step. At least four of the runs blew up, one of them after it had looked fine for a while. I tried four fixes side by side. The one that stayed smooth was 1.5 cells per step plus a limit on how sharply the speed can change from cell to cell. Then I ran all of them again.
3. **The slow start.** Every run I started at the same time was squeezed onto the same few processor cores, which made the set 3.5 times slower. Fix: `--bind-to none`.
4. **The venturi that never settled.** One venturi run kept jumping around for all 4000 steps, while almost the same run at 16.91 m/s was fine. Fix: smaller corrections in each step, then all five again.

## What I learned

Two ways of taking the walls out gave two different answers, 40% and 65%. If I had only used the formula, I would have said the walls explain most of it and stopped there.

Not tested: a 3D run, the real turbulence in the tunnel, rough or sticky tunnel walls (mine let the air slide), and rounder corners in the venturi.

## Run it yourself

You need OpenFOAM 14 and Python with Matplotlib. The first ten cylinder runs took 1 hour 45 minutes, seven at a time on 8 processor cores, and the finest one another 1 hour 25 minutes. The venturi runs took up to 35 minutes each.

```bash
. /opt/openfoam14/etc/bashrc
./run_all.sh              # or one case: ./run_cylinder.sh 71400 tunnel transition
python3 compare_cylinder.py
python3 compare_venturi.py
python3 plot_cylinder.py
python3 plot_wake.py
python3 plot_venturi.py
```

## Credits

The lab measurements were made by our lab team: Benton Struchtemeyer, Karna Gajjar, Ian Ristad, Shabkaad Ahmed and me. The simulations and this comparison are my own follow-up. The lab report and manual are not included.

## References

- B. Cantwell and D. Coles, "An experimental study of entrainment and transport in the turbulent near wake of a circular cylinder", *Journal of Fluid Mechanics* 136, 321–374 (1983). The pressures are from the [AGARD database](https://torroja.dmt.upm.es/turbdata/agard/chapter8/CMP10).
- H. J. Allen and W. G. Vincenti, [Wall interference in a two-dimensional-flow wind tunnel, with consideration of the effect of compressibility](https://ntrs.nasa.gov/citations/19930091861), NACA Report 782 (1944).

## License

The code is under the [MIT License](LICENSE).
