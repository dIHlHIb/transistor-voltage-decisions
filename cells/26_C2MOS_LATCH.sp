* 26_C2MOS_LATCH
Vdd v 0 1
Vd d 0 PWL(0 1 2p 1 8p 0)
Cn0 n0 0 0.45f
M4 y 0 n0 0 n W=1450n L=100n
M5 n0 d 0 0 n W=1450n L=100n
Cp0 p0 0 0.45f
M7 y v p0 v p W=2900n L=100n
M8 p0 d v v p W=2900n L=100n
Cy y 0 4f
.end
