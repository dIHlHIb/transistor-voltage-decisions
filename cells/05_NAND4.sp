* 05_NAND4
Vdd v 0 1
Va a 0 PWL(0 0 2p 0 8p 1)
M3 y a v v p W=2000n L=100n
M4 y v v v p W=2000n L=100n
M5 y v v v p W=2000n L=100n
M6 y v v v p W=2000n L=100n
Cx0 x0 0 0.28f
M8 y a x0 0 n W=2400n L=100n
Cx1 x1 0 0.28f
M10 x0 v x1 0 n W=2400n L=100n
Cx2 x2 0 0.28f
M12 x1 v x2 0 n W=2400n L=100n
M13 x2 v 0 0 n W=2400n L=100n
Cy y 0 5f
.end
