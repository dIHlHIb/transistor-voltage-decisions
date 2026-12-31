# Reproduction

## Complete offline replay

With Python 3.11 or later, from the release directory, run

```sh
python3 -B replay.py
```

Keep assertions enabled. There are no third-party imports, downloads or
writes. Success ends with `PASS  30/30 alpha claims decided  |  23 proved  |  7 refuted  |  0 open`.

1. Verify [SHA256SUMS](SHA256SUMS). This detects byte changes relative
   to the manifest. Use a trusted copy of the manifest to establish
   integrity. A small edit to a valid bound can leave the proof valid.
2. [Read the frozen inputs](alpha30.py) and [replay](verify30.py) 31
   voltage certificates on 26 claims, including five duplicate successes.
   [Replay four charge certificates](verifycuts.py) on the remaining
   claims. Check the two voltage faces per node, all charge masks and
   the strict readouts. Compare the 67,217 regenerated arithmetic rows
   against the four Lean files, including their grouping and commands.
3. Reconstruct [the table](RESULTS.md) and [CSV](results.csv), recount
   the 50,000 original draws and the 10,000 conditional draws, and compare
   to [sampling.csv](sampling.csv). Recheck 30 wiring obstructions from
   the SPICE text against the CSV and Lean witnesses.
4. Verify the four [supplementary certificates](data/rare), including
   launch and shunt ranges, reconstruct 625 tiles and check 807 certified
   slices. Compute the volume fractions exactly, then check the outward
   rounding of the fresh-batch miss bounds with integer powers.

This command checks the supplied evidence. It does not run a search, an
ODE solver, Lean, or the external model adapter. The recorded performance
figures are historical. Only the [specified law and inputs](METHOD.md)
are supported. The steps below are optional.

The [independent review](review/README.md) includes the separate transient solver, corner enumeration and fault tests.

## Lean

Use Lean 4.19.0, one process per file. The comparison, trajectory,
closed split and wiring files need only stock Lean. Put output modules
outside the release. From here, choose an empty directory as BUILD.

```sh
BUILD="$PWD/../lean-output"
mkdir -p "$BUILD"
export LEAN_PATH="$BUILD"
lean -j1 -o "$BUILD/Charge.olean" proof/Charge.lean
lean -j1 -o "$BUILD/Trace.olean" proof/Trace.lean
lean -j1 proof/Assembly.lean
lean -j1 proof/Split.lean
lean -j1 proof/Legacy.lean
```

The ledger checker additionally imports the pinned external
`proof/Rows.lean`. Set ANYCELL as below first. Keep BUILD and LEAN_PATH
from the previous commands.

```sh
(cd "$ANYCELL" && lean -j1 -o "$BUILD/Rows.olean" proof/Rows.lean)
lean -j1 -o "$BUILD/Bands.olean" proof/Bands.lean
for f in next/ledger/*.lean; do lean -j1 "$f" || exit 1; done
```

