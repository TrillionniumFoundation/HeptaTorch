# main2817 complete parent-source API repair

The actual [source run 50051091298](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/50051091298) and [cold run 50052459224](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/50052459224) failed with `KeyError: 'input'` before native compilation.

Two call sites passed the parent's HIA source-edit ledger to a generic constructor inverse API. The original 22 HIA edits are valid: their `before_source` and `after_source` identities describe replacement fragments, with `positions_before` and `positions_after` for complete-source positions. They are a different protocol from constructor records whose `input` and `output` bind whole stages.

Both sites now invoke the complete original `parent_producer.compose(main, donor)` entry point and compare its entire returned proof with the complete original source checker's admission. The CLI also binds the complete donor ledger and rereads every admitted source input after reconstruction.

This revision changes six main source/checker/workflow files and four cold receiving files. The 2817-function HIA candidate remains exactly 9,213,149 bytes / `fa36c63961c39fb0937fbf7036363b45348ba9da2e05624468201eb9dce74cc9`. All five source models, numerical expectations, output schemas, original commands, and resource limits remain unchanged.

Root and independent reviews checked all ten complete files, every original and direct source inverse, both corrected parent calls, and the full 65/69 main and 194/65 cold input maps. The original cold runner, exporter, thirteen protected cold helpers, eleven steps and 209 archive selections are retained.

**Actual corrected Python execution, cold native compilation and application qualification remain pending new CI.** The prior failed runs remain failed, and full PyTorch acceptance remains HOLD. The complete logs and original decoded stderr are preserved under `reports/ci_source_failures/`; this directory contains the production roster, direct inverses, author reviews, and independent/root reviews.
