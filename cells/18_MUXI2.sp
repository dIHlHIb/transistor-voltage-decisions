* 18_MUXI2
Vdd v 0 1
Vs s 0 PWL(0 0 2p 0 8p 1)
M3 sb s 0 0 n W=850n L=100n
M4 sb s v v p W=1700n L=100n
Csb sb 0 2f
M6 x s v 0 n W=1000n L=100n
M7 x sb v v p W=2000n L=100n
M8 x sb 0 0 n W=1000n L=100n
M9 x s 0 v p W=2000n L=100n
Cx x 0 2f
M11 y x 0 0 n W=1000n L=100n
M12 y x v v p W=2000n L=100n
Cy y 0 5f
.end
