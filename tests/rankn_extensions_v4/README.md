# Exact 2506 native execution records

The complete nine-stage CLI build produced source
`e7add973f53e3cf93e7b51efba174c60a0bed41a6d2a50c48e24c9df27e39a14`
and executable
`cbb95a8f4bf109bcaf8c361e8f4c206730ef0847500a2df29bc4f7e78f1a44d1`.
All 45 units were freshly compiled. Its build and full input readback are in
[the v4 builder package](../../tools/current_runtime/rankn_extensions_v4/README.md).

## Complete original arithmetic suites

The original producers, numerical comparisons, physical observers and allocation
controls ran unchanged on the actual CLI-built executable. The original combined
result checker then read all three reports and both complete physical build
products. Its exact output is [same-image-three-v1.json](same-image-three-v1.json).
Full producer reports remain in `results/`; the process record contains complete
stdout/stderr hashes and exit statuses.

| Suite | Cases | Main comparisons and controls |
| --- | ---: | --- |
| Rounding | 322 plus 12 retained views | 2,004 unary calls, 134,256 elements, 78 refusals, six actual allocation failures and 12 smaller-request recoveries |
| Mixed-dtype joins | 658 | 591 successes, 67 expected errors, 37 controls, six lifetime cases and six allocation failures with recovery |
| Legacy F64 | 92 | 368 calls, 68,960 elements, 12 controls and 92 stale-handle refusals |

The original pinned actual Torch references were reused under their recorded
identities. These three producers execute HIA; they do not regenerate those
reference observations. Exact F64 NaN-bit behavior belongs to this recorded
reference dispatch profile. The separately qualified compatible-preserve profile
has its own source and executable records.

## Other exact-image gates

The [clone/cross-entry package](../rankn_clone_composed_v1/README.md) records the
complete clone gate and 22 cross-entry scenarios on the same source/ELF, from
its separately recorded fresh build. The
[layout successor](../rankn_layout_protocol_successor_v1/README.md) currently
records its eight-case diagnostic, three lifetime controls and complete raw
replay; its full 1,692-case run has a separate result when completed.

The original 3,292 graph cases, Current35 training and the remaining extension
suites require their own actual final-image records. These finite gates do not
measure full upstream PyTorch API coverage.
