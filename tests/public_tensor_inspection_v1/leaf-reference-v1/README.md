# Independent fixed Torch leaf semantics

This package records sixteen independent F32/F64 graphs with scalar, vector, rank-two and rank-four inputs. Each graph observes its leaf input and two real clone results; the eight requires_grad=False graphs also observe a real transpose view. All 56 snapshots retain the original fourteen-field Torch observer. The expected is_leaf and is_view fields are read from the actual Tensor; no HIA metadata is used to construct expected values.

The original fixed interpreter, eleven provenance predicates, complete 17467/12567 custody, same-process identity, process audit, RNG invariance, AVX2/single-thread requirements, existing Oracle lock and original1200-second worker remain. run.py and collect.py are whole-file reversible derivations from the fixed CE/optimizer reference package da7927f1196854ee24140bbf1b1c2a2dd9401307. This is a new narrow reference population; earlier references are never regenerated or modified.

Source qualification does not qualify a native image, the original fourteen-field HIA contract, Owner tables, full35, backward values or Storage serialization. The separate 156-case draft remains an ordinary public protocol/identity test and cannot substitute for this independent semantic reference.
