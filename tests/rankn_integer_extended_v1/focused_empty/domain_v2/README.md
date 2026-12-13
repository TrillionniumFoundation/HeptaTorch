# Explicit complete1646 huge-empty constructor domain

This separately named gate checks the constructor contract of complete1646.
The [historical1396 failure](../../reports/focused1396-failure/native.json)
remains FAIL and all preceding frozen files remain byte-identical.

Cases A–E preserve the original 1396 arithmetic, metadata, lifetime, rollback
and ownership checks. Case F uses the same fixed actual Torch reference:
shape [262144,262144,262144,262144,0] fails construction before its trailing
zero because the ordered signed64 prefix product overflows. The native
constructor must return status 2, publish no result and preserve every committed
Owner byte. No output arithmetic is issued after failed construction.

## Actual result

- 92 native frames and complete independent replay pass.
- 12 original Torch-matching arithmetic results and 3 paired operation errors.
- One matching constructor rejection; 699,024 committed Owner bytes unchanged.
- All 12 output owners reclaimed; no live Tensor or geometry owners after F.
- All 153 archived Owners decoded and 362 physical Tensor observations verified.

[qualification.json](reports/qualification.json) binds the actual source, ELF,
complete build, original captured reference, exact source transformations and
authoritative process completion. Native execution and replay use the complete
1646 source ea0df12e3cbebaaa08dd2ab016f2ee8d99cac01664e6538a466547f47ef3e4bc
and ELF a0ee517eae37f1c896462472d37ddb1b4e4a7f9c9133ef3b364c48f4c72c94f9.

The original numerical/helper/class bodies remain unchanged. All domain changes
are explicit entry-point substitutions with a whole-source byte inverse.
The independent reader decodes the exact failed constructor, derives the prefix
overflow from its requested shape, checks the original reference error, and
compares complete before/after Owner bytes and pointers.

Run run.py with Python -I -S -B, --profile float_half_complete1646,
--mode native or replay, --binary, --build-report, --reference and fresh --output.
Replay also takes --execution pointing to the exact successful native directory.

This is a new 92-frame successor-domain regression. It is not a successful
execution of the old 111-frame 1396 population and changes no historical verdict.
