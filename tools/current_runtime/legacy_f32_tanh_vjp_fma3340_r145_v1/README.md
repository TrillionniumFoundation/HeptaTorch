# Original F32 tanh derivative with one factor rounding

Only the tanh block of back_unary changes. It calls the existing integer fmaf(-y, y, 1), followed by the existing mulf(g, factor). The R140 sigmoid ordering and all 3339 other inherited functions remain unchanged. The complete seven-function scalar-math closure is frozen from the actual parent; no host floating backend or new scalar helper is introduced.

The parent is the independently generated combined 3340-function sigmoid/tanh/Owner source. Complete source/function/producer inverses, all SSA definitions and call arities are checked. Source admission and cold builds do not grant numerical qualification. The original frozen sigmoid and tanh cases must run unchanged on the resulting native image. The global PyTorch rewrite remains incomplete.
