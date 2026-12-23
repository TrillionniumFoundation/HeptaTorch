# Existing native predicates: isolated public extension

This SOURCE-first package exposes five allocating CPU predicate operations that already exist in the selected native image. It adds both Tensor methods and top-level functions. The original isfinite methods, native implementation, 79 input recipes and 158 paired cases remain unchanged.

| Public operation | Existing HIA opcode | Public forms |
| --- | ---: | --- |
| isnan | 120 | Tensor.isnan(); heptatorch.isnan(input) |
| isinf | 121 | Tensor.isinf(); heptatorch.isinf(input) |
| isposinf | 123 | Tensor.isposinf(); heptatorch.isposinf(input) |
| isneginf | 124 | Tensor.isneginf(); heptatorch.isneginf(input) |
| signbit | 126 | Tensor.signbit(); heptatorch.signbit(input) |

## Exact scope

The declared public dtypes are Bool, I64, F32, F64, F16 and BF16. Rank remains 0 through 4. The original native element limit is 262144; the original refusal statuses remain 7 for unsupported dtype/rank and 3 for exceeding the element bound. Internal wrapped dtype 3 remains non-public. Outputs come from the unchanged native predicate_bits/predicate_tensor/predicate_layout path. The frontend does not classify values or invent result strides.

Each successful call requires a fresh no-grad Bool Tensor with independent Tensor, Storage and Version identities, zero Version and storage offset, the exact input shape/count, and unchanged complete input metadata. A failing result postcondition closes only the newly adopted result and preserves the original exception, including a secondary cleanup note.

The new helper accepts only the five exact integer opcode/string-name pairs above. It does not accept opcode 122; the existing isfinite path remains byte-identical and separate. Default allocating method/function forms are the supported boundary. out=, output aliasing, complex, sparse, non-CPU, additional dtype and higher-rank support are not added or qualified.

## Existing implementation and reference sources

The parent is the complete current isfinite Runtime e856718e and initializer c6fc1de4. All 202 original function/method regions are preserved. Four exact Runtime literal edits and two initializer edits add five methods, five functions and one closed Runtime helper. There are 213 complete definitions afterward. The original Runtime loader, save path, integer-axis parser, scalar-index behavior and entire selected 64-unit manifest are unchanged. Owner c7 is current parent ancestry; the self-seed candidate is not composed.

Ten complete HIA provider functions are checked against four whole current source units. The fixed Torch source is pytorch/pytorch commit d0f2af8b66b20da4baa50644c0cd3f887a2eae2e. The package retains complete copies of TensorCompare.cpp, UnaryOps.cpp, both CPU kernel files and native_functions.yaml, and verifies twelve complete relevant C++ functions. These are reference source facts, not executed numerical evidence.

## Actual SOURCE gate to run in Actions

The new workflow is .github/workflows/hia-predicate-public-extension-source.yml. It verifies fixed caller checksums and then runs isolated CPython 3.12 with -I -S -B. All 66 declared physical inputs are read completely, all 36 Python files are compiled, and both complete 26-file packages are imported with the original optimizer bridge. No Runtime or Tensor constructor, HIA compiler, native process or Torch operation is invoked in SOURCE mode.

The control population is exactly 150: the unchanged original isfinite 45; 45 new shared-transaction controls through isnan; 52 dtype/signature controls for the other four entry points; and 8 closed-dispatch refusals. Two real-file controls and the two original bounded-emitter controls are additional. Replies are explicit SOURCE metadata fixtures, never numerical reference output. The complete original 16 utility definitions remain unchanged in the derived checker.

The SOURCE process has a 600-second deadline and 30-second kill escalation within the original 12-minute step and 20-minute job. Complete stdout, stderr, exit status, full reports and partial failure outputs are retained. The unchanged original emitter retains a 2 MiB console budget and emits complete files or full-identity indexes; it does not print truncated JSON. The raw artifact remains complete, including hidden files.

## Qualification boundary

This package has been constructed and checked by hosted source reads and complete forward/inverse replay only. No CPython, HIA, native or Torch execution is claimed here. The workflow must execute and its complete report must be reviewed before a separate native admission is activated. Current isfinite or historical predicate results are not transferred.

The intended native qualification keeps each operation's 79 original public recipes and two call forms in its own 158-case child population, rather than enlarging an existing child's 600-second deadline. It will compare full native metadata, raw Bool values, layouts, Storage/Version, Owner/CAS and lifetime observations against newly executed fixed Torch. The five new operations imply 790 paired cases per native cold side across five bounded collectors; the original isfinite 158 population is untouched. This README records the plan only; no native workflow is activated by it.
