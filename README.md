# renesis-ledger

A per-gate energy ledger for the decks RENESIS writes with `--spice-gen`,
measured in SPICE on SkyWater SKY130 devices.

The paper (M. A. Thornton, "RENESIS: Energy-Aware Synthesis of Adiabatic Logic
from Irreversible Netlists", arXiv:2608.17139) models the energy of one cycle
as Eq. 3:

    E(T) = A / T  +  B  +  P * T

an adiabatic term that falls with the ramp time T, a flat non-adiabatic
residue B, and leakage. This tool measures A, B and P for every gate of a
generated circuit, so the model can be checked gate by gate on real devices
rather than only in total.

## Run

    python3 ledger.py deck.sp
    python3 ledger.py deck.sp --ramps 2,5,10,20,50 --cycles 3
    python3 ledger.py deck.sp --clock retractile
    python3 ledger.py deck.sp --float-bulk

`deck.sp` is a deck exactly as `--spice-gen` wrote it. Needs python3 with
numpy, ngspice (tested with 42) and the SKY130 models, found through `--lib`,
`$SKY130_LIB`, or where `ciel` installs them:

    pip install ciel
    ciel enable --pdk-family sky130 -l sky130_fd_pr 354ca965b3ea7bc881dc849e27f00d1e1d7a2376

It writes a CSV with one row per gate and a markdown report, and prints the
report. The decks it ran and their ngspice logs are kept next to them.

## What it does

1. Replaces the stub models with sky130_fd_pr devices at the sizing the
   SKY130 technology file was extracted at (nfet w=1.0, pfet w=2.0,
   l=0.15 um), and puts c_out (1.68 fF) on every primary output rail, as the
   model bills it.
2. Puts a zero-volt probe on each of the five terminals of every transmission
   gate. The power into an instance is the sum of terminal voltage times
   terminal current. Over whole cycles the energy it stores comes back, so the
   integral is what that instance dissipated. Summed over a gate's instances,
   plus the bias resistors on its rails, that is where the gate's heat is.
3. Runs the deck at several ramp times and fits Eq. 3 for each gate and for
   the whole circuit by least squares.
4. Measures what every source delivers, the four power clocks and the fixed
   inputs and bulk supply, and shows that it equals what is dissipated. On
   the decks below the balance closes to within 0.03 fJ per cycle.

`--clock retractile` replaces the generated 4-phase timing with Hall's
retractile order (phases rise in level order and fall in reverse), for decks
whose phase numbers are their levels. It is there to separate what the
circuit costs from what the clock order costs.

## The bulk

In the generated deck the pMOS bulk is written as `VDDB` inside the `RNS_TG`
subcircuit:

    .subckt RNS_TG a b t f
    MN a t b 0    NSTUB W=2u  L=0.18u
    MP a f b VDDB PSTUB W=4u  L=0.18u
    .ends

`VDDB` is not a port and there is no `.global VDDB`, so ngspice makes it a
separate node in every instance (`x1.vddb`, `x2.vddb`, ...), connected to
nothing but that one pMOS bulk. The top-level `VDDB` source drives nothing.
Every pMOS bulk in the generated decks floats.

This tool ties the bulk (`.global VDDB`) by default. `--float-bulk` leaves it
as generated. One line in the deck writer fixes it: add `.global VDDB`, or make
`VDDB` a port of `RNS_TG`.

It matters for the numbers. What the clocks circulate per cycle (twice the
energy they deliver while ramping up, 10 ns ramp), against the model's capped
cycle energy with the c_diff_ff term of PR #2:

| Circuit | bulk floating | bulk tied | model | model / tied |
|---|---:|---:|---:|---:|
| c17 | 0.130 pJ | 0.150 pJ | 0.1335 pJ | 0.89 |
| c432 | 6.02 pJ | 7.09 pJ | 6.28 pJ | 0.89 |
| chain, two levels | 0.221 pJ | 0.272 pJ | 0.284 pJ | 1.04 |

The technology file's constants were extracted with the bulk tied, so the tied
column is the fair comparison. It spreads less (0.89 to 1.04) than the floating
one did (1.03 to 1.29).

## What it shows

Two-level chain, y = ((a^b)&(c^d)) ^ ((e^f)|(g^h)), bulk tied. Per cycle:

| | ramp 2 ns | 10 ns | 50 ns | A (fJ ns) | B (fJ) |
|---|---:|---:|---:|---:|---:|
| 4-phase as generated, whole circuit | 23.1 fJ | 11.7 fJ | 10.0 fJ | 29.1 | 8.66 |
| of which gate y (second level) | 10.8 fJ | 8.7 fJ | 8.5 fJ | 5.4 | 8.12 |
| retractile, whole circuit | 12.8 fJ | 3.1 fJ | 2.1 fJ | 24.6 | 0.48 |
| of which gate y | 1.4 fJ | 0.3 fJ | 0.3 fJ | 2.7 | 0.00 |

The first-level gates behave as Eq. 3 expects with a small residue: their
energy falls with the ramp. Gate y does not. 95 percent of what it dissipates
at a 50 ns ramp is the flat term, and that term is where the whole circuit's
residue is. Changing nothing but the clock order takes y's residue to zero.

So the residue in Eq. 3 is not flat across the circuit. In the generated
4-phase timing it sits in the gates past the first level, and it comes from
the timing rather than from the logic: the previous phase falls while the
gate's own phase is still high, its switches open with the output charged,
and that charge is lost when the inputs turn them on again in the next cycle.
c17 has one level and its fitted residue is 0.085 fJ against an adiabatic
term of 5.6 fJ ns.

c432 goes further. Per cycle, bulk tied, by logic level (a gate's level is
one more than the deepest gate driving its controls; level 1 is fed only by
primary inputs):

| | ramp 2 ns | 10 ns | 50 ns | gates Eq. 3 fits |
|---|---:|---:|---:|---:|
| level 1, 3 gates | 8.6 fJ | 2.1 fJ | 1.6 fJ | 3 of 3 |
| levels 2 to 13, 46 gates | 2027 fJ | 2491 fJ | 2008 fJ | 3 of 46 |

The first level is adiabatic and Eq. 3 describes it. Everything after it is
not: the energy rises from a 2 ns ramp to a 10 ns ramp before it falls, so the
whole-circuit fit needs a negative A and does not describe the circuit. The
likely reason is that at a fast ramp the deep series paths do not finish
charging before their switches open, so less charge is stranded; slower ramps
charge them fully, and more is lost. Either way, in the generated 4-phase
timing the residue is neither flat nor small: at 50 ns it is essentially all of
c432's dissipation.

Full reports for chain (4-phase, retractile, bulk floating), c17 and c432 are
in `examples/`, and the decks they came from in `decks/`.

## Limits

- The fit has three parameters. Five ramps spanning more than a decade
  separate them well on these circuits; with fewer ramps or a narrow span the
  A and P terms trade off against each other.
- The level here counts gates, not series devices, so it is not the depth
  RENESIS reports (c432: 13 gate levels; RENESIS reports depth 8, capped 6).
- The generated decks hold the primary inputs at fixed levels, so each gate
  evaluates the same way every cycle. A gate's figures are for that input
  vector, not an average over inputs.
- The bias resistors the deck puts on some rails (1 G to ground) leak, and
  that leak is counted in P for the gate whose rail it is.
- Clock generation is not modeled: the clocks are ideal sources, as in the
  paper, which puts multi-phase clock generation outside its scope.

## Versions

RENESIS v92.6 at 9ff5161. ngspice 42. sky130A from ciel at 354ca965,
sky130_fd_pr, tt corner, 27 C.

Kaito
