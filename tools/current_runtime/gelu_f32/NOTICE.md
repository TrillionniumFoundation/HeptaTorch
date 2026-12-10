# Source and algorithm notices

The complete source files in this directory are retained as provenance for the HIA derivation. Existing notices are preserved in full in those files. This document does not replace their licenses.

## CORE-MATH scalar erf and tanh

`upstream/glibc-2.41-s_erff.c` retains the original CORE-MATH binary32 erf file, revision bc385c2, including Copyright (c) 2022–2024 Alexei Sibidanov and its full permission and warranty notice.

`upstream/glibc-tanhf.c` retains the original CORE-MATH binary32 tanh file, revision b1ecd83, including the same named copyright holder and full permission and warranty notice.

The HIA source emitter records the 56-by-8 erf coefficient table, the eight small-argument coefficients, and the two eight-coefficient tanh rational polynomials from these complete pinned originals. Arithmetic order and constants remain visible in the generated HIA and derivation record.

## glibc expf and exp2f data

`upstream/glibc-2.41-e_expf.c` and `upstream/glibc-2.41-e_exp2f_data.c` retain Copyright (C) 2017–2025 Free Software Foundation, Inc. and their GNU Lesser General Public License version 2.1-or-later notices. The full license text is included as [upstream/glibc-COPYING.LIB](upstream/glibc-COPYING.LIB).

The HIA scalar Gaussian-exponent path uses the recorded 32-entry binary64 table, original scaled polynomial coefficients, range reduction and operation order. Its admitted domain is the nonpositive exponent used by GELU; this is not a general expf implementation claim.

## SLEEF

The complete SLEEF files are retained: `sleef-5a1d179-sleefsimdsp.c`, `sleef-avx2.c`, `sleef-df.c` and `sleef-estrin.c` under `upstream/`. Their original Copyright Naoki Shibata and contributors 2010–2024 and Boost Software License 1.0 notices remain in the original source. The source header points to [the complete Boost Software License 1.0](https://www.boost.org/LICENSE_1_0.txt).

The vector tanh and Gaussian-exponent derivations follow the pinned SLEEF operations and explicit FMA order. The vector erf derivation follows the pinned ATen Vec256 implementation, rather than substituting standalone SLEEF or MKL VML erf.

## PyTorch and recorded AVX2 implementation

All included PyTorch source originals remain complete, including Gelu.h, CPU Activation.cpp, the dispatch Activation.cpp and vec256_float.h. The source contract identifies the oracle d0f2af8 and target 31a77fc originals separately. The included Gelu.h and dispatch Activation.cpp files have identical full bytes at those two commits; this local observation is not a claim of global API or numerical equivalence.

The recorded AVX2 disassembly files are retained alongside the complete source evidence to document the scalar/vector operation order observed in the pinned implementation. Numerical acceptance remains the complete fixed reference and exact integer HIA comparisons recorded in the model evidence.
