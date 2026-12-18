# Integer Q60 tanh for the independent F32 nonleaf math path

This successor changes only ranknf32nonleafmath_forward_word's tanh callee and adds three integer helpers to the exact 3338 math v2 source. The existing sigmoid route, F32 VJP operations/order, tensor copy/add routine, all public dispatch, graph admission, layouts, allocators, and the original tanhf function remain byte-identical.

The mathematical algorithm reduces a finite positive binary32 input to u < 1/8, evaluates the degree-19 odd Taylor polynomial using Q60 integer limbs, reconstructs tanh(2u) = 2t/(1+t*t), then directly rounds and packs a binary32 word with ties to even. It uses no binary64 arithmetic or final binary64 conversion, no host math, and no expected tensor-word table. All coefficients are exact rational numbers generated from t' = 1 - t*t, then rounded to Q60; they are independent of every runtime reference. The source gate regenerates and binds every coefficient and validates the documented integer widths and shifts.

Inputs smaller than 2^-12 retain the original word (including signed zero and subnormals); magnitudes at least 10 return signed one; NaNs retain the existing canonical quiet-NaN policy. These branches do not establish full PyTorch special-value equivalence. No exhaustive correctly-rounded binary32 or MKL equivalence claim is made. Actual numerical qualification requires a separately bound native image and the unchanged fixed-Torch application observer; source checks and host algorithm exploration do not substitute for it.

The motivating actual 3348 report and its 72 strict tanh differences remain unchanged. No prior numeric qualification is transferred. This package is not registered as complete PyTorch coverage.
