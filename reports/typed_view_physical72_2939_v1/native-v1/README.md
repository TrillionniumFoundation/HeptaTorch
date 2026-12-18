# Actual Half/BF16 nonempty direct-view72 on HIA2939

The exact source `74764611917fe95fc1edb7b30a5724e7689686449aca4e52507b36e97b421f44`
and native `736f11b233c93b9f93bb69a897945661a581bc5fbda7a3fa5e91ced80b3c4b2b`
pass all **72 new cases, 72 backwards, 1,584 frames and 4,032 complete Owner
observations**. The sole actual native job is `1a286e6c154-774e-3efb`: exit0,
82-byte outer stdout, zero stderr, both complete EOFs, no timeout. Its complete
4,856,262-byte numerical report is preserved here as `native72-report.json.gz`.
The complete 1,051,636-byte cold binding agrees before and after.

The new Half reference is an actual fixed Torch2.15.0+cpu/d0f2af8 AVX2,
single-thread run, `1a286d7abca-774e-3e4c`, with exit0 and complete EOFs.
It contains all six layouts by six fixed bit patterns. The entire wheel and
seven loaded core files match before and after; this does not assert the whole
private installation was inventoried. Its complete 1,600,870-byte report and all
eight original durable process files are retained in `complete.zip`; the same
report is also independently retained as `report.json.gz`.

The Half source is an explicit whole-byte inverse of the original BF1636
producer. In addition to dtype/pattern substitutions, its manual gradient
layout follows the actual dense-versus-nondense AccumulateGrad contract.
`verify-observations.py` independently reads every Half word using integer
arithmetic: 2,304 incoming logical and 2,304 leaf logical words, 3,888 incoming
physical words and 4,608 retained-clone words. Actual Half index-add-to-zero
canonicalizes NaN payloads while keeping their sign; the copy route preserves
the original payloads. The BF16 vector32 NaN partition is not transferred to
Half. Both complete actual dtype populations drive the native comparison.

The original BF1636 producer **remains FAIL**: its old manual leaf-layout
comparison failed, while its actual observations were fully captured. The new
fixture asserts that original failure and its exact equalities, reads all
actual fields, and never rewrites the old verdict. For both dtypes it checks
all logical and physical gradient words, Versions, strides, offsets, storage
extents, two retained clone gradients, unchanged leaf/seed storage and complete
eight-table/descriptor cleanup. All four original nested Owner predicates have
unchanged ASTs; the complete source inverses and frozen bases are included.

The executed native source capsule, exact deployment, complete source-check
report, original request/launch/terminal and small raw streams are retained.
The source-host complete archive has 1,800 original files / 20,863,448 bytes,
including 1,381 unique Owner payloads / 964,653,120 decoded bytes. Every member
CRC/EOF/SHA/mode was checked there. Its 3,281,172-byte ZIP has SHA256
`3600de4efafa3a9e78f776d26226ae40bf13c72c3ebe74c53da8f6c2fc4b9951`.
The original archive transfer and independent protocol replay are subsequent
separate results; this commit does not claim those finished.

The first Half36 transport failed because its stat comparison included atime;
that original failure and the separate successful read-only correction are
retained. No numerical run was repeated to fix transport. This new finite gate
does not replace the original4/original876 or joint original35/F64 gates,
qualify another native image, add complete PyTorch declarations, or close the
whole rewrite. The whole rewrite remains HOLD.
