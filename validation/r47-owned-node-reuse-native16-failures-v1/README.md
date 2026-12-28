# Native Node reuse component: preserved failures

The fixed component contains 16 captures and 16 fresh replays across both clients, before/after optimization, float32/float64, and clone/sum versus view/sum. Each complete case retains full wire equality, all eight Owner tables, lease lifetime checks and descriptor-only cleanup.

V1 failed on the original client because the fixture expected `AccumulateGrad` instead of the actual `torch::autograd::AccumulateGrad`. V2 changes only that assertion literal in the numerical worker; complete request and wrapper inverses are retained.

V2 completed the original canonical float32 clone/sum capture and replay: 665 frames and 10 complete Owner reads. The next original float32 view/sum case failed at `x.grad_fn` with native status 7. No optimized client was executed and no native optimization qualification is claimed. Both failures used the original 180-second / 2-GiB envelope. Full 344/3043 suites and full PyTorch qualification remain separate.

The two original `COMPLETE_PROOF.json.zlib.b64` archives contain all 10 and 43 failure-time files, including complete wire and Owner records. Root decoded both archives and verified every original member. `ROOT_REVIEW.json` lists 160 checks and exact proof inventories. The 16-case population is retained for the repaired native implementation.
