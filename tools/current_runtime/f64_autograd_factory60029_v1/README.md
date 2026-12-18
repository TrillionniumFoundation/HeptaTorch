# Explicit F64 autograd factory 60029

Status: **source-only candidate**. The parent is the complete 3478-function
e891 image (11,523,263 bytes,
`e8910472b0e8d32a9881ddd00184fcbb93196810ffcd6bb592bcb814c4c8a921`).
This producer creates 3485 functions, 11,574,785 bytes,
`97bb8f85f8a969287740d79619f76ae28a9ddccd8d38ecb53111063a59b5585c`.
It does not select a default profile or transfer any numerical qualification.

## Protocol and preserved behavior

The shared legacy parser again rejects opcode 97 / dtype 4 / requires_grad 1.
Its existing rank/flag validation, no-grad F64 handling, Half/BF16 guards,
descriptor construction and all later code remain intact. Exactly the three
F64 exception instructions are removed and their one boolean use is reconnected.

Opcode 60029 is the explicit F64 autograd factory. Its record and payload layout
are the existing factory layout; the route word and successful response echo are
60029. It accepts the F64/requires_grad=1 domain, subject to all original metadata,
payload, allocation, state and publication guards. Other dtype/flag combinations
are rejected by the preserved wrapper/parser checks. Error-code distinctions of
those original checks are retained.

The six-argument outer command passes the actual state as the seventh-argument
typed handler's auxiliary buffer. Both intervening typed wrappers, the entire
original factory handler, and the entire typed-from-wire wrapper are preserved
as separately named bodies. The complete source relation proves that the selected
factory path never consumes the auxiliary argument. It retains ordered calls,
arguments, error responses, publication and finish behavior, with only the
declared route/echo normalization.

The complete old command is retained as an alias for every other opcode.
3476 of the parent's 3478 complete function bodies remain byte-identical.
The two changed bodies are `command` and
`scalar_previous_typed_from_wire`; seven complete bodies are added.
Both the aggregate inverse and original function/top-level order are checked.

## Source validation actually executed

The new, independent v3 Python-only execution passed all five stages:

- All original dense parser, SSA, call arity/DAG and SSA-slot gates over all 3485 functions.
- Three canonical writer families / four entire Python source inverses.
- 42 complete unsigned-64-bit dtype/rank/requires partitions and 192 complete
  coupled factory paths, zero discarded leaves; 11 direct semantic mutants rejected.
- 264 complete packet vectors and eight direct writer mutants rejected.
- All 256 low family bytes on the complete old 60029 dispatch chain, with the
  actual mask proving all higher bits irrelevant on that path; eight complete
  error-state/resolver partitions and seven direct semantic mutants rejected.

The old opcode proof consumes the transitive read-only getter closure even though
its historical effect annotations include write. It does not assume annotations
prove purity. Refusal-packet statements are conditioned on normal primitive
returns; malformed-buffer traps are not treated as acceptance or invented
response packets.

The factory relation deliberately overapproximates opaque read/call returns and
explores both sides of every unresolved comparison. It does not interpret tensor
arithmetic, claim allocator success, or substitute for actual native tests.

An independent whole-source review is in
`reports/f64_autograd_factory60029_v1/independent-review.json`.
That review is explicitly limited to the producer and seven exact parent bodies.

## Entry points

```text
python3 -I -S -B source.py --parent E891_AGGREGATE --output NEW_SOURCE_DIRECTORY
python3 -I -S -B fixture_routes.py --basis ORIGINAL_FLAT_WRITER_DIRECTORY --output NEW_FIXTURE_DIRECTORY
python3 -I -S -B source_relations.py --producer source.py --parent E891_AGGREGATE --candidate NEW_AGGREGATE --output NEW_RELATIONS_DIRECTORY
python3 -I -S -B fixture_controls.py --producer fixture_routes.py --basis ORIGINAL_FLAT_WRITER_DIRECTORY --derived NEW_FIXTURE_DIRECTORY --output NEW_CONTROL_DIRECTORY
python3 -I -S -B dispatch_domain.py --producer source.py --relations source_relations.py --parent E891_AGGREGATE --output NEW_DISPATCH_DIRECTORY
```

`transform(parent_bytes)` returns the complete candidate and inverse proof.
`source_paths()` returns this producer and its four fixed original checkers.
The exact flat writer names and whole-file identities are in
`fixture_routes.SPECS`. Derived writer files are evidence outputs, not a claim
that a complete suite environment has already been assembled.

Only F64 requires-grad factory route words and matching response-echo checks
change in the four canonical sources. Original data, all numerical/ownership/
cleanup assertions and case populations are retained. The historical two-case
`legacy_probe` expected-failure diagnostic remains unchanged historical code;
it is not relabelled as a new acceptance run. 147→202 consumers remain unchanged.

## Custody and remaining work

The complete new v3 source execution is preserved as thirteen ordered binary
parts under `reports/f64_autograd_factory60029_v1/complete-source-v3/parts/`.
Concatenation yields a 6,431,528-byte XZ archive with SHA-256
`bb17f23f933a84c652094eaf09697e07b1e6c345bb63c5bd9d66484174201ae2`.
All 71 original members, their modes and hashes, the embedded manifest,
XZ CRC64/EOF, and unchanged input physical identities were actually read back.
The archive includes the full parent and candidate, complete original checkers,
all raw source-stage stdout/stderr/receipts, complete proofs and canonical
fixture originals/derivations. First-v2 full raw reports were lost in a RAM reset;
the v3 execution is a new identity and does not borrow those lost originals.

The fixed-tree consumer discovery read 14,408 files / 8,379 unique objects at
`0eed51343a919fdf15775ef25a3b4135dfda0519`. It found no 60029 Python AST
constant and retained all 553 occurrences of 97, including non-opcode constants.
Its 77 exact writer-alias paths and dynamic loader/caller inventory require
explicit per-consumer migration admission. This commit provides the canonical
four-source route migration; it does not silently alter historical frozen
copies or claim all suite loaders have been rewired.

No compiler, HIA/native execution or Torch reference ran in these source stages.
The native legacy refusal, the new AD route, all retained numerical populations,
and same-image conjunction remain required.
