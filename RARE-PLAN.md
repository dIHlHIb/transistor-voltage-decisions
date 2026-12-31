# Supplemental question on INV_X1

This test is supplementary. Keep the original 10,000-draw comparison and
its success criterion exactly as they are. Before inspecting any draws I
select row 01 for closer study because its 82.5 µA load is close to the
weakest pull-up current at 0.8 V with the input settled. The nominal formula
at the cold low rail with +40 mV shift is 0.14 × 0.5718 mA. That DC value
only motivates the cuts. All checks below still end at 90 ps.

Try three ordinary universal proofs on the full box each restricted by one
of VDD ≥ 0.944, temperature ≥ 15, pMOS gate shift ≤ 0.020.
Try an ordinary universal proof of y < 0.8 V in the box VDD ≤ 0.9409,
temperature ≤ −12, pMOS gate shift ≥ 0.0352. Leave everything else free.
Keep results even if any fail. If the three safe claims pass, estimate
probability by an extra 10,000 draws restricted to the remaining corner,
using Python Random seed 20261231, keys sorted as before. Multiply its
observed fraction by the product-uniform mass of that corner. Report the
implied chance of a clean 10,000-draw run. No change to the original
claims, ranges, failure thresholds or samples.
Frozen 2026-12-31T08:06:53Z
