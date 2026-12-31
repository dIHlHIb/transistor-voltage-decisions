# What a decision means

A deck specifies one input scenario with DC rail `v`, ground `0`, and any
independent PWL sources. In particular a high PWL endpoint is exactly 1 V at
all rail values. Logical pins held at rails are directly tied, so all copies
of a given rail share the same voltage. Bars for clock enables are ideal
separate inputs where shown. The specified launch is a box, with no proof
that a preceding vector necessarily prepares it. Inverter X1 has an RC input
driver. X4 includes an RC load wire and probes the far end. Each has two
actual states. The master is one clocked inverter, a receiver and a switched
feedback path. The C²MOS test is dynamic storage over a finite window. The
SRAM and released bus tests alone have infinite duration.

## Model

For n and p set σ to +1 and −1 respectively. In volts, ps, fF and mA use

    u = max(0, σ (G + δ) − min(σ D, σ S) − 0.30 + 0.0006 (T − 27))
    I(D to S) = β u clamp(D − S, −u, u)
    β = (W/L) × (0.10 for n or 0.05 for p)

The two channel terminals each add 0.2 fF per µm of width to a fixed
reference and the gate adds twice that. Gate current is zero. Positive
specified load current leaves the first node. These flat decks have diagonal
capacitance, so each voltage derivative is net entering current divided by
the sum of its explicit and device capacitances. There is no BSIM, leakage,
body effect, junction current, crosstalk, random process correlation, or
foundry calibration. Source or drain bulk forward bias over 0.3 V anywhere
in the checker box blocks acceptance. This limit does not add a diode.

All ranges are closed and independent, with one fixed choice per trajectory.
For an external disturbance on a node, the integral of its absolute current
on every interval of length at most the window is bounded by the node budget.
Impulses are excluded. A PROVED claim must hold strictly over every instant
of the specified closed time interval. A REFUTED claim gives a legal fixed
vector with zero disturbance and an interval tube lying strictly on the
failing side at a specified time. This is an existence result under the
analytic dynamics. A tube which merely crosses the threshold proves neither.

## Why subdivision reuses the same proof

