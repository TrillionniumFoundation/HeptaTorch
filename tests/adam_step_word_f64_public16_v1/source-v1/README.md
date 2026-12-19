# Fixed Torch F64 step-word boundary reference16

The complete 84-file source gate passed locally. New observations are pending. The immutable 71-file large-step parent, including its complete nested 58/46/33/20 source gates, is retained unchanged. The driver changes only the public state-fill bound from <2**32 to <2**53; its whole execute body and full source inverse are included. Tensor observations, option serialization, lifecycle, held-state identity and version checks are otherwise unchanged.

Sixteen new cases cover Adam/AdamW, AMSGrad/maximize and default beta1/beta2 at 0.9999999999999999. Existing F64 steps are filled through public Tensor.fill_ at 2**32-2 in cycle2 and 2**53-1 in cycle6. Expected outputs come only from new fixed Torch execution. The plan contains 128 cycles and 3168 snapshots. It is F64 step qualification only; a separate root-owned F32 step matrix covers 2**24 behavior. Existing references are not resampled or edited.

The original complete provenance, 17467 private members, 12567 official members, 499 source inputs, shared strict-oracle lock, original11 probes, and 1200-second child/3600-second outer reference budget remain mandatory. The producer uses the original physical environment.json, not its copied identity record. No numerical qualification is asserted by this prepared packet.
