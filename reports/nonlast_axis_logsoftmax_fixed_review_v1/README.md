# Fixed non-last-axis log-softmax source review

This package preserves six complete official PyTorch source files from commit d0f2af8b66b20da4baa50644c0cd3f887a2eae2e and a source-only review of the ordinary F32 non-last-axis forward/backward path.

The class axis is accumulated serially for each spatial position. Maximum starts at negative infinity and uses an ordered strict comparison. Complete spatial vectors use vector exp, the short exp tail is scalar, and every log—including its short tail—uses the vector map implementation. Source expressions retain (input-max)-log_sum and grad-exp(output)*sum ordering. Build-specific custom math, FMA contraction, and exact NaN payload selection remain explicit open conditions.

No Torch, Hepta runtime, compiler, linker, or new numerical reference was executed. This review does not change the 192-case expectations and does not grant numerical qualification.
