* 27_FF_MASTER
Vdd v 0 1
Vd d 0 PWL(0 0 2p 0 8p 1)
Vclk clk 0 PWL(0 0 36p 0 40p 1)
Vclkb clkb 0 PWL(0 1 36p 1 40p 0)
Cn0 n0 0 0.45f
M6 x clkb n0 0 n W=1450n L=100n
M7 n0 d 0 0 n W=1450n L=100n
Cp0 p0 0 0.45f
M9 x clk p0 v p W=2900n L=100n
M10 p0 d v v p W=2900n L=100n
M11 y x 0 0 n W=1000n L=100n
M12 y x v v p W=2000n L=100n
M13 fb y 0 0 n W=550n L=100n
M14 fb y v v p W=1100n L=100n
M15 x clk fb 0 n W=550n L=100n
M16 x clkb fb v p W=1100n L=100n
Cx x 0 2f
Cfb fb 0 2f
Cy y 0 4f
.end
