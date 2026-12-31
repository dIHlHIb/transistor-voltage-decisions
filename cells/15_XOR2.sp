* 15_XOR2
Vdd v 0 1
Vb b 0 PWL(0 0 2p 0 8p 1)
M3 bb b 0 0 n W=800n L=100n
M4 bb b v v p W=1600n L=100n
M5 ab v 0 0 n W=800n L=100n
M6 ab v v v p W=1600n L=100n
Cbb bb 0 2f
Cab ab 0 2f
M9 y bb v 0 n W=700n L=100n
M10 y b v v p W=1400n L=100n
M11 y b ab 0 n W=700n L=100n
M12 y bb ab v p W=1400n L=100n
Cy y 0 4f
.end
