* 14_OAI211
Vdd v 0 1
Va a 0 PWL(0 1 2p 1 40p 0)
Cx00 x00 0 0.32f
M4 y a x00 v p W=3000n L=100n
M5 x00 0 v v p W=3000n L=100n
M6 y 0 v v p W=1900n L=100n
M7 y v v v p W=1900n L=100n
Cz0 z0 0 0.38f
M9 y a z0 0 n W=1550n L=100n
M10 y 0 z0 0 n W=1550n L=100n
Cz1 z1 0 0.38f
M12 z0 0 z1 0 n W=1550n L=100n
M13 z1 v 0 0 n W=1550n L=100n
Cy y 0 5f
.end
