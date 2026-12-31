* 12_OAI22
Vdd v 0 1
Va a 0 PWL(0 1 2p 1 8p 0)
Cx00 x00 0 0.32f
M4 y a x00 v p W=3000n L=100n
M5 x00 0 v v p W=3000n L=100n
Cx10 x10 0 0.32f
M7 y 0 x10 v p W=3000n L=100n
M8 x10 v v v p W=3000n L=100n
Cz0 z0 0 0.38f
M10 y a z0 0 n W=1550n L=100n
M11 y 0 z0 0 n W=1550n L=100n
M12 z0 0 0 0 n W=1550n L=100n
M13 z0 v 0 0 n W=1550n L=100n
Cy y 0 5f
.end
