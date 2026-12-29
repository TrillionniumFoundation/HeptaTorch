# Complex rank-N no-grad fill

Original cases2874–2877 cover rank5/rank6 C32 input fill and C64 cast-output
fill under no-grad. They now match exact reference data, version, warnings
and backward observations on both clients.

Three native functions change, with eight additional HIA instructions:
native_f32_nograd_fill_admit_v1 admits bounded tracked plain C32 leaves;
complex_fill_v1 selects rank-N cast kind43 while inline keeps64162;
native_half_cast_fill_audit_r47_v1 recognizes that leaf in whole-Owner
dtype audit. Complete graph and Owner validation, version checks,
all-address preflight, stores and version commit remain active.
Both14-file clients are byte-for-byte unchanged.

The four failures pass4/4 and unchanged original24 plus highrank6 pass30/30,
on both clients. Every native batch checks all eight Owner tables, final
release census, full wire replay and full Owner-byte replay.
Complete-HIA actual-Owner controls pass2 positive and16 negative cases.
They cover grad mode, rank65, requires-grad, cross-rank kind, missing view
row, missing storage, offset overflow and unrelated invalid dtype. Every
rejection preserves all payload and Owner bytes except the error word.

All64 units, all14 limits, all8950 SSA/CFG bodies and a fresh65-command
build pass. Maximum SSA slot2046; image16,769,024 bytes;8192 bytes headroom.
The original failures and first candidate status9 failures remain in the
evidence archive, along with both pre-native request-path launch mistakes.

INTEGRATE.py applies three reversible edits to pinned parent index
028d4596ad5ff06bad1ca1aaeee69ac0f4f1ca0c469f560039cfae1848d8d3d1:

    python3 -I -S -B INTEGRATE.py --assembler COMPLETE_ROUTES.py --source-index PARENT_STATIC_SOURCE_INDEX.json --guards ORIGINAL_GUARDS --output FRESH_DIRECTORY

STATIC_SOURCE_INDEX.json binds110 files. ENDPOINT_BINDING.json binds the
native build. ACTUAL_RESULTS.json records exact cases and results.
FILL_MODEL_CONTROLS.py executes the complete HIA helpers on captured Owner
data. EVIDENCE_LOCATION.json pins the full archive and per-member index.
EXPORT_EVIDENCE.py verifies every source and archived record.

This package qualifies34 distinct original cases per client on native312c.
It does not claim full3043, full source257, portable R50/R51 equivalence or
completion of the PyTorch rewrite. Later joint endpoints and their full
population results are recorded separately.
