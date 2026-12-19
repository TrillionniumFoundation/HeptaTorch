# Signed-zero fixtures for the existing native Tensor API

This source-only change preserves the published eight baseline and twenty-six
autograd cases, the Runtime, the HIA source, the Owner, all budgets and the same
57 workflow steps. Two independent cases append 30 actions and 16 captures:
28 autograd cases, 295 actions and 158 captures per side. No native or Torch
execution has been performed for these appended cases.

The fixed source derivation uses 26 complete HIA bodies and seven whole official
Torch files at d0f2af8b66b20da4baa50644c0cd3f887a2eae2e. For x=[-1,2,3,-4],
weight=[2,-1], relu(x*weight).sum(), the predicted x gradient is [+0,-0,2,-1].
Its complete little-endian binary32 hex is
000000000000008000000040000080bf. The old, never executed source-draft expected
array [0,0,2,-1] missed the second zero sign. The published positive-weight case
remains unchanged. A separate negative-upstream ReLU case predicts [+0,+0,-4],
hex 0000000000000000000080c0. The fixed ReLU backward implementations select
literal positive zero; they do not multiply a zero mask by negative upstream.

The optional values_binary32_hex field preserves expected zero signs through
JSON regeneration. Four existing observers/readers require canonical lowercase
hex, exact complete length, and allow differences from packed numeric values
only between positive and negative zero words. Actual native and reference
bytes, metadata, public requests, ownership checks and their exact cross-side
comparison are unchanged. The two cases include repeated canonical gradient
access, binding clear and independently held gradient captures after public
parent release.

The source evidence has 171 checks; generation has 264; the independent
whole-source/fixture/contract/workflow review has 1070. A separate peer has
47 narrowly scoped source checks. Nine JS representation-specification
rejections are not Python or native execution. The reviewer's first mistaken
wire-variable assertion and its one-line source correction are fully retained;
the production sources did not change for that correction.

The ready file contains a reproducible fresh loader. It reads every immutable
parent and generated file, reproduces all three full reports byte-for-byte and
preserves the complete peer capsule. Publication and actual workflow execution
remain with the root publisher. No refs are modified by this work.

A subsequent peer found three unchanged qualifier-entry totals in the first
candidate: 52 cases, 530 actions and 284 captures across two sides. The producer
already reported the expanded 56, 590 and 316. The corrected source requires
those exact new totals; all other predicates remain. The old fifteen-file
candidate, its limited source PASS reports and fresh replay are preserved as
history. That limited review did not detect the later-confirmed interface bug;
there was no Python, native or Torch execution of the defective candidate.
The final review derives the three entry totals from the full immutable fixture
and checks their agreement with the native reader's complete declarations.
