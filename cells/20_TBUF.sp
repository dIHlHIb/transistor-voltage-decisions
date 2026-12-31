* 20_TBUF
Vdd v 0 1
Ve e 0 PWL(0 0 2p 0 8p 1)
Veb eb 0 PWL(0 1 2p 1 8p 0)
M4 db v 0 0 n W=1000n L=100n
M5 db v v v p W=2000n L=100n
Cdb db 0 2f
Cn0 n0 0 0.45f
M8 y e n0 0 n W=1450n L=100n
M9 n0 db 0 0 n W=1450n L=100n
Cp0 p0 0 0.45f
M11 y eb p0 v p W=2900n L=100n
M12 p0 db v v p W=2900n L=100n
Cy y 0 5f
.end
