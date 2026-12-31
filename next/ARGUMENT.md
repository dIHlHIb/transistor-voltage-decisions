# Why the four charge bounds work

Take any trajectory allowed by the [model](../METHOD.md). A transistor
between two dynamic nodes transfers exactly as much channel charge into
one as it removes from the other. Independent voltage bounds can spend
the most favourable value of the same uncertain current twice. In TINV,
fixing both terminals at their old adverse faces at 20 ps gives a
152.083 µA spread for M5. Summing the two individual maxima would allow
that much fictitious inflow. The sum of the two actual currents is zero,
including when the channel reverses. The face voltages need never occur
together. [Diagnostic calculation](../independent.py) · [Values](independent.log)

## Exact scope

The four circuits have only MOS channels and diagonal shunts, fixed DC
body rails, no dynamic gates, and one scalar output. Each physical
capacitance Cᵢ is fixed and positive. If a terminal has charge c(V − Vbody),
its charge **change** is c ΔV because the body stays fixed. A gate's
terminal charge is on its driven pin. There is no gate-to-channel coupling
or body current in this law. A moving body, mutual capacitor or diode
would require a new balance. The auxiliary voltage proof still checks
the 0.3 V forward-bias limit on every slab, including the disturbance
allowance and a 1 µV collar. It has no output test.

| Deck | Launch in sorted node order, V | Driven pins, 2–8 ps | Direction to bound |
|---|---|---|---|
| [NAND4](../cells/05_NAND4.sp) | x0, x1, x2 each 0–0.02, y 0.94–1.04 | a rises | y upward |
| [NOR4](../cells/08_NOR4.sp) | x0, x1, x2 each 0.94–1.04, y 0–0.02 | a falls | y downward |
| [OAI22](../cells/12_OAI22.sp) | x00 0.94–1.04, x10 0.2–0.4, y and z0 each 0–0.02 | a falls | y downward |
| [TINV](../cells/19_TINV.sp) | n0 0–0.02, p0 and y each 0.94–1.04 | e rises as eb falls | y upward |

These are Cartesian products. The launch need not be in DC equilibrium
or below the chosen rail. NAND4 can start with x0 below x1, or vice versa.
Only the printed ramps and ties apply. In particular TINV has simultaneous
ideal 0–1 V and 1–0 V ramps, with no skew variable. Taking independent
envelopes over a slab also admits combinations of pin voltages that cannot
occur together. This only enlarges the upper bound.

## Quantities shared across sets

Write u = V for a low target, u = 0.94 − V for a high target, and orient
the currents by the same sign. The offset 0.94 is a constant. It is
independent of the actual supply. Let Uᵢ(t) be the integral of the absolute
disturbance current, in fC. Bᵢ = 0.005 fC, W = 10 ps, Rᵢ = Bᵢ/W.
Define the memory once per node over the **whole** trajectory by

    Zᵢ(t) = Uᵢ(t) − Rᵢ t
    Aᵢ(t) = Zᵢ(t) − min { Zᵢ(s) | 0 ≤ s ≤ t }.

Splitting any interval into whole windows and a remainder gives
ΔUᵢ ≤ Rᵢ Δt + Bᵢ. Thus 0 ≤ Aᵢ ≤ Bᵢ. The running minimum cannot increase,
so ΔAᵢ ≥ ΔUᵢ − Rᵢ Δt. The memory is continuous and starts at zero.
The voltage guard can use the same construction scaled by its rounded-up
voltage allowance divided by Bᵢ. Neither comparison resets at knots.

For each node choose a continuous piecewise affine reference rᵢ. For
each nonempty subset S of nodes choose a continuous piecewise affine
level Kₛ. Put K∅ = 0. At every time the simultaneous assertions are

    qᵢ = Cᵢ (uᵢ − rᵢ) − Aᵢ
    Qₛ = sum over i in S of qᵢ
    Qₛ ≤ Kₛ.

The same qᵢ occurs in every set containing i. At entry, maximize each
Cᵢ(uᵢ − rᵢ) over the four combinations of launch and capacitance endpoints.
The expression is affine in either variable with the other fixed. The
sum of these maxima must fit under each initial level.

## Bounding each crossing channel

On one slab suppose S reaches or exceeds its bound and all gaps
Qₜ − Kₜ are at most ε = 10⁻⁸ fC. Subtraction gives

    i in S       uᵢ ≥ rᵢ + (Kₛ − K(S without i) − ε) / Cᵢ
    j outside S  uⱼ ≤ rⱼ + (K(S with j) − Kₛ + ε + Bⱼ) / Cⱼ.

The first line uses Aᵢ ≥ 0, the second Aⱼ ≤ Bⱼ. For the actual fixed
capacitance each right side is affine in time. Evaluate both levels and
the reference at the **same** endpoint, then take the worse endpoint.
Check both positive capacitance endpoints even if the numerator changes
sign. Intersect these one-sided bounds with the auxiliary voltage guard.

Only a channel with exactly one terminal in S contributes. To see why
the lower inside u and upper outside u give an upper bound, let x and y
be those signed physical voltages (remove the common offset), p the MOS
polarity and s the orientation. For fixed normalized gate drive g the
oriented inflow is

    a = max(0, g − min(s p x, s p y))
    J = β a clamp(y − x, −a, a).

