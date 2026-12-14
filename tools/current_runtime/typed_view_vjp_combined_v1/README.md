# Unified live typed-view VJP216 candidate

Status: the complete actual source composition and all whole-source inverses have
passed with corrected215 source `59eba191ed693a64bb306f6d5376d237dc72fe231419f2ce8462110eb662ffff`.
The combined image has2019 functions,6327497 source bytes and SHA256
`0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6`.
Every non-dispatch body from all three child images is unchanged; all1987
non-dispatch common1988 bodies remain identical. The204-function handler closure
has no new external symbols, and the14-function geometry-reader closure consists
only of loads and scalar operations.

Cold build and native216 qualification are pending. All three exact child source
and full build-reader identities are now fixed. The runtime reader still rejects
an absent final combined ELF identity. Source composition does not inherit the
children's numerical qualifications.

The new package consumes the exact common1988 source and three complete child
sources213/214/215. It keeps every child non-dispatch function byte-identical,
keeps each whole child dispatcher with only its declaration renamed, and proves
a full-byte inverse back to each complete child source and the common parent.
Old212/213/214/215 entry points remain separate and retain their original bodies.

The216 tensor first checks complete live AD state, strict original private seed
validity, dtype/rank/count/shape and available base/seed bounds. Its common
admission is an explicitly invertible transformation of the complete214
admission: the original live AD and seed header prefix stays unchanged, while
only the geometry-specific tail is replaced.

After common validation, it reads geometry to select a single existing complete
child tensor:

| Geometry, checked in this order | Tensor |
| --- | --- |
| Noncontiguous base |213 |
| Empty view on contiguous base |214 |
| Nonoverlapping view on contiguous base |214 |
| Exactly one varying zero-stride axis of extent2 |215 |
| Remaining overlap |213 |

The selected child still executes its full admission. There is no speculative
failed-child retry, error-status reset, or temporary input AD mutation. Existing
Storage, Version and GC routes are preserved. The original private seed lookup
and complete wire command are inherited with a full inverse.

The intended fresh original24 qualification is22 numeric outputs and2 actual
seed-shape errors, adding indices6/7/8/9/10/18/19/20/21/22 without changing any
original recipe bytes or labels. This intention is not a PASS result.

216 remains explicit VJP export. Automatic tape backward, multiple-edge gradient
accumulation and full PyTorch coverage are not implemented by this combination.
