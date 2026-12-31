* 25_TG_LATCH
Vdd v 0 1
Vd d 0 PWL(0 1 2p 1 8p 0)
M3 x 0 d 0 n W=800n L=100n
M4 x v d v p W=1600n L=100n
M5 b x 0 0 n W=700n L=100n
M6 b x v v p W=1400n L=100n
M7 y b 0 0 n W=900n L=100n
M8 y b v v p W=1800n L=100n
M9 x v y 0 n W=550n L=100n
M10 x 0 y v p W=1100n L=100n
Cx x 0 1.8f
Cb b 0 2f
Cy y 0 4f
.end
