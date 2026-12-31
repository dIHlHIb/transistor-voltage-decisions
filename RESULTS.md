# All 30 voltage decisions

**23 proved, 7 refuted, 0 open.** Each row concerns one [scenario](PLAN.md) under the [square law](METHOD.md). Select a cell for its circuit, a requirement for its input ranges, or a verdict for the certificate.

For a proof, the margin is a lower bound on clearance throughout the closed window. For a refutation, it is a lower bound on the violation at the listed witness time. All margins are rounded down. The time column reports the tightest checked bound, with 0 denoting a stationary bound on an infinite hold.

| Cell | Required (V) | Window (ps) | Decision | Margin (mV) | Time (ps) | Method |
|---|---|---:|---|---:|---:|---|
| [01_INV_X1](cells/01_INV_X1.sp) | [y > 0.8](cells/01_INV_X1.json) | 90 | [REFUTED](data/base/01_INV_X1.json) | 4.269000 | 90 | base |
| [02_INV_X4](cells/02_INV_X4.sp) | [y < 0.2](cells/02_INV_X4.json) | 32–45 | [PROVED](data/retry/02_INV_X4.json) | 49.541240 | 32 | retry |
| [03_NAND2](cells/03_NAND2.sp) | [y > 0.8](cells/03_NAND2.json) | 90 | [REFUTED](data/base/03_NAND2.json) | 12.026000 | 90 | base |
| [04_NAND3](cells/04_NAND3.sp) | [y < 0.2](cells/04_NAND3.json) | 64–80 | [PROVED](data/deep/04_NAND3.json) | 0.198211 | 64 | deep |
| [05_NAND4](cells/05_NAND4.sp) | [y < 0.2](cells/05_NAND4.json) | 78–94 | [PROVED](next/a/05_NAND4.json) | 56.562747 | 78 | charge |
| [06_NOR2](cells/06_NOR2.sp) | [y < 0.2](cells/06_NOR2.json) | 90 | [REFUTED](data/base/06_NOR2.json) | 25.575000 | 90 | base |
| [07_NOR3](cells/07_NOR3.sp) | [y > 0.8](cells/07_NOR3.json) | 68–82 | [PROVED](data/deep/07_NOR3.json) | 0.477265 | 68 | deep |
| [08_NOR4](cells/08_NOR4.sp) | [y > 0.8](cells/08_NOR4.json) | 88–100 | [PROVED](next/a/08_NOR4.json) | 54.104793 | 88 | charge |
| [09_AOI21](cells/09_AOI21.sp) | [y < 0.2](cells/09_AOI21.json) | 54–68 | [PROVED](data/partition/09_AOI21.json) | 8.971879 | 54 | partition |
| [10_OAI21](cells/10_OAI21.sp) | [y > 0.8](cells/10_OAI21.json) | 56–70 | [PROVED](data/partition/10_OAI21.json) | 0.383299 | 56 | partition |
| [11_AOI22](cells/11_AOI22.sp) | [y < 0.2](cells/11_AOI22.json) | 60–74 | [PROVED](data/deep/11_AOI22.json) | 0.237981 | 60 | deep |
| [12_OAI22](cells/12_OAI22.sp) | [y > 0.8](cells/12_OAI22.json) | 65–78 | [PROVED](next/a/12_OAI22.json) | 19.035637 | 65 | charge |
| [13_AOI211](cells/13_AOI211.sp) | [y < 0.2](cells/13_AOI211.json) | 0–60 | [PROVED](data/retry/13_AOI211.json) | 71.476627 | 45 | retry |
| [14_OAI211](cells/14_OAI211.sp) | [y > 0.8](cells/14_OAI211.json) | 0–60 | [PROVED](data/retry/14_OAI211.json) | 133.528431 | 58 | retry |
| [15_XOR2](cells/15_XOR2.sp) | [y < 0.2](cells/15_XOR2.json) | 48–60 | [REFUTED](data/base/15_XOR2.json) | 2.866000 | 48 | base |
| [16_XNOR2](cells/16_XNOR2.sp) | [y < 0.2](cells/16_XNOR2.json) | 50–62 | [PROVED](data/base/16_XNOR2.json) | 154.652754 | 50 | base |
| [17_MUX2](cells/17_MUX2.sp) | [y > 0.8](cells/17_MUX2.json) | 90 | [REFUTED](data/base/17_MUX2.json) | 3.335000 | 90 | base |
| [18_MUXI2](cells/18_MUXI2.sp) | [y < 0.2](cells/18_MUXI2.json) | 55–68 | [PROVED](data/retry/18_MUXI2.json) | 0.870072 | 55 | retry |
| [19_TINV](cells/19_TINV.sp) | [y < 0.2](cells/19_TINV.json) | 50–62 | [PROVED](next/a/19_TINV.json) | 1.745974 | 50 | charge |
| [20_TBUF](cells/20_TBUF.sp) | [y > 0.8](cells/20_TBUF.json) | 58–70 | [PROVED](data/focus/20_TBUF.json) | 0.057437 | 58 | focus |
| [21_BUF_X2](cells/21_BUF_X2.sp) | [y > 0.8](cells/21_BUF_X2.json) | 55–70 | [PROVED](data/partition/21_BUF_X2.json) | 1.993000 | 55 | partition |
| [22_BUF_X4](cells/22_BUF_X4.sp) | [y < 0.2](cells/22_BUF_X4.json) | 40–55 | [PROVED](data/base/22_BUF_X4.json) | 14.198500 | 40 | base |
| [23_AND2](cells/23_AND2.sp) | [y > 0.8](cells/23_AND2.json) | 57–68 | [PROVED](data/partition/23_AND2.json) | 1.202659 | 57 | partition |
| [24_OR3](cells/24_OR3.sp) | [y < 0.2](cells/24_OR3.json) | 72–88 | [PROVED](data/partition/24_OR3.json) | 10.466659 | 72 | partition |
| [25_TG_LATCH](cells/25_TG_LATCH.sp) | [y > 0.8](cells/25_TG_LATCH.json) | 0–100 | [PROVED](data/base/25_TG_LATCH.json) | 92.017318 | 100 | base |
| [26_C2MOS_LATCH](cells/26_C2MOS_LATCH.sp) | [y < 0.2](cells/26_C2MOS_LATCH.json) | 0–35 | [PROVED](data/base/26_C2MOS_LATCH.json) | 137.837318 | 35 | base |
| [27_FF_MASTER](cells/27_FF_MASTER.sp) | [y > 0.8](cells/27_FF_MASTER.json) | 55–95 | [REFUTED](data/retry/27_FF_MASTER.json) | 212.823000 | 55 | retry |
| [28_LEVEL_KEEPER](cells/28_LEVEL_KEEPER.sp) | [y > 0.8](cells/28_LEVEL_KEEPER.json) | 90 | [REFUTED](data/base/28_LEVEL_KEEPER.json) | 10.438000 | 90 | base |
| [29_SRAM6T](cells/29_SRAM6T.sp) | [y − yb > 0.7](cells/29_SRAM6T.json) | 0–∞ | [PROVED](data/base/29_SRAM6T.json) | 166.242336 | 0 | base |
| [30_BUS_HOLD](cells/30_BUS_HOLD.sp) | [y < 0.2](cells/30_BUS_HOLD.json) | 0–∞ | [PROVED](data/base/30_BUS_HOLD.json) | 157.433620 | 0 | base |

## What changed

| Cumulative stage | Proved | Refuted | Open |
|---|---:|---:|---:|
| Original search | 6 | 6 | 18 |
| Finer grids, damping and witness search | 10 | 7 | 13 |
| First splits | 15 | 7 | 8 |
| Deeper splits | 18 | 7 | 5 |
| Targeted splits | 19 | 7 | 4 |
| Charge sums | 23 | 7 | 0 |

The [search history](results.csv) includes unsuccessful attempts and duplicate successes. The table uses the first success in column order. Five cases succeeded on both retry and relax. Early inconclusive bounds say nothing about electrical failure. See the [six search stages](METHOD.md) and the [charge comparison](next/ARGUMENT.md).

The CSV gives exact margins in V, time in ps, elapsed and CPU seconds, and peak memory in MiB. The elapsed sum includes every recorded attempt. The first six stages include parsing, search, serialization and acceptance. The charge columns separate proposal and check, excluding input setup. They do not include the final independent replay. Timing and lifetime peak physical footprint come from the original runs on a shared machine.

[Sampling comparison](SAMPLING.md) · [Scope and offline replay](README.md)
