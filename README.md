# Will the output meet its voltage limit?

**Illustrative square law (alpha), one scenario per cell, no technology sign-off.**
These textbook circuits use chosen sizes, loads and input waveforms. The
model omits leakage, body effect and nonlinear terminal charge.

**[23 proved, 7 refuted, 0 open](RESULTS.md).** A proof covers every allowed
combination of parameters, initial voltages and disturbances throughout the
closed window. A refutation gives one legal combination and a time of failure.
For example, the loaded INV_X1 can fall at least 4.269 mV short of 0.8 V at
90 ps.

The ranges are 0.94–1.06 V supply, −20 to 85 °C, independent ±40 mV gate
shifts and ±15% explicit shunts. A driven high is 1 V even when the rail
varies. See [launches and charge limits](PLAN.md). Only SRAM and bus hold
cover unlimited time. The clocked master covers one stage of a flip-flop.

## Four decisions from charge conservation

Current leaving one node enters the next. Separate worst cases can count
an impossible net gain. [Summing charge](next/ARGUMENT.md) cancels internal
currents first. This closed four cases without narrowing any range.

| Cell | Output | Window (ps) | Guaranteed spare (mV, rounded down) |
|---|---|---:|---:|
| NAND4 | below 0.2 V | 78–94 | 56.562 |
| NOR4 | above 0.8 V | 88–100 | 54.104 |
| OAI22 | above 0.8 V | 65–78 | 19.035 |
| TINV | below 0.2 V | 50–62 | 1.745 |

**[Sampling](SAMPLING.md).** All five preselected ngspice batches found
failures. INV_X1 failed twice in 10,000 draws. Separate volume proofs put
the chance of zero failures in a fresh 10,000 independent uniform draws
at 3.46–11.97%.

**45 nm transfer.** The specific AnyCell adapter admitted [0 of 30 decks](next/legacy.csv)
even at 1 V and 27 °C. All 182 devices have 100 nm channels. Even after
resizing, 28 decks have non-DC gates and two others have internal sources.
The adapter requires fixed gates and sources tied to their bodies. The test
stopped before simulation or calibration. There is no 45 nm voltage result.

## Replay offline

From this directory with Python 3.11+ and assertions enabled, run

```sh
python3 -B replay.py
```

This checks hashes, decisions, sample counts, probability bounds and wiring.
[Lean](next/ARGUMENT.md#what-lean-checks) checks parts of the argument.
Python connects the [model](METHOD.md) to the inequalities.
[Reproduction](REPRODUCE.md) · [Prior work](PRIOR.md) · [Sources](ORIGIN.md) · [MIT](LICENSE)

*Written and checked with heavy use of AI systems. An AI reader separate from the author reviewed it and rewrote parts. No human expert or journal has reviewed it.*
