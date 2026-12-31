* 13_AOI211
Vdd v 0 1
Va a 0 PWL(0 0 2p 0 40p 1)
Cx00 x00 0 0.32f
M4 y a x00 0 n W=1500n L=100n
M5 x00 v 0 0 n W=1500n L=100n
M6 y v 0 0 n W=950n L=100n
M7 y 0 0 0 n W=950n L=100n
Cz0 z0 0 0.38f
M9 y a z0 v p W=3100n L=100n
M10 y v z0 v p W=3100n L=100n
Cz1 z1 0 0.38f
M12 z0 v z1 v p W=3100n L=100n
M13 z1 0 v v p W=3100n L=100n
Cy y 0 5f
.end
