# Independent attempts to break the four charge proofs

These are numerical and software checks. The continuous voltage guarantees
come from the [rational replay](../replay.py). No simulation is an input
to those inequalities.

## Transients

The [translator](prepare.py) reads the four SPICE files and specifications
without importing a checker. It writes specialized current equations, using
the larger of the two polarity-adjusted gate-to-terminal voltages to
determine channel drive. Each drain current is subtracted from the drain
and added to a dynamic source. The driven voltages are evaluated at every
stage. The certificate data are used only for comparisons.

The [integrator](sweep.cpp) uses the fourth-order 3/8 rule in double
precision. Steps of 1/8 ps align to all waveform and pulse edges. Each
step uses its own constant external drive for all four stages. Every
positive mesh knot is compared to both signed voltage guards, all
compensated charge sums, and the allowed bulk biases. The voltage test
includes every grid point of the closed observation window.

| Circuit | Corners per pass | Random minimum (mV) | Pulsed corner minimum (mV) | Quiet corner minimum (mV) |
|---|---:|---:|---:|---:|
| NAND4 | 262,144 | 116.814 | 87.258 | 91.985 |
| NOR4 | 262,144 | 93.083 | 65.487 | 69.963 |
| OAI22 | 262,144 | 60.390 | 28.440 | 32.234 |
| TINV | 4,096 | 66.198 | 29.956 | 33.682 |

The entries are sampled margins to the required threshold, rounded to
nearest. No violation was observed in 1,601,056 runs. Repeating the
worst vector of each group and a fixed subsample at 1/32 ps gave 2,656
repeat integrations. The largest change in minimum margin was below
0.060 µV. The refined solver also checks the voltage target between
the 1/8 ps knots. Finite steps can miss events between samples. [Group records](sweep.csv)

* Each fixed parameter has two endpoints. There is one supply, one
  temperature, one shift per transistor, one explicit shunt per node and
  one initial voltage per node. This gives 18 bits, or 12 in TINV. A
  set bit selects the upper endpoint. [Bit order](order.log)
* The first corner pass adds an adverse 0.04 mA pulse simultaneously
  at each node for 1/8 ps, ending at the first observed instant and
  repeating at that phase every 10 ps from time zero. The second pass
  uses zero disturbance at every corner.
* Each deck also has 5,000 independent uniform parameter draws using
  MT19937-64 with seed 313100 plus the cell number. Each node gets a
  periodic pulse with separately drawn phase, width and sign. The
  area magnitude per period is 0.005 fC. Periodicity of the absolute
  current makes this legal for any sliding window. On constant-current
  pieces the reflected charge update is max(0, A + (|I| − B/W) Δt).
* Corners cover all fixed parameter endpoints. There are infinitely many
  allowed waveforms. No distribution or extremal claim is made for them.

To repeat, start in the release root with Python 3.11+ and a C++17 compiler
on a POSIX system. Use a fresh build directory. No fast-math flags.

```sh
ROOT="$PWD"
mkdir ../transient-review
cd ../transient-review
python3 -B "$ROOT/review/prepare.py" "$ROOT" > order.log
c++ -O3 -std=c++17 -I. "$ROOT/review/sweep.cpp" -o sweep
./sweep > sweep.csv
```

Compare each row with the recorded minima. Floating-point rounding can
differ across compilers. The program stops for nonpositive sampled slack,
a guard, charge or junction discrepancy above 10⁻⁹ in V or fC, a
refinement change above 5 µV or disk space below 4 GB.

## Damaged certificates

[damage.py](damage.py) tests each checker directly, bypassing the manifest.
It first checks the original and tries exact threshold equality in memory
as a separate negative control. It then submits 100 corruptions per cell,
including fields, mesh, entry, drift, shape, reference and sum errors.
Ten further one-bit edits per cell test whether small changes can still
leave valid bounds.

From the release root, choose fresh CSV destinations. The second command
uses the [external AnyCell environment](../REPRODUCE.md#external-anycell).
Both commands operate serially.

```sh
python3 -B review/damage.py offline ../offline.csv
python3 -B review/damage.py original ../original.csv
```

[Both readers agreed on all 440 edits](edits.csv). Each refused all 400
deliberate corruptions and all four exact-equality controls. Of the 40
extra one-bit edits, all 12 reference changes failed. The 12 guard and
16 set-level edits still satisfied the inequalities with unchanged
minimum margin. All changed files differ in their SHA-256 digests.
The recorded hashes identify the bytes submitted to the readers.
