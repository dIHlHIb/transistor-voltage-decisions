* 19_TINV
Vdd v 0 1
Ve e 0 PWL(0 0 2p 0 8p 1)
Veb eb 0 PWL(0 1 2p 1 8p 0)
Cn0 n0 0 0.45f
M5 y e n0 0 n W=1450n L=100n
M6 n0 v 0 0 n W=1450n L=100n
Cp0 p0 0 0.45f
M8 y eb p0 v p W=2900n L=100n
M9 p0 v v v p W=2900n L=100n
Cy y 0 5f
.end
