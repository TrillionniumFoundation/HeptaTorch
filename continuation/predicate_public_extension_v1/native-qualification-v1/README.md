# Five separately qualified public predicate operations

This package runs both Tensor methods and module functions for isnan (120), isinf
(121), isposinf (123), isneginf (124), and signbit (126). Every value is obtained
from the actual native HIA operation or the fixed actual CPU Torch process.
No Python classification is used. The original isfinite implementation, its
79-recipe/158-case plan, collector and qualification files remain unchanged.

## Finite scope and original observations

Each operation uses all 79 complete original public input recipes from
tests/numeric_predicates/cases.py, in their unchanged order and with their exact
raw input bits. This includes F32, Bool, I64, F64, F16 and BF16, scalar/rank4,
empty and singleton cases, supported noncontiguous/offset/overlap/zero-stride
views, signed exceptional floating bits, exponent grids and both exhaustive
65536-encoding half formats. The original 18 internal wrapped-float64 recipes
remain outside the public API scope. Native rank4, numel262144 and refusal
statuses are unchanged.

The four operations present in the original 485-case list retain their exact
original CASES indices. signbit is explicitly a new operation on the original
79 input recipes: original_case_index is null, while original_input_ordinal and
the entire original recipe are retained. No historical signbit result is
invented. Both public call forms are independently executed.

The complete original Observer.tensor/Memory, fixed Torch setup/tensor readers,
1930-byte strict compare_complete function, 2203-byte validate_suite and
892-byte read_observation remain unchanged. The new compare_operation wrapper
checks both operation bindings before calling that original comparator.
Its legacy isfinite comparison schema and status strings are retained as
format ancestry, with explicit predicate_operation/predicate_opcode fields.
They never imply an old isfinite numerical result.

Each stopped native child replays all original journal frames, EOF/exit,
raw Owner CAS files, 84 descriptor words, 159 empty Owner proofs, 791 complete
checkpoints, no-gradient edges and result survival after releasing all inputs.
A new reader additionally binds the exact single predicate request, input handle,
opcode and complete successful returned Tensor handle between the original
input/result checkpoints. It preserves the whole original output verifier.

## Execution and bounds

Each operation has a distinct fixed numeric input. It launches exactly two
native cold children and one fixed Torch child, with the original 600-second
child deadlines and unchanged reference custody. Per operation: 316 strict
native/reference comparisons, 158 cold checks, 318 complete empty Owner checks
and 1582 complete checkpoint replays. The five-operation total is 1580 strict
native/reference comparisons and 790 cold checks. No tolerance or observation
is removed. A shared current4019/c7 image is freshly built twice; self-seed
storage is not composed into this lineage.

The separate admission SOURCE must be read in full from the same execution.
It compiles all 242 declared Python inputs, verifies 601 complete physical
inputs, five original import controls, two complete package imports, 150
method controls, 13 admission refusals and seven exact annotated-pin controls.
Each numeric SOURCE then reads all 622 fixed inputs, compiles 253 Python files,
replays all five whole-source derivations and the original adapter ancestry,
and runs 18 controls. The added control uses the real original packet/parser
on explicit synthetic bytes: one accepted opcode/result pair and four rejected
opcode/result/count/payload mutations. It does not construct a Runtime or Tensor.
The original SOURCE17 control scope remains, including exact recipe and real
observed-file mutation checks.

The SOURCE workflow has no native or Torch execution. Each of its six source
programs has the original 900-second TERM deadline and 30-second KILL grace.
All five numeric source steps can retain independent failures after the shared
admission succeeds. The job is bounded at 130 minutes. The unchanged complete
file emitter has one combined 2 MiB console budget for 145 declared roles;
large files remain index-only in the console and complete in the artifact.
All raw source outputs, hidden files and failure streams remain retained.

## Qualification boundary

This SOURCE-first package enables no native workflow. Actual admission SOURCE,
numeric SOURCE and subsequent fresh complete native/Torch results are separate
gates. The existing actual frontend SOURCE150 report is retained as evidence of
that earlier scope only. No source, ancestor build, or old numerical result is
transferred into five-operation numerical qualification.

## Corrected admission binding

This version supersedes the unpublished 18d9 numeric SOURCE snapshot. The prior
c88 admission run failed a SOURCE negative-control target lookup: the control
looked for self._runtime while the real Tensor method uses self._live().
The repaired admission preserves its complete production methods and native
admission body, corrects that one control literal, and updates its exact physical
bindings. This package binds the complete repaired family from admission READY
59dfa07cc1ace475197a8d8d8332024b0771c8ee.

Only the numeric driver's fixed canonical SOURCE pin changes. All 20 complete
driver functions, the other four numeric programs, five plans, strict comparator,
Owner/frame validators, 600-second child limits and 79-by-two populations remain
byte-identical to the reviewed numeric snapshot. The full original source and
JSON derivations still replay, with the additional driver binding edit recorded.
The old failed admission remains failed. A fresh complete repaired admission
and all five numeric SOURCE results are required; none is claimed by this
source construction, and native execution remains a separate held step.