[Upstream argument](https://github.com/dIHlHIb/anycell-transistor-voltage-certificates/blob/main/PROOF.md)
and the corresponding [Lean comparison](https://github.com/dIHlHIb/anycell-transistor-voltage-certificates/blob/main/proof/Core.lean) apply per slab of
real duration. Each row is a vector of integer µV bounds for both signs of
each node. The comparison subtracts a continuous memory for disturbances.
Its bound and rate are recomputed from the same capacitance matrix, budget
and window over the entire trace. No reset occurs when a row is added.

For each signed face j of a finite slab, the original checker requires

    a[j] + (t1 − t0) × upper_signed_speed(a,b,j) ≤ b[j].

The rate includes the memory charge rate. Time is in ps and the rate is
in µV/ps. The rate encloses the whole slab including the one-µV collar,
with the restriction to that face. Bounds between rows are affine. The
entry, every intervening face, bulk domain and strict readouts at both
ends of every overlap with the observation are all checked. Infinite tails
use the original stationary test.

`gridcheck.py` accepts an optional integer count for **each** original slab.
It reconstructs times as a + j(b−a)/n for j from 1 through n, in exact
rationals, retaining the original end and sharing the endpoint row between
successive pieces. It rejects missing counts, non-integral values, excessive
counts and subdivision of an infinite tail. If present, the list spans
the complete original grid even for a refutation. The original checker then
truncates to the witness time and verifies the original input binding.
The affine bound on any new slab comes from its own checked rows. No step
is inferred by interpolating an unchecked trajectory.

Nothing in `AnyCell.excursion`, `Slab` or `run` requires integral picoseconds.
The elapsed fraction h in the existing theorem still uses the duration of
the particular slab. This is a different choice of candidate rows for the
same theorem. The tapers in step size and the corner guesses are untrusted
search choices. A smaller grid can fix a failed iteration or a loose
enclosure, with no guarantee of doing either. Even as time steps shrink, the
interval evaluation can combine different extremes on adjacent faces or
devices and gradually forget which choices were fixed together.

The search calls the extended checker to filter candidates. The original voltage
checker shares AnyCell’s parser and device intervals with the search.
The offline checker uses separate code. The upstream theorem assumes the link from
the physical dynamics to each face inequality. Lean 4.19.0 checked the
additional case split in this review. Neither Python implementation has
been formally verified.

### Independent replay of the frozen cases

[verify30.py](verify30.py) reads only the fixed inputs identified by the
frozen manifest through [alpha30.py](alpha30.py). It uses a separate flat
deck reader and integer arithmetic, without any AnyCell imports. Voltages
use a common denominator including the memory grid, rational parameter
limits, threshold shifts and all input ramp fractions. Each face selects
the least outward own voltage and most outward neighbour voltage in the
signed coordinates. For fixed gate drive, inflow increases with neighbour
voltage and decreases with own voltage. For either polarity, the overdrive
magnitude is largest for favourable current and smallest for opposing
current when computing an upper bound. On these decks no transistor
gate is its own dynamic channel terminal.

The checker sums signed currents, divides by the smaller capacitance for
positive inflow or the larger for negative inflow, and adds the memory
rate. It checks the resulting inequality by integer multiplication.
On these grids all finite probes start and end on integer knots. Checking
every included row covers all affine segments between them. The two
infinite holds start at zero and use one transfer and a stationary bound.
The independent checker binds each tile to its coordinates and the
original corner, and checks the rounded miss bounds with integer powers.
It agrees with the original replay on all decisions and displayed margins.

## Four additional proofs

The [charge comparison](next/ARGUMENT.md) augments a verified voltage
guard with compensation for every nonempty node subset. It decides
NAND4, NOR4, OAI22 and TINV on a 1/8 ps mesh. The references are search
choices. [verifycuts.py](verifycuts.py) independently forms an integer
voltage unit whose denominator includes the divisors of each charge
level by both capacitance endpoints, all ramp positions and the memory
rounding grid. Signed currents are integers in the corresponding squared
voltage unit times a common gain unit. Rational arithmetic gives the
final integrated charges and exact integer comparison rows.

## Six earlier search stages

1. `bench.py retry` first tries a directionally weak corner at 1 ps, then
   the original integer-level search with a choice of subdivisions. It tries
   a local retry on excessive movement (over 130 mV) or failed iteration or
   domain checks, followed as needed by uniform steps of 1/2, 1/4 and 1/8 ps.
   If still unresolved it searches for a witness at the weak corner and
   the original 12 candidate points with a finer adaptive mesh. Splits stop
   at 16 per original slab. This reuses `solve.advance` exactly. A large
   iteration residual often appears when a small internal capacitor couples
   two strong conducting channels. It is a symptom. A step-size ablation
   is better evidence than the magnitude of a residual.
2. `relax.py` investigates whether a different iteration resolves more
   cases. On every baseline U it tries damped updates toward the requested
   next row, recomputing all signed currents from the previous iterate.
   It uses a small upward pad when rounding candidate levels. It sweeps
   1, 2, 4, 8, 16 pieces and tries four stress corners at 8. A signed speed
   estimate in floating point is used only for proposing a row. After a
   failure, even the printed approximate deficit is a search diagnostic.
   Every accepted row is re-evaluated by the original rational checker.
3. `partition.py` targets remaining loss of parameter correlations. At a
   junction, the largest inflow to one node and the smallest outflow from
   another can use opposite shifts on the same transistor. Partition the
   switching series device shift, temperature and rail. Children overlap at
   the midpoint. `boxcheck.py` reconstructs both closed halves from the
   original parameter range. It accepts a tree only with verified universal
   leaves on both sides and unmodified input digests at every node. A point
   certificate never establishes a half. The new logical rule is case
   analysis on a total order, stated and proved in [Split.lean](proof/Split.lean).
   Lean 4.19.0 checked this file using only core Lean. The association between the chosen
   parameter and the two child ranges is still trusted Python, as is the
   association of each face with the inherited comparison theorem.
   The initial search tries at most seven cuts on a branch and abandons
   a tree if it cannot close a leaf. A subsequent exploratory pass on the
   remaining cases prioritizes two internal channels of the output drive
   polarity where available. It allows 12 cuts and stops splitting after
   visiting 160 nodes. Failed trees contribute no decisions.

The quick command `cell.py` starts with the baseline. For finite, diagonal
scalar cases here it uses the damped path and then parameter splitting,
stopping at first success. The slower exact retries are available separately
via `refine.py`. The measurement scripts instead give both alternatives all baseline U cases
so their effects can be compared. None of the trial rows relaxes the original
temperature, mismatch, capacitance, charge, launch or readout requirements.

### Reading the failure diagnostics

[diagnostics.csv](data/diagnostics.csv) is a controlled numerical comparison
on the same 18 baseline U cases, using the same damped search at 1/8 ps.
Its four right columns give *candidate* signed readout margins. They vary
two things separately, restoring either midpoint parameters or zero charge.
They are deliberately excluded from the verdict count. The on-rate hint
is a dimensional scale for a node. Sum the conductances of all incident
channels assuming 0.7 V overdrive and add resistor conductances, then
divide by its smallest total capacitance. This can count devices that
cannot be on together. It is a rough rate in inverse ps, not an eigenvalue
or evidence of a failure.

All 18 have positive candidate margins at midpoint with no disturbance.
With the full parameter ranges and zero disturbance only four stay
positive. Keeping the charge budget but fixing the parameters at midpoint
gives 17 positive candidates. The master latch loses its margin with
either source of uncertainty. This comparison separates the fast-node
iteration symptom from uncertainty left after the time grid is fine.
It cannot assign each lost mV to a particular physical cause.

The [last pass](FOCUS.md) changes only which parameters are cut and how far
search may continue. A 15-level bound in the replay code accommodates the
new trees. Every candidate count, duration and slack still goes through
the same checks. In all versions, exhausting a branch is inconclusive
even if the trial margin is large and negative.
