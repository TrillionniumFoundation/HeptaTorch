# Locked Torch F64 rounding backend on the recovered ROG host

The actual reference matrix contains 1,056 cases: scalar and vector lengths 1 through 40, 63, 64 and 65, with eight positive/negative signaling-NaN payload patterns rotated through every lane. All 8,104 trunc words preserve signaling bits; all 8,104 floor words and all 8,104 ceil words quiet them. The original eleven oracle checks passed, ATen was AVX2 with one thread, and MKL_ENABLE_INSTRUCTIONS, MKL_CBWR and MKL_VML_MODE were unset.

An independent C diagnostic built with -fno-builtin calls the local glibc 2.43 libm functions. All three functions quiet the same eight words and raise FE_INVALID. This separates the observed Torch trunc behavior from the host libm behavior.

Actual GDB breakpoints at all exported MKL trunc kernels recorded EXHAynn for n=1, 4 and 65. The backtrace connects that kernel through the MKL threader and vmdTrunc to ATen's AVX2 trunc kernel. The loaded libtorch_cpu.so was hashed before and after. A separate read-only service observation returned CPU code 0, table index 6, and the same EXHAynn symbol. Collected disassembly shows EXHAynn's integer/move handling preserves high-exponent words, while H8/L9/Z0 use rounding instructions. Those alternative kernels were disassembled; they were not credited as this host's selected runtime path.

Pinned upstream source references are recorded in evidence.json. ATen's trunc double specialization calls MKL vmdTrunc; floor/ceil use vec::map and AVX2 vector rounding methods. MKL selection also depends on its service configuration, so a CPU vendor string alone is not an automatic dispatch contract.

These are reference/backend diagnostics. They do not modify HIA numerical code, relax the oracle, alter old quiet-profile evidence, or close automatic cross-CPU dispatch. Explicit native quiet/preserve profiles require separate complete-image execution evidence.
