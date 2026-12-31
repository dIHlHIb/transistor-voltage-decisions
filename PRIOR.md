# Where the method fits

These comparisons concern scope. No competing tool was timed on these inputs.
The 30 cases measure the change in decisions under one fixed model. There is
no claim of priority for charge conservation, reachability, changes of
coordinates, probability bounds or certificate checking.

## Transistors and reachability

* [Chorng-Yeong Chu, chapter 5](https://www-vlsi.stanford.edu/people/alum/pdf/8810_Chu_SwitchLevelSimulation.pdf#page=90)
  discusses charge in switch-level simulation. Here a channel current
  cancels from the sum only when both channel terminals belong to the set.
* [Thao Dang, Alexandre Donzé and Oded Maler](https://www-verimag.imag.fr/~tdang/Papers/dac04.pdf)
  study analog and mixed-signal circuits with hybrid-system techniques.
  [Chao Yan, Mark Greenstreet and Jochen Eisinger](https://doi.org/10.1109/ASYNC.2010.25)
  address stiff dynamics in verifying an arbiter. [Sriram Sankaranarayanan,
  Franjo Ivancic and Thao Dang](https://theory.stanford.edu/~srirams/papers/tacas08.html)
  enclose reachable sets with template polyhedra. The linear forms here
  are sums of compensated node charges. Removing or adding one node gives
  the terminal bounds used to check a channel crossing the set.
* [Yang Song, Hao Yu and Sai Manoj Pudukotai DinakarRao](https://mason.gmu.edu/~spudukot/Files/TCAD14.pdf)
  use zonotopes for dynamic SRAM under threshold variations. The SRAM test
  here covers hold only. [Itrat A. Akhter, Justin Reiher and Mark R. Greenstreet](https://past.date-conference.com/proceedings-archive/2019/html/0959.html)
  use intervals to locate CMOS DC operating points. Our 90 ps readouts
  require a transient from a launch set. [Ahmad Tarraf and Lars Hedrich](https://ieeexplore.ieee.org/document/8576836)
  study automatic abstraction of analog circuits to hybrid automata.

## Verification boundary

[Fabian Immler](https://saloranta.de/immler/fabian/documents/immler2015reachability.pdf)
verified adaptive Runge–Kutta reachability in Isabelle/HOL. [Long Qian
and André Platzer](https://arxiv.org/abs/2611.25303) describe Lean checking
of proofs from Taylor models for polynomial vector fields. Here Lean checks
conditional comparison lemmas and exported integer inequalities. Python
connects those inequalities to the circuit.

[dIHlHIb's AnyCell](https://github.com/dIHlHIb/anycell-transistor-voltage-certificates)
supplies the baseline parser, current bounds, disturbance memory, moving
voltage bounds, witnesses, arithmetic export and comparison argument.
The study adds the frozen corpus, finer time grids, search over parameter
subranges, charge sums with moving references, independent replay and
a sampling experiment under the same law.

## Rare failures

[Lara Dolecek, Masood Qazi, Devavrat Shah and Anantha Chandrakasan](https://websrv.cecs.uci.edu/~papers/iccad08/PDFs/Papers/04B.2.pdf)
apply importance sampling to SRAM. [Jian Wang, Soner Yaldiz, Xin Li and
Lawrence T. Pileggi](https://doi.org/10.1145/1629911.1630041) use controlled
sampling and nested Monte Carlo. [David Varghese](https://www.cadence.com/ko_KR/home/resources/white-papers/accelerating-monte-carlo-simulations-wp.html)
describes accelerated variation analysis for Cadence Spectre FMC. The
[comparison here](SAMPLING.md) is with plain independent uniform sampling.
Its analytic probability bracket uses volumes with certified transient
outcomes. A single failing point supplies no estimate of manufacturing yield.
