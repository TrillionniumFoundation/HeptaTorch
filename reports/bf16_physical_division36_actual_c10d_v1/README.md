# Actual BF16 physical-division observations

The original 36-case diagnostic reports **FAIL**. Its final manual leaf-layout
comparison was wrong. The actual report, source, observations, streams and exit 1
are preserved unchanged. The separate integer readback succeeds; it does not
relabel that diagnostic, replay Torch, or qualify a HIA binary.

## Observed behavior

PyTorch 2.15.0+cpu at d0f2af8b66b20da4baa50644c0cd3f887a2eae2e ran with AVX2 and
one intra/inter-op thread. Six injective layouts and six bit patterns ran first
backwards through an explicit same-geometry as_strided view and two retained
preserve-format clones. Seeds use twice the row-major strides and offset 1.
The leaf hook saves ordinary Python data and returns None without retaining a
Tensor. Every original leaf/seed physical byte remained unchanged.

All 36 incoming gradients match the fixed FunctionsManual algorithm in every
logical/physical word, shape, stride, offset, storage size and Version. All actual
leaf-gradient logical words also match. For the rank-six strides (2,3,4,8,16,32)
scaled by 1, 2 and 3, PyTorch conservatively selects index_add_ and BF16 count
division despite exact injectivity. The physical extents are 66, 131 and 196.
Pure NaNs yield 63 visible FFFF words and one 7FC0 word at physical address 65,
130 or 195. Compact logical 64 division is wrong in all 15 pure-NaN controls.
The sufficiently separated holey layout (2,4,8,16,32,64) uses copy and preserves
all original NaN payloads and signed zeros.

## Preserved diagnostic error and independent readback

The manual final gradient used clone(preserve_format). Fixed clone_obey_contract
instead requires contiguous gradients for non-dense leaves. All 24 cases from
four non-dense layouts therefore fail the manual layout comparison, while the
actual gradients obey the fixed contract. No native failure is hidden by this
diagnostic explanation.

verify-observations.py uses only integer geometry and raw BF16 bits. It checks
all 2,304 incoming logical words, all 3,888 incoming physical words including holes,
all 2,304 leaf words, both retained clone gradients, actual Versions and all 18
compact controls. verification.stdout and verification-run.json retain its
actual successful standard-library execution. Original status remains FAIL.

## Provenance

The numerical job is 1a286a60f86-774e-3ba5: exit 1, stdout 745 B, stderr 0 B, both EOF.
The complete raw report is 1,596,354 B / SHA256 46cb9b808a60b6cfef71f7ef34bbb860744b2ce3f7d2c72a4f469e0895bfaa75.
The executed source is 12,770 B / SHA256 c42112dc77764bb97b3bca5495a1a958a88c0245962b738cf11fc5c41b1885f8.
Preservation job 1a286a847d1-774e-3bd0 only compressed/reread existing bytes and exited 0.
Both complete durable job directories are included. Twelve exact source edits
recover the preserved 9,021 B predecessor; the offset-based inverse also handles
a deleted line unambiguously. Three complete official sources are Git-pinned.

The executed program verified the whole wheel and seven complete core members
before/after the cases, before its final assertion failed. PASS-only report
fields were not emitted and are not fabricated. No full reference environment,
original special4/876 gate, or full PyTorch rewrite qualification is claimed.

The report is stored as report.json.gz; decompression recovers all 1,596,354 original bytes. The readback consumes this complete gzip directly.
