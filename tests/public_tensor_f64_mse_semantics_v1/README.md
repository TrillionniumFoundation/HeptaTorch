# Fixed-Torch F64 mean/MSE SOURCE preparation

This package supplies fixed upstream semantics, new byte-defined cases, a future
Torch observer, and a finite independent peer of the five HIA arithmetic bodies.
It does not execute CPython/Torch/native, activate opcode 16, or replace the
original 135 public and 126 cumsum cases.

## Source findings

Both fixed Torch commits 31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457 and
d0f2af8b66b20da4baa50644c0cd3f887a2eae2e were read in full for 15 files.
Each file is identical between these two revisions. The evidence records all
whole upstream identities, 24 exact source sections with byte/character ranges,
and the complete original license. Upstream pins are not claimed as new
HeptaTorch copies.

CPU mean uses sum_out then div_(N), not the CPU mean_stub. Sum starts at +0.
F64 accumulation remains double. Dividing each item before summing changes
overflow and rounding, including the [DBL_MAX, DBL_MAX] case.

The contiguous x86 sum uses four cascade levels, four ILP groups, and an
order-dependent vector fold. The scalar tail precedes the final lane fold;
scalar rows also use four ILP accumulators. A private lane4/8 argument is not an
actual CPU/wheel qualification. TensorIterator uses serial_for_each below
32768 elements, with one thread, or inside a parallel region. Otherwise a
two-pass parallel tree may apply. The serial HIA cascade needs that actual
thread/dispatch context bound before a general matching claim.

MSE forward computes diff=self-target, then diff*diff, then mean. Its VJP is
(2.0/N)*(self-target)*upstream in that multiplication order. Target uses
(target-self) separately. Composite square/mean differentiation and negating an
already rounded self gradient can differ. The explicit NON_NATIVE models
retain overflow, finite one-ULP, and signed-zero distinctions.

MSE needs Saved values from both original operands, even when one is untracked.
Saving only the computed difference would miss mutations. Original Version,
freed-state, Owner, and publication ordering remain mandatory. Standalone mean
does not need the numerical input values for its VJP; do not conflate the two.

Empty mean/MSE has a NaN scalar and empty gradients. The future observer records
all actual bits, including zeros and nonfinites. Host-JS NaN payloads are not
an oracle. Existing ULP, zero-sign, and nonfinite comparison predicates remain
unchanged.

## New population and future observer

cases.json defines 21 cases using exact binary64 words:

- 15 proposed contiguous MSE/training cases: inference; both/target-only
  tracking; equal scalars and signed zeros; non-power-of-two normalization;
  overflow-sensitive VJP; positive-only cascade; empty rank3; nonfinites;
  same-tensor alias; detached shared-Version mutation; direct input mutation;
  untracked-target mutation; and two complete Linear -> MSE -> AdamW steps.
- Five mean component reference cases: empty, rank4 singleton negative zero,
  cascade order, sum-before-division overflow, and opposite infinities. This
  does not claim a public F64 mean entry is installed.
- One transposed-input reference, explicitly outside the candidate native
  contiguous domain.

Call collect_fixed_torch_cases(torch, population,
complete_parent_environment_provenance) only inside the established private
fixed-wheel supervised worker. It checks the git version and retains provenance;
it does not itself admit the wheel or native image. Keep the existing interpreter,
environment, process, EOF, timeout, and failure gates.

The observer records raw output/gradient words, shape/stride/version, exact
seed, complete Saved-error text/traceback, and whether gradients were published.
It reads leaf gradients or explicitly retained prediction gradients, without
suppressing warnings. The two training steps use the same parameters and AdamW
instance and record loss, all relevant gradients, parameters, and complete
step/exp_avg/exp_avg_sq state after each step. Native integration must use the
real public Linear/optimizer path in one admitted Owner/image, not Python math.

## Arithmetic peer and replay scope

The peer interprets all five actual HIA bodies in 0a64f458 using explicit
NON_NATIVE floating-operation and tensor-memory stubs. It passed 73 assertions
over 67 scenarios: both widths, scalar/vector/empty tails, cascade boundaries
16/256/4096, two-sided gradients, and invalid lane/count/side refusals.
It does not execute original floating helpers or establish object addressing,
Saved, Owner, ABI, opcode dispatch, or native qualification.

Native later corrected its callee provenance from rng03-local getw to the
global unit03 getw in fixed input 1d123df461c0bbe6fc59933e8a312b84e212c8cb.
The five arithmetic bodies are reported unchanged. This peer never interpreted
that old getw: its descriptor/memory operation was explicitly a stub. The
correction must not be confused with a successful global-address execution.

Use replayFixedTorchMseSemantics(input, readRaw, U, GitIdentity, capture) with
replay-input-v2.json / replay-source-v2.js. Nine whole immutable inputs are
read; complete intermediate returns are captured before comparison. The fresh
run passed 64 SOURCE checks plus the separate 71 source-model checks and 73
arithmetic assertions. No original 135/126 suite or upstream source download is
repeated.

A first replay program contained one extra parenthesis and failed before any
input read or model call. Its full source, original diagnostic, one-edit repair,
and exact inverse remain in history. A successful earlier model return was
stored before store(undefined) produced a secondary storage error; the complete
return and diagnostic remain preserved. Neither issue changed the fixtures,
observer, HIA bodies, or existing runtime.
