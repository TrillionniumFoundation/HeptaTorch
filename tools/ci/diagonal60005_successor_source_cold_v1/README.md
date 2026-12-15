# Independent diagonal60005 SOURCE and cold build

This entry creates a new physical source root from the 69 published, immutable
inputs of the 2,379-function diagonal successor. It runs the original SOURCE
gate in that root and passes the newly produced report digest to the original
43-unit cold controller. The desktop SOURCE report is not used as a substitute
for a report belonging to the new files.

The recovered, fixed HIA module compiler and image16 linker retain their exact
whole-file identities. The archive recovery entry verifies all 6,186 original
members before the two tools are copied into the new task root. There are 43
fresh object compilations and one link, with no object reuse. The controller
keeps the 16-parameter, 3-result, 16 MiB image and 32 MiB link limits and reads
all 135 artifacts. The resulting native image must be byte-identical to the
observed desktop build: 9,023,488 bytes, SHA-256
`5358740accc60463131bb624da41ea75785551cf2e3547aa47bb452585586e81`.

The CI package lock binds the exact controller, documentation, all 69 task
inputs, the unchanged recovery sources, the process supervisor and evidence
archiver. Checkout inputs and new task inputs are checked again after the run,
including their physical identities. Each stage retains its original command,
stdout, stderr and terminal receipt. The workflow uploads full and compact
archives and records the actual artifact IDs and digests before its final gate.

`run.py --source-only` is a local preflight for the same materialization and
SOURCE stages. Its distinct `PASS_DIAGONAL_CI_SOURCE_ONLY` result cannot satisfy
the workflow's final cold-build gate. The workflow never supplies that option.

This entry qualifies reproducible SOURCE and compilation only. Runtime tensor
execution, the finite diagonal cases, PyTorch comparisons, automatic
differentiation and complete PyTorch operator contracts have separate gates.
The default 800-function/15-unit runtime and complete-contract counters remain
unchanged by this entry.
