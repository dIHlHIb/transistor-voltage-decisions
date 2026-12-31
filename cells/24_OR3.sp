* 24_OR3
Vdd v 0 1
Va a 0 PWL(0 1 2p 1 8p 0)
M3 x a 0 0 n W=1000n L=100n
M4 x 0 0 0 n W=1000n L=100n
M5 x 0 0 0 n W=1000n L=100n
Cx0 x0 0 0.28f
M7 x a x0 v p W=4200n L=100n
Cx1 x1 0 0.28f
M9 x0 0 x1 v p W=4200n L=100n
M10 x1 0 v v p W=4200n L=100n
Cx x 0 2f
M12 y x 0 0 n W=1300n L=100n
M13 y x v v p W=2600n L=100n
Cy y 0 6f
.end
