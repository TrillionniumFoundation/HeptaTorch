# Source notices and mathematical provenance

The new HIA routines and generator were written for this component on 2026-12-09. The private scalar and vector exponential arithmetic adapts the following source algorithms and constants. This notice accompanies the corresponding adapted portions of math.hepta and generate_math.py; the original copyright and permission texts remain in upstream/.

- SLEEF commit 5a1d179df9cf652951b59010a2d2075372d67f68, the submodule selected by the fixed PyTorch source: negative-input xexpf/expk2f/xexpm1f and double-float helper arithmetic. Copyright Naoki Shibata and contributors 2010-2024. Those portions are under the Boost Software License 1.0, included as upstream/sleef-LICENSE.txt.
- GNU C Library tag glibc-2.43, scalar e_expf.c and e_exp2f_data.c, including the FMA variant selected by the installed libm. Copyright (C) 2017-2026 Free Software Foundation, Inc. The corresponding adapted scalar-exp portions are under GNU LGPL 2.1 or later, with the complete text in upstream/glibc243-COPYING.LESSERv2. The upstream source files retain their individual notices.
- The glibc-2.43 scalar expm1f file carries the CORE-MATH expm1 implementation, revision bc385c2, Copyright (c) 2022-2024 Alexei Sibidanov, under its included permissive notice. The complete permission text is separately retained as upstream/LICENSE.CORE-MATH-expm1 and remains in the full C source.
- Fixed PyTorch commit d0f2af8b66b20da4baa50644c0cd3f887a2eae2e supplies Elu.h, Activation.cpp, vec256_float.h, and derivatives.yaml. Its complete license is upstream/LICENSE.pytorch.

The HIA adaptations use explicit binary32/binary64 words and the existing native arithmetic helpers. The private binary64 fused multiply-add is newly implemented for the finite polynomial paths. It is not exposed as a general public binary64 FMA operation. The original source files, exact revisions, complete notices, and byte digests accompany the source publication.

Primary source locations:

- https://github.com/pytorch/pytorch/tree/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e
- https://github.com/shibatch/sleef/tree/5a1d179df9cf652951b59010a2d2075372d67f68
- https://gitlab.com/gnutools/glibc/-/tree/glibc-2.43
