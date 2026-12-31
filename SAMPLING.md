# What the five simulations did and did not miss

**0 of 5 batches missed every failure.** The five obligations and seeds were
fixed before simulation. All five were refuted by the original checker.
The comparison is against plain random sampling at a specified budget.
Every one of the 50,000 draws was a transient of the same charge and current
law in ngspice-47. It includes all the original parameter variation in its
sampling distribution. These five tests have zero extra disturbance and a
single observation at 90 ps. There is no attempt to put a probability
measure on arbitrary disturbance waveforms.

| Loaded cell | ngspice failures / 10,000 | 95% interval for rate | Worst sampled violation | Guaranteed violation at returned point | ngspice at that point |
|---|---:|---:|---:|---:|---:|
| INV_X1 | 2 | 0.0055–0.0729% | 0.969 mV | 4.269 mV | 4.278 mV |
| NAND2 | 70 | 0.554–0.883% | 10.729 mV | 12.026 mV | 12.066 mV |
| NOR2 | 1,067 | 10.080–11.290% | 21.162 mV | 25.575 mV | 25.590 mV |
| MUX2 | 232 | 2.043–2.634% | 15.030 mV | 3.335 mV | 3.346 mV |
| LEVEL_KEEPER | 687 | 6.391–7.383% | 23.396 mV | 10.438 mV | 10.722 mV |

The individual score intervals use [Edwin B. Wilson’s method](https://doi.org/10.1080/01621459.1927.10502953)
under independent uniform draws. They do not account for modeling or integration error.
Positive numbers here mean the size of a violation. The raw CSVs in
[data/mc](data/mc) use signed **passing** margins instead. [sampling.csv](sampling.csv)
has more digits. Each case uses its own independent uniform range law
as defined in [PLAN.md](PLAN.md). These artificial distributions say nothing
about manufacturing yield. The five selected cells are stress tests.
A returned point can be milder than a random failure, as in MUX2 and the
level keeper. Any strict violation suffices for a refutation.

## Independent numerical checks

* [samples.py](samples.py) builds uncoupled B-source circuits from scratch,
  using explicit shunts and separate terminal capacitances. Each batch of
  20 copies runs synchronously in a single shared library instance. Gear
  order at most 2, UIC, 0.5 ps maximum step, relative tolerance 1e−6.
  Nominal ngspice MOS models are not used. The missing optional system
  spinit file produced a startup warning. No circuit required it.
  A disk guard checkpointed the process between cells. The restart used
  the saved row indices and the same seeds, without discarding a sample.
* Each checked witness, the 20 closest draws and the worst draw per
  case were run individually with at most 0.05 ps and relative tolerance
  1e−9. No threshold classification changed. The two failing INV_X1
  draws were 5060 and 8572 (zero based). The latter missed by about 38 µV.
* [cross.py](cross.py) uses the external AnyCell RK4 simulator with a separate parser, a different evaluation of
  transistor current and fourth-order Runge–Kutta with 0.125 ps steps.
  It regenerates every random vector and compares all 50,000 decisions.
  There were zero disagreements and the largest absolute deviation was
  3.95 µV or less. It also checks all seven returned failing points at
  two resolutions. These floating-point checks are attempts to falsify
  results. Only the rational replays support the certificates.

## A quantitative check on the rare case

For INV_X1, three supplementary [certificates](data/rare) each prove safety
by themselves if the rail is at least 0.944 V, temperature is at least
15 °C, **or** the physical pMOS shift is at most 20 mV, respectively.
Thus only the intersection of the remaining ranges can fail. That box
occupies (0.004/0.12) × (35/105) × (0.020/0.080) = **1/360** of the uniform
volume. A fourth certificate establishes failure on a smaller box with
rail at most 0.9409 V, temperature at most −12 °C and shift at least
35.2 mV. It occupies 3/87500. In both tests the RC driver, nMOS shift,
initial voltages and shunt ranges keep their original freedom.

The [preplanned conditional run](RARE-PLAN.md) had 1,024 failures among
10,000 additional ngspice draws inside the 1/360 corner. Weighting by its
volume gives **284.4 failures per million** (approximate individual 95%
Wilson interval 268.4–301.4 per million). For a fresh independent batch
the estimated chance of zero failures is (1−p)^10000, about **5.8%**.
This is a model-based estimate of repeated experiments. It does not change
the observed 2/10,000 or the primary negative result.

## Deterministic bounds after the sampling experiment

For INV_X1 the **probability itself** under the ideal continuous uniform
distribution is bounded by

    238823 / 1125000000 ≤ p ≤ 84057 / 250000000.

That is about **212.287 to 336.228 per million**. The upper bound is less
than 1.59 times the lower. For independent ideal batches the corresponding
probability of **no** failure in 10,000 draws lies between **3.46% and
11.97%**, rounded outwards. The lower miss bound uses the upper
failure rate and vice versa, since (1−p)^10000 decreases with p. Using
the observed 2/10,000 directly instead gives a plug-in estimate of
13.53%. Two hits are too few to pin down the underlying probability.
The bounds use no statistical confidence assumption. They assume the model,
parameter measure, checker and exact volume accounting. In particular
the measure on the real box differs from any finite pseudorandom generator.

This [follow-up](MASS-PLAN.md) was designed after seeing the draws. Its
observation time and threshold are unchanged. It divides the small corner
into 625 rectangles of supply and temperature. Within each it proposes
one low-shift passing slice and one high-shift failing slice. The DC
formula only proposes the cuts. Each accepted slice has an ordinary
**universal transient proof** with the required direction at 90 ps.
All remaining dimensions retain their full width.

[Mass replay](masscheck.py) rebuilds every rectangle and checks every
accepted slice, 807 in total, with the original exact checker. The record's
index, cut values and original corner binding jointly identify a subclaim.
It requires disjoint interiors, visits every tile exactly once and adds
interval products using fractions. The lower bound is the sum of the
proved-failing volumes. Subtract the proved-passing volumes from 1/360
for the upper bound. Endpoints of adjacent closed sets have zero mass.
The unexplained strip may all fail or all pass. The earlier smaller
failing box is not added again. No hypothesis that voltage varies
monotonically with a parameter is needed. To reproduce, run
`python3 -B replay.py` offline or `python3 -B masscheck.py data/rare`
after [setting up AnyCell](REPRODUCE.md#external-anycell). Evidence is in
[mass.jsonl](data/rare/mass.jsonl).