For y ≥ x, J is nonnegative and increases with a. If sp = +1 the drive
depends on x, and if sp = −1 it depends on y. In either case lowering
x or raising y cannot reduce J. For y < x exchange x and y and negate.
The halves agree at equality. Choose the larger g for positive drop and
the smaller for negative drop, after bounding terminals. Include the
whole gate envelope, the physical mismatch before polarity, and the
temperature range. A shared rail used in several places can be bounded
separately at each appearance. No ordering of series nodes or monotonicity
of the transient in its parameters is needed.

## Continuous time and the strict window

Let h be the slab duration. With J⁺ the crossing inflow bounds, check

    ΔKₛ ≥ h sum J⁺ + sum over i in S of (h Rᵢ − min {Cᵢ Δrᵢ}).

Every term scales by elapsed fraction on a subinterval where the active
gap is nonnegative and all gaps are within ε. Charge balance gives the
same upper bound on ΔQₛ. Internal currents cancel before enclosure, absolute
disturbance is paid for by the memory increment plus Rᵢ times duration,
and Cᵢ is constant. Thus the active gap cannot increase there.

If a gap ever became positive, choose a positive level at most ε that it
reaches. Take the first time **any** gap reaches that level, then the last
nonpositive time of one attaining gap up to that hit. Finitely many
continuous gaps on a closed interval ensure these times exist. Between
them the preceding subinterval test forbids the increase. Tied hits cause
no problem. The shared endpoint gives the next slab's entry.

For the output singleton the bound is rᵧ + (K{y} + Bᵧ)/Cᵧ. It must be
strictly below the oriented threshold at every observed knot, including
both window ends and both capacitance endpoints. For each fixed Cᵧ,
affine interpolation preserves strictness between knots. The voltage
guard and the charge argument concern the same physical solution.
The piecewise current is locally Lipschitz in the states. With integrable
disturbances the guard keeps solutions bounded for continuation through
the finite window. Impulses are outside scope.

## Reference experiment

Candidate margins below are in mV on the same 1/8 ps grid, rounded to
nearest. Only the last column is used as evidence for these four decisions.
Negative values measure an inadequate bound. They do not establish
electrical failure.

| Cell | Voltage guard alone | Zero references | Move y only | Move all |
|---|---:|---:|---:|---:|
| NAND4 | −840.414 | −13.893 | 31.709 | 56.562747 |
| NOR4 | −672.074 | 19.526 | 43.395 | 54.104794 |
| OAI22 | −186.329 | −33.865 | 6.851 | 19.035638 |
| TINV | −223.067 | −107.462 | −27.976 | 1.745975 |

The [proposer](../cutsearch.py) starts the moving versions at adverse
launch values, predicts set levels P with the references held, then adds
P{y}/Cᵧ,max to the output reference and (P{y,i} − P{y})/Cᵢ,max to any
other moving reference. It rounds to µV and repeats from the unchanged
left row. Small residual charges reduce the cost of uncertain capacitances.
Search convergence plays no role in the proof. [Reference trials](ablation.csv)
· [Earlier diagnostics](../data/diagnostics.csv)

The [independent stress tests](../review/README.md) check the same guard and sums at positive mesh knots.

The [certificates](a/) store two guard faces per node and references
in µV, and set levels in units of 10⁻⁸ fC. Mask 1 selects the first
lexicographically sorted node. The masks run from 1 to 2ⁿ−1. All 7 or 15
sets cover the whole parameter domain. This cost grows exponentially.

## What Lean checks

* [Charge](../proof/Charge.lean) proves cancellation for lists without
  duplicate nodes, the two neighbouring-set inequalities, interpolation
  and strict readout for fixed positive capacity maps. It also proves
  memory accounting, row scaling and a nonincrease rule given the
  integrated edge bounds and node balances. Its ordered arithmetic and
  affine maps are supplied as hypotheses.
* [Trace](../proof/Trace.lean) proves the finite simultaneous first-hit
  argument and transfer across shared rows. Scalar compactness and
  intermediate-value consequences are assumptions. The crucial
  `bind` premise supplies a valid segment for each eligible excursion,
  with the right endpoint gaps. It does not construct one from a deck.
  The argument above explains why the actual balances supply it.
* [Assembly](../proof/Assembly.lean) constructs that segment for one
  trajectory and derives the slab and strict singleton output bounds.
  Parallel channels can be grouped by ordered endpoint pair, summing
  actual transports and individual allowances. Only dynamic nodes need
  balances. Its hypotheses still include the physical balance, memory
  increments, affine level and reference costs, row inequalities, scalar
  continuity facts and the two directional bounds on integrated crossing
  currents. It needs no assumption of nonincrease of the gap.
* [Bands](../proof/Bands.lean) checks 67,217 integer comparisons in
  1,052 [groups](ledger/) of at most 64 rows each using the external
  row definition. Each row requires q > 0 and a q + n ≤ b q. Strict
  readout uses a unit separation after clearing denominators.
  [Offline replay](../verifycuts.py) independently reconstructs the
  rows and compares the Lean files byte for byte.
* [Split](../proof/Split.lean) proves closed case analysis.
  [Legacy](../proof/Legacy.lean) checks the listed wiring obstructions.
  Neither theorem parses a circuit.

The [upstream memory and drive lemmas](../ORIGIN.md) are separate.
Lean does not establish parser correctness, the identification of physical
parameters, interval construction, the instantiation of those physical hypotheses, or
faithful export. There is no single kernel theorem asserting a voltage
for a SPICE file. [Related work](../PRIOR.md) · [Replay](../REPRODUCE.md)
