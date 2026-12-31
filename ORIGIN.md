# Source and licence

The study extends [dIHlHIb’s AnyCell](https://github.com/dIHlHIb/anycell-transistor-voltage-certificates).
Its [MIT notice](https://github.com/dIHlHIb/anycell-transistor-voltage-certificates/blob/main/LICENSE)
is retained in [LICENSE](LICENSE). No third-party source code is bundled.
[UPSTREAM.sha256](UPSTREAM.sha256) identifies the original baseline, checker,
comparison proof files and licence by content. These match the
[upstream manifest](https://raw.githubusercontent.com/dIHlHIb/anycell-transistor-voltage-certificates/main/SHA256SUMS)
consulted on 31 December 2026. The study used public source text with
blank lines restored, verified against those digests. The upstream branch
may change. Check the hashes before using a separate checkout.

[OPTIONAL.sha256](OPTIONAL.sha256) names the upstream arithmetic exporter
and RK4 simulator for optional reruns. The original experiment used a
whitespace-restored copy of the simulator. Its 256 nonblank lines agree
with the displayed upstream text after whitespace normalization. Its
byte hash differs. The exporter originally used a local adaptation.
The supplied [adapter](export_rows.py) now calls the upstream writer with
the extended checker. Neither optional tool determines a voltage verdict.
See [reproduction](REPRODUCE.md) for the two replay paths.

[design.py](design.py) generates all 30 circuits from textbook CMOS
series/parallel duality, transmission gates and inverter feedback.
The sizes, loads, stimuli and thresholds are local choices. Circuit names
describe familiar functions without implying a match to any library.
The five loaded cases deliberately stress weak drives. They give no
estimate of the prevalence of faults across a library.

The package contains no foundry data, model cards, library netlists,
timing tables, layouts, upstream circuits or upstream reference results.
All voltage decisions use the analytic alpha law. The ngspice and NumPy dependencies
are external as well.


The [charge checker](cutcheck.py) and search extensions import the
external source identified above. The [standalone reader](alpha30.py),
[voltage replay](verify30.py) and [charge replay](verifycuts.py) do not.
The external [law](https://github.com/dIHlHIb/anycell-transistor-voltage-certificates/blob/main/laws.py)
and [circuit assembly](https://github.com/dIHlHIb/anycell-transistor-voltage-certificates/blob/main/physics.py)
define the 45 nm adapter's admission conditions. The [memory](https://github.com/dIHlHIb/anycell-transistor-voltage-certificates/blob/main/proof/Core.lean)
and [channel](https://github.com/dIHlHIb/anycell-transistor-voltage-certificates/blob/main/proof/Drive.lean)
arguments are also external. The release includes its own Lean comparison
files and the four generated integer ledgers. The ledger importer needs
the external row type only when running Lean.
