# Ordered eight-byte zero tests in to_view_sync_requires

This delivery contains actual HIA, full source/model evidence, and bounded
native observations. Only to_view_sync_requires in scan3920v1_25 changes in the
canonical4470-function core. Its canonical body is2793 bytes, the preceding
descriptor cache body3684 bytes, and this body8064 bytes, SHA256
94ab20e781827fc7f50fc5636f15d73a033134764c0b3489e9a5e54321eec2d0.
The reusable candidate/to_view_sync_requires.hepta is Git blob
5a0b68ad359e315f409dc4e1d16edc69e6dcb8ce.

## Actual implementation

The existing cache still visits every descriptor. Stable header/page/address
values are retained only while no write is reachable. New pages and every
original mutation/refusal suffix return to the original entry path, discarding
cached values. There is no new allocation,private Owner state,or HIA helper.
The complete original suffix beginning at block b6 remains byte-identical.

Words at descriptor offsets304 and664 are used only by comparisons with zero.
Each local getw call is replaced by one original object_address call and all
eight original byte loads in order. OR-folding those bytes is zero exactly
when the original little-endian64-bit word is zero. No early exit is introduced
after a nonzero byte; first traps and every partial read/write prefix remain.
The removed checked shifts were by0 through56 and could not trap. The provider
already imports object_address; every other HIA body and all ABIs are unchanged.

Standalone source totals are4470 functions,44443 blocks,and210503 instructions.
The110-file source relation changes3 members and preserves107 complete files.
Whole aggregate/provider/manifest inverses and all205 original closure bodies
are retained. Native observations separately use the original local v10 Owner
implementation, compiling1 provider and reusing63 exactly pinned objects.

## Complete source model

All original137 cases retain exact inputs,outputs,and canonical events,calls,
instruction counts,and traps, checked against the included prior-model proof.
The142 additions cover all64 bits of both words and all seven partial extents
after an initial nonzero byte in each word. Those142 cases preserve every
cache-predecessor memory event exactly. All279 cases preserve whole outputs,
ordered stores,first traps,and canonical ordered read subsequences.

The model observes58 first traps,152 writing cases,1785 modular pointer
identities,and9 rejected actual HIA mutants. Entire mutant source is retained,
including high-byte omission,load reordering,and omitted final load controls.
The recovered model passed in42.930248220 seconds under unchanged60 CPU seconds,
90 wall seconds,and1GiB address space. Gzip proof:2,061,767 bytes,SHA256
3e9d8b14d1556b93e039d076cc52d486959d651014098c26dab8248089e72058.
Decoded proof:5,168,344 bytes,SHA256
20314f37888624b0f9a58480309de53f6cdb29a21bfab9536faf3ff22d076bc3.
Both complete identities reproduce the first actual attempt.

| Retained fixture | Canonical instructions | Candidate instructions | Canonical dptr calls | Candidate dptr calls | Canonical getw calls | Candidate getw calls |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| actual-highwater-128 | 71,261 | 28,335 | 128 | 1 | 389 | 2 |
| actual-highwater-1024 | 561,373 | 220,247 | 1,024 | 5 | 3,077 | 10 |
| actual-highwater-2048 | 1,121,501 | 439,423 | 2,048 | 9 | 6,149 | 18 |

These are source-model counts on exact fixtures, not full3043 runtime
projections. The2048 fixture still calls object_address2070 times and so_uget
2052 times, retaining observable descriptor-count scaling.

## Actual native result

Both actual builds produce the same16,777,216-byte image,SHA256
9f20abbea14c4b73b6aa56362783f3d57f997b953c53529107d7a0a41dc8d020.
It has zero headroom under the original16MiB cap. All14 source/object/link/
image/stack limits remain unchanged; complete64-object stack path is467,920
bytes. Both compiler/linker processes have exit0,complete EOF,and empty stderr.
Every combination with so_uget or capacity needs its own actual cap check.

The fixed diagnostic retains11812 original frames,384 original repeats,and24
original boundaries, totaling12220. All140 complete original Owner checkpoints
match. The recovered candidate has exit0,clean EOF,empty stderr,and no stdout
tail. Every raw stream and all140 actual Owner files are preserved.

The baseline150-file diagnostic is restored from its previously published12
transport files without another native execution. Original v9 artifact
18308435984 is239,660,211 bytes,SHA256
163486394f239d0fa426b62151428ed60fec9afaa5a2257af73a5ddd75865e9e.
The reader checks that full archive and all140 unfiltered original Owners.

| Separate observed execution | Wall seconds | Child user seconds | Child system seconds |
| --- | ---: | ---: | ---: |
| Prior completed v10 baseline | 39.640079339 | 14.883176 | 6.395276 |
| First zero-test candidate | 34.587483604 | 11.847279 | 5.505802 |
| Recovered second candidate | 30.774984183 | 10.379421 | 5.105411 |

These runs occurred at different times. All per-action samples are retained;
no controlled causal speedup or original3043 projection is claimed.

## Complete readback and recovery history

VERIFY_COMPLETE_ZERO_DELIVERY.py passed in6.384838545 seconds under its original
60 CPU/90 wall/1GiB bounds. It reads356 logical files,2,266,434 model events,
12220 full frames,140 whole Owners,and24 boundaries. It independently reruns
the64-source checker and reinspects all64 actual objects and full stack paths
without native or model execution. Report:248,551 bytes,SHA256
3f8da017c3219adcfefd23762afbf8952f2cda241630d2d5007ef14d625e6c7a.

An executor reset occurred after first model/build/diagnostic success was
collected but before large temporary originals were frozen. All first complete
reports,controllers,inputs,and observed-loss records survive in31 first-stage
files. Separate second attempts preserve first outcomes. The reader confirms
reproduced proof,image,64 objects,whole streams,140 Owner identities,and24
boundary observations. It does not claim the first temporary files had been
collected before their loss.

Shared-workspace ENOSPC interrupted one source capture. Its full1,867,776-byte
partial gzip and exact failure record remain inside the source stage. Only the
capture destination changed. Later complete stages were captured,checked,and
frozen as exact UTF8/base64 Git parts. Redundant durable gzip copies were
released only after every corresponding complete Git readback; releases are
recorded. Full source/controller inverses and actual stdout/stderr are kept.

This delivery grants no fresh65,original3043,or canonical-adoption result. The
original3043 population and all original numerical budgets remain unchanged.
