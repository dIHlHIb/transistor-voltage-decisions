# Frozen experiment

Written on 2026-12-31 before running any circuit. See the UTC line below and the
separate pre-run manifest of the actual decks and JSON. No library files.
I use one vector and one obligation per sized cell. A pair of inverters with
different drive strength counts twice, a new vector on one cell never counts.
The goal is a characterization screen for representative cell types, not
full truth tables, exhaustive pin arcs, a process library or a flip-flop proof.

Times are ps. H means strictly above 0.8 V and L strictly below 0.2 V at the
output y throughout the indicated closed interval. Load rows test the
DC-level guarantee after settling with an explicit current sink for H or
source for L. Drives are ideal fixed waveforms or the actual shared rail
as shown in the decks. The law is AnyCell alpha throughout. VDD 0.94–1.06 V,
temperature −20 to 85 C, independent physical gate shifts ±40 mV,
all explicit shunts ±15%, launch boxes in the JSON. No extra disturbance
on the five load tests. Else absolute injected charge at each node over
**every** sliding 10 ps is at most 0.005 fC, except rows 25–27, 29–30
where each budget is 0.04 fC. Only explicit shunts vary, terminal charges
follow the fixed law. Step 1 ps for the baseline.

| ID | Cell | Scenario | Need | ps |
|---|---|---|---|---|
|01|INV_X1|low from RC driver, 82.5 µA|H|90|
|02|INV_X4|rising input, distributed load|L|32–45|
|03|NAND2|01, 87 µA|H|90|
|04|NAND3|011 to 111|L|64–80|
|05|NAND4|0111 to 1111|L|78–94|
|06|NOR2|01, 129 µA|L|90|
|07|NOR3|100 to 000|H|68–82|
|08|NOR4|1000 to 0000|H|88–100|
|09|AOI21|AB+C, 010 to 110|L|54–68|
|10|OAI21|(A+B)C, 101 to 001|H|56–70|
|11|AOI22|AB+CD, 0110 to 1110|L|60–74|
|12|OAI22|(A+B)(C+D), 1001 to 0001|H|65–78|
|13|AOI211|AB+C+D, C holds low output during slow A edge|L|0–60|
|14|OAI211|(A+B)CD, C holds high output during slow A edge|H|0–60|
|15|XOR2|TG select, 10 to 11|L|48–60|
|16|XNOR2|TG select, 00 to 01|L|50–62|
|17|MUX2|TG selects rail, 91 µA|H|90|
|18|MUXI2|change select to high data, inverting output|L|55–68|
|19|TINV|enable inverting driver with high data|L|50–62|
|20|TBUF|enable noninverting driver with high data|H|58–70|
|21|BUF_X2|slow rising input|H|55–70|
|22|BUF_X4|falling input|L|40–55|
|23|AND2|01 to 11|H|57–68|
|24|OR3|100 to 000|L|72–88|
|25|TG_LATCH|closed, input toggles, stored one|H|0–100|
|26|C2MOS_LATCH|clocked inverter isolated, stored zero|L|0–35|
|27|FF_MASTER|clocked input inverter open then closed, capture one|H|55–95|
|28|LEVEL_KEEPER|high dynamic node with feedback, 25 µA|H|90|
|29|SRAM6T|word line low, precharged bitlines|y−yb > 0.70 V|0–infinity|
|30|BUS_HOLD|weak feedback, released low line|L|0–infinity|

## Decision and failure criteria

Publish all 30, including any malformed rows as unresolved with the error.
Try the unchanged search first. Classify the first obstacle. Retry unresolved
rows on finer time partitions with exactly the same input hashes and physics,
separating universal and witness search. Report independent effects of changing
corner selection. Never count a candidate until replayed. A single accepted
false certificate kills the claim of soundness. Fewer than 24/30 checked
decisions fails this screen for breadth. Fewer than five additional decisions
fails the substantial improvement target. These tests do not measure accuracy
against silicon. Keep fixed regardless of results.

On rows 01,03,06,17,28 run 10,000 independent uniform parameter vectors per
row with no injected disturbance. Use seed 123100 + row number (Python Random,
sorted range keys), include launch and shunt variation. Keep all five even if
undecided. Integrate the same charge and current equations in small batches.
Compare with ngspice behavioral sources including all available failing points.
A miss requires a certified failure and zero observed failures. Zero misses
across the five kills the proposed demonstration of a missed failure.
Report counts, uncertainty for zero, and numerical cross-checks. Never equate
the chosen uniform measure with production yield.
Frozen 2026-12-31T08:00:43Z
