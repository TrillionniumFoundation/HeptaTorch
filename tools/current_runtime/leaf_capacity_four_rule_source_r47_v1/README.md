# Exact four-rule capacity layer

This source-only layer follows the fixed complex-leaf candidate whose original source index is 38,317 bytes, SHA-256 a7b010ebc3507af3bf490c4d87c81f94ec44d28c7c1805897082e159a92f8b00. It preserves all 64 units, function ownership and ABI, imports and exports, the two complete 14-file clients, and every original resource limit. The compiler and linker are unchanged.

## Run

Run with assertions enabled and the isolated Python flags:

```text
python3 -I -S -B APPLY_SOURCE.py \
  --base-assembly /absolute/path/to/leaf/candidate \
  --base-index /absolute/path/to/leaf/STATIC_SOURCE_INDEX.json \
  --output /absolute/path/to/fresh-capacity-output
```

The base assembly must contain source82, client14, and canonical-client14. Every member is checked against the complete original parent index. Relocated paths are recorded explicitly; original index bytes and declared paths are preserved. A portable leaf assembly can be prepared with the separately published complex_leaf_grad_version_current_r47_v1/materialize.py using its exact generic parent. The supplied index is preserved as an actual input. Against the original PARENT_SOURCE_INDEX.json included here, only member paths and the explicit parent-index locator may differ: every other index field, every one of the 110 member byte counts and SHA-256 identities, and exact assembly membership must match.

The declared source stage has a 180-second wall budget and 2 GiB MemoryMax. The external execution supervisor must enforce and record those limits. This script does not claim to enforce a cgroup itself.

## Exact transformations

1. Within each block, reuse an earlier identical integer or boolean expression. The key includes opcode, actual operand and result types, operand order, and original attribute text. Floating operations, reference-valued selects/casts, checked operations, calls, and memory operations are excluded.
2. Remove unread scalar constant definitions.
3. Share complete, non-entry, integer-constant-return blocks. Every parameter must be unread; the full block must be alpha-equivalent. The first original block is retained, and only incoming target labels change.
4. Remove unread non-entry plain-scalar block parameters to a fixed point, projecting the same argument positions at every incoming edge. Buffer and reference parameters remain.

The independent verifier does not import the transformer. It checks complete before/after functions, ordered effects, terminator values, every incoming edge, exact literals, and the fixed rule order. Eight rejection controls cover calls, floating/reference selects, a 64-bit literal difference, used constants, unequal return blocks, wrong edge projection, and buffer parameter deletion.

## Outputs and qualification

Manifest paths are mapped relative to tools/current_runtime/source. The aggregate has 52,008 call instructions; the separately counted 25,222 external calls are measured by each unit's imports. Both complete ordered call sequences and all module ABIs remain equal. Byte-valued ABI proof records use explicit tuple/bytes type tags and ASCII encoding. Each complete emitted signature is reconstructed to its original bytes before serialization. The earlier serialization failure and complete control inverse remain preserved.

The output contains the candidate's complete 82 source files and 28 client files, the original builder's complete 64-unit and 14-limit source check, four separate compressed rule proofs with whole-function inverses, a complete 82+28 inverse, and the source index, report, and handoff.

Source verification does not establish a successful link, image size, tensor behavior, or regression qualification. A new original 64+1 cold build and the original 318/3043 and retained-cast checks remain separate requirements. The previously failed oversized image and its original records are not replaced.

The independent source stage completed successfully under the original 180-second / 2 GiB limits. It changed 1,190 functions across 59 owners, removed 4,117 instructions and 965 blocks, and produced 4,453 functions, 44,641 blocks, 210,852 instructions, 25,222 external calls and 64 units. All 28 client files and all original limits remain unchanged. This result includes no new cold build or native regression qualification.
