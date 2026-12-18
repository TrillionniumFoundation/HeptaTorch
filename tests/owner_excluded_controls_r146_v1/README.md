# Owner lifecycle controls on the identical R145 runtime

This package cold-builds the complete R145 runtime with the retained original Owner, then compares public lifecycle behavior against the R145 new Owner. The complete runtime source is identical. All 28 non-Owner compilation units have identical source, object and stderr bytes, so the control isolates the Owner implementation.

The original low-rank observer, transport, complete physical Owner reader and lifetime assertions are reused without modification. The frozen controls cover retained-root accumulation before a Saved failure, a partial traversal that has already visited one node, both command orders in a mixed frame, ordinary backward rollback, wrong-size seed rollback and successful partial backward. Both sigmoid and tanh use shapes [1] and [2,4]. Each paired check compares every request and response byte, every complete Owner endpoint and the final eight-table lifetime state.

## Current evidence

The independent control cold build passed. Its complete report is retained here. The first actual 28-case paired observation finished with 24 passing pairs and four failures in the new test's assumption about `freed -> retain_grad` frames. Original and current images both stop after the nonzero partial result. The complete original `ua2019_entry` blocks b55 through b59 explicitly set the stop flag for that result. The first failed report and its identity are retained; its outcome is not changed.

The v2 probe corrects only that new test expectation, with a complete reversible source edit. It also checks that the skipped retain_grad command has no effect. Only the four affected cases were launched again. The executor disconnected before their final terminal and result files could be read. Those four outcomes remain unconfirmed, and no automatic replay was made. The raw local paths and exact recovery work are recorded in continuation-state.json.

This commit publishes test sources, the complete control build report and the interrupted observation state. It does not promote the default runtime, alter registry acceptance counts, or claim full PyTorch coverage. Full control qualification requires transporting both complete observation reports and frame archives and verifying the v2 result.
