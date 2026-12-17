# Actual 2814 Saved / retained-gradient / lifetime result

The fixed 2814 candidate passed every case in the complete original 105-case population, and its separate full raw replay also passed. Each phase covered 22,128 protocol frames and 60,763 complete Owner observations. Both authoritative jobs exited 0 with complete, durable stdout/stderr and empty stderr.

The native job was `1a2853b4bea-774e-2b80`; the independent replay job was `1a285614854-774e-2c8a`. Native execution took 2365.2101120240986 seconds; the complete replay took 2100.2959051057696 seconds. The original population, actual Torch reference, all 84 descriptor words, all eight Owner tables, Saved versions, retained-gradient and public-alias lifetime checks, and allocated-prefix rollback expectations were retained.

The exact candidate source is 9,236,384 bytes with SHA256 `9fb8a2df88f89dfce2f9680566000244f44604379845782349176f0fa1ace9e4`. Its actual cold ELF is 10,649,600 bytes with SHA256 `2f85c419adbfb046c7aff393cc1a4054f7aec98d0f4aad46fb6465a39c159ced`. The native report is 76,195,785 bytes / `d7bae42a7226a70fda4ee06a6d3d3985e125abf1d12c16b928b2eb73cd4a31de`; the replay report is 76,195,802 bytes / `c7b64bcd20aa6701a0d9b26992b8258271ad6e12147fad20423bd206da4c252e`.

The earlier 2812 run remains recorded as 104 passed / 1 failed. Its rank-4 offset multiplication case exposed a real singleton-stride difference in the nonleaf explicit seed. The 2814 successor fixes only the private elementary seed path after proving a distinct result Tensor, Storage, and Version and preserving every non-singleton stride. Public seeds and the current matrix fallback remain protected. Earlier 58/47 and 73/32 attempts also retain their original results; the narrow observed TensorImpl-generation successor does not equate reused addresses while an alias is still live.

The result qualifies this fixed image for this complete population. It does not qualify a different integrated image, every possible mixed autograd graph, or the full PyTorch contract. The newer 3143 clone convergence has a separate source and paired-cold result and requires its own complete numerical gates.

Small authoritative receipts and original outer records are preserved in `evidence/actual-native-v5` and `evidence/actual-full-replay-v5`. The large raw native/replay trees remain on the original H host pending a separate complete archive and Library readback; this document does not claim that custody step has already completed.
