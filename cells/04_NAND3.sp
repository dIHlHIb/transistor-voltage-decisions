* 04_NAND3
Vdd v 0 1
Va a 0 PWL(0 0 2p 0 8p 1)
M3 y a v v p W=2000n L=100n
M4 y v v v p W=2000n L=100n
M5 y v v v p W=2000n L=100n
Cx0 x0 0 0.28f
M7 y a x0 0 n W=2100n L=100n
Cx1 x1 0 0.28f
M9 x0 v x1 0 n W=2100n L=100n
M10 x1 v 0 0 n W=2100n L=100n
Cy y 0 5f
.end
