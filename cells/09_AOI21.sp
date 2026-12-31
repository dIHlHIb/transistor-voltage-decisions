* 09_AOI21
Vdd v 0 1
Va a 0 PWL(0 0 2p 0 8p 1)
Cx00 x00 0 0.32f
M4 y a x00 0 n W=1500n L=100n
M5 x00 v 0 0 n W=1500n L=100n
M6 y 0 0 0 n W=950n L=100n
Cz0 z0 0 0.38f
M8 y a z0 v p W=3100n L=100n
M9 y v z0 v p W=3100n L=100n
M10 z0 0 v v p W=3100n L=100n
Cy y 0 5f
.end
