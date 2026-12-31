* 08_NOR4
Vdd v 0 1
Va a 0 PWL(0 1 2p 1 8p 0)
M3 y a 0 0 n W=1000n L=100n
M4 y 0 0 0 n W=1000n L=100n
M5 y 0 0 0 n W=1000n L=100n
M6 y 0 0 0 n W=1000n L=100n
Cx0 x0 0 0.28f
M8 y a x0 v p W=4800n L=100n
Cx1 x1 0 0.28f
M10 x0 0 x1 v p W=4800n L=100n
Cx2 x2 0 0.28f
M12 x1 0 x2 v p W=4800n L=100n
M13 x2 0 v v p W=4800n L=100n
Cy y 0 5f
.end
