# Fresh AD48 complete model readback

This is an independent readback of the new capture preserved at `63c8b2fef050e5aa457fae3f1fe32a9cc44430dd`. The previous ephemeral capture remains recorded as lost. No native HIA backward qualification is granted here.

The fixed Oracle executed 48 recipes: F32, F64, F16 and BF16; leaf, negated nonleaf, detached leaf alias and explicit `no_grad`; scalar, dense vector and a layout with holes. Every recipe builds six graphs around two `logical_not_` mutations and then executes eight backwards with a live explicit seed. This produces 96 successful mutations, 288 graph constructions and 384 backwards: 288 succeed and 96 reject changed saved-tensor versions.

The pure reader independently generates every recipe and uses exact integer encodings of the four floating formats. It models the complete physical storage, logical words, offsets, strides, gradient flags, graph names, Tensor/Storage identities, Version changes and the alias surviving all parent releases. It reads all original JSONL rows through gzip CRC and EOF, all frozen source bytes and physical identities, all three actual loaded Torch files, complete streams and PID receipts, the complete original process inverse, and the unchanged resource limits.

The first pure execution passed in 2.708 seconds under the original exact-PID supervisor. It checked 9,768 complete snapshots, 1,632 full states, 777,024 physical bytes and 35,816 logical words. Twelve independent corruptions were rejected, covering mutated bits, saved-version errors, dense versus gapped gradient versions, retained accumulation identities, graph flags, missing backwards and release ownership.

## Observed distinctions preserved by the model

- Mutations preserve the existing graph metadata and increment the shared Version once each. A detached alias changes the original leaf's storage and Version.
- Constant-multiply graphs made before a mutation still backpropagate. A square graph made before either mutation rejects the mismatched saved Version; the square graph made after both mutations succeeds.
- Negated nonleaf gradients retain their original derivative. The retained subject gradient and the leaf gradient have separate Storage. Negative zero is compared as raw bits.
- Direct backward with a held explicit seed creates a dense leaf gradient at Version 1. A gapped leaf receives a contiguous gradient at Version 0. A second direct backward preserves the leaf gradient object and increments its Version.
- Retained nonleaf gradient accumulation creates a new gradient object at Version 0, while the leaf gradient accumulates in place.
- The exact error class and full saved-version message are checked for every rejected backward.

These conclusions cover this fixed actual cohort. They do not assert that every graph constructor or backward path is available in the current HIA image. The 202 leaf admission and all later graph validators must be bound to that image before native claims.

## Frozen inputs and results

The seven original capture producers remain unchanged. The new reader and its separately derived resource wrapper are under `model_v1/`. The wrapper's whole inverse restores the original discovery wrapper; all numeric resource thresholds and exact-PID, EOF and cleanup predicates are retained.

The complete reference gzip is 129,387 bytes, SHA256 `2429d14aa6b529ed63c83708eebed7feb3a1f9a0eff8cdffc566189ce1770a83`. The complete actual report is 25,599 bytes, SHA256 `1ae4c32a47bd434ac3e36cb9f20e0ab5ff32fd8e6f5bd03e5a04a6cc7c57c3f7`. The pure report is 86,185 bytes, SHA256 `12c1c62107b443c0b99016bfbf3f398f94abfacd46a0460ef8ef24613276c0ba`.

The full reference, captured producers and process records were saved in Library and independently downloaded. All 34 PAX members, all modes, complete compressed EOF and every original physical input were checked. Separate model results supplement that closed reference archive; they do not rewrite it.
