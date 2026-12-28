# Strict high-rank half leaf dispatch

The original public rank-N clients reject tracked F16/BF16 tensors before a
native request. Removing those two guards alone was tested against the exact
`4966179e` image: both clients passed only the four rank-1 controls and failed all
twelve rank-5/6/64 constructors. The failure moved from Python `TypeError` to
native status 7. The outer `leaf_requires_grad` dispatcher selects its high-rank
route only for F32/F64.

This package changes that HIA dispatcher and the two client guards together.
The new branch selects only rank greater than four and dtype 5/6, checks the
requested boolean and calls the existing complete
`u1524_rankn_leaf_state_valid(state, node, current_requires)` validator before
updating the requires-grad field. The validator still checks external geometry,
storage, version identity, own-root ownership and the absence of history or
gradient bindings. Existing low-rank, F32/F64 and complex branches are preserved.

`PATCH_SPEC.json` contains the complete old/new function and one existing
validator import. The delta is one function, four blocks and sixteen
instructions. Its parent function is unchanged by the separate 272-function
alpha capacity transform, so the patch also applies to that composed successor.

```sh
python3 -I -S -B SOURCE.py --base-assembly BASE --base-index INDEX --output FRESH
```

The materializer verifies all 110 parent members, the fixed original builder,
the exact function and client preimages, the original 64-unit source checks and
14 limits, native SSA capacity, complete declaration uniqueness, all unchanged
functions and the full source82/client28 inverse. It rereads every input and
output. Source checks do not execute the compiler or native runtime and do not
transfer a historical native result or full PyTorch qualification.

Native checks use the independent 16-case constructor/no-grad-copy probe in
`../highrank_half_entry_r47_v1/probe_native.py`, separately on both clients.
This population is not the frozen original highrank196. Tracked casts, views,
backward seeds, saved versions and gradient accumulation need their own native
evidence.

## Actual constructor diagnosis

The first candidate passed the source gate and a fresh 64-unit compile plus
link. Its image SHA-256 is
`af70c0c8964a79cbb3c8db6c533614e5cf7db646c439352a7ce0b8d165e7f354`.
Both client probes still passed 4/16 cases. Opcode 90 succeeds, but the following
opcode 96 physical metadata query rejects the new high-rank leaf with status 9.
This package alone is **not qualified public constructor support**.

`CONSTRUCTOR_DIAGNOSTICS.json` indexes all 582 report and transport files from
the six actual before/after/leaf-dispatch probes. Their complete bytes are in
`CONSTRUCTOR_DIAGNOSTICS.zlib.b64`. Expected outcomes do not replace these actual
native failures.

The subsequently published `highrank_half_r50` package supplies the strict
descriptor fallback and uses the existing opcode 202 constructor. For a
candidate containing that integration, `SOURCE.py --native-only` preserves all
28 client files and applies only the opcode 90 flag transition.

## Actual native flag transition and fill qualification

The combination with the r50 constructor/descriptor integration and the two
separately implemented F32/F64 cast functions was cold-built with the original
64 compiler units, one linker invocation and all 14 original limits. Its actual
image SHA-256 is
`95a3fb31175d93247df4e269fdf620d75f56835ab8e5ccef09ce62d29a5b24a9`.
No compiler objects were reused. The source contains 4,455 functions, 44,250
blocks and 210,692 instructions.

Both public clients passed all 12 independent native cases: F16/BF16, rank
5/6/64, and dense/empty tensors. Each case checks constructor metadata and raw
bytes, `requires_grad_(False)` and `requires_grad_(True)` preserving identity,
an atomic rejection of a tracked leaf fill, `no_grad` fill to exactly 3.0 with
one version increment, an exact F32 no-grad copy, and clean release/audit/close.
The same flag probes before this source change failed all 24 cases at
`requires_grad_(False)` with native status 7. The separate pre-change fill
probes already passed 24/24; no fill HIA change was needed.

`PUBLIC_LEAF_EVIDENCE.json` indexes the complete source receipt, cold-build
receipt and all six native probe directories, including raw request/response
frames. Their full bytes are preserved in `PUBLIC_LEAF_EVIDENCE.zlib.b64`.
Run `python3 -I -S -B verify_public_leaf_evidence.py` to verify every archived
file and the before/after result assertions without executing a historical
runtime. `probe_public_leaf.py` performs a new native replay against an explicit
image and either client. This is qualification of these independent public
leaf transition/fill cases; it is not an original-highrank196 or full-PyTorch
completion claim.