Each of 1,052 closed theorems should report no axioms. For an optional
negative control, `printf 'import Bands\n#band wrong "3,6,5,4"\n' | lean -j1 --stdin`
must fail. Its row would require 3 × 5 + 6 ≤ 4 × 5.
The [proof boundary](next/ARGUMENT.md#what-lean-checks) distinguishes
these arithmetic checks from the conditional comparison. The external
real memory and channel lemmas use Mathlib. They are outside this build.

## External AnyCell

Original searches and the original checkers use a separate copy of
[dIHlHIb's AnyCell](https://github.com/dIHlHIb/anycell-transistor-voltage-certificates).
Set an absolute path. Check that the files match [the pinned versions](ORIGIN.md).

```sh
ANYCELL=/absolute/path/to/anycell-transistor-voltage-certificates
HERE="$PWD"
(cd "$ANYCELL" && shasum -a 256 -c "$HERE/UPSTREAM.sha256")
export PYTHONPATH="$ANYCELL"
```

For the six earlier stages, supplementary boxes and probability slices,
use the following commands. The first ends at the historical 19/7/4
checkpoint and also tests 288 corruptions. The next two commands after
the probability checks replay the four new proofs in the external checker
and in a separate rational implementation. The last checks actual adapter
admission at nominal and full ranges before any data lookup.

```sh
python3 -B replay_boxes.py
python3 -B rare.py verify data/rare
python3 -B masscheck.py data/rare
for tag in 05_NAND4 08_NOR4 12_OAI22 19_TINV; do
    python3 -B cutcheck.py "cells/$tag.sp" "cells/$tag.json" "next/a/$tag.json" || exit 1
done
python3 -B independent.py
python3 -B legacy_audit.py
```

For example, the original solver and the search with voltage bounds
can be run separately. Use fresh output paths. The last command checks
one original certificate.

```sh
python3 -B "$ANYCELL/solve.py" cells/18_MUXI2.sp cells/18_MUXI2.json base18.json
python3 -B cell.py cells/18_MUXI2.sp cells/18_MUXI2.json new18.json
python3 -B boxcheck.py cells/18_MUXI2.sp cells/18_MUXI2.json data/retry/18_MUXI2.json
```

Only the optional original arithmetic exporter and the RK4 comparison
need [OPTIONAL.sha256](OPTIONAL.sha256). To export a small voltage case,
with the above Lean environment and Rows module already built, run

```sh
(cd "$ANYCELL" && shasum -a 256 -c "$HERE/OPTIONAL.sha256")
python3 -B export_rows.py "$BUILD/One.lean" cells/29_SRAM6T.sp cells/29_SRAM6T.json data/base/29_SRAM6T.json
lean -j1 "$BUILD/One.lean"
```

## Repeat the experiments

Keep the AnyCell environment. Use a working copy and fresh output directories.
The batch scripts run serially and check available space. Regenerate the
charge reference comparison and the four proof proposals with

```sh
python3 -B cutsearch.py
python3 -B cutrun.py new-charge
```

The first command reports the three candidate strategies in
[ablation.csv](next/ablation.csv) and checks proposal identity. The second
checks full moving references with exact arithmetic. Other valid proposals
can have different bytes. The following commands reproduce the earlier
experiments. For ngspice, point NGSPICE_LIB at the v47 shared library
unless installed at the macOS Homebrew location or on the Linux loader
path. The separate RK4 comparison needs NumPy and the external second.py.

```sh
python3 -B design.py regenerated
diff -r cells regenerated
python3 -B bench.py base new
python3 -B bench.py retry new
python3 -B relax.py new
python3 -B partition.py new
python3 -B partition.py new --deep
python3 -B partition.py new --focus
python3 -B replay_boxes.py new
python3 -B diagnose.py new
python3 -B samples.py new/mc
python3 -B rare.py solve new/rare
python3 -B rare.py sample new/rare
python3 -B mass.py new/rare
python3 -B masscheck.py new/rare
python3 -B cross.py new
```

[samples.py](samples.py) uses the five shipped witnesses for point
checks. To reconstruct a vector, iterate `samples.draws` to its zero-based
index. Every sorted parameter key consumes one uniform draw, even for fixed
ranges. Twenty uncoupled copies share the simulation time grid in each batch.
Only complete results count. The 20 closest, the worst and the witness
are checked in isolation. The additional conditional run has its own seed.
[Sampling details](SAMPLING.md)

In a separate working copy, `python3 -B tables.py data` rebuilds both
summary CSVs and RESULTS.md. With the same decision pattern, use
`python3 -B tables.py new new-charge` for regenerated runs. This overwrites
tables and invalidates their release hashes. Reproducing an inconclusive
search is possible only by running it. Its log alone carries no verdict.

The historical measurements used Apple silicon, Python 3.14.8 for the
checker and ngspice driver, Python 3.11 with NumPy for RK4, and libngspice
47. Wall times on a shared machine include suspension during a run. The
timestamps and hashes are local records with no external timestamp authority.
