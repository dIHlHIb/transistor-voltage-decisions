* 23_AND2
Vdd v 0 1
Va a 0 PWL(0 0 2p 0 8p 1)
M3 x a v v p W=2000n L=100n
M4 x v v v p W=2000n L=100n
Cx0 x0 0 0.35f
M6 x a x0 0 n W=1600n L=100n
M7 x0 v 0 0 n W=1600n L=100n
Cx x 0 2f
M9 y x 0 0 n W=1300n L=100n
M10 y x v v p W=2600n L=100n
Cy y 0 6f
.end
