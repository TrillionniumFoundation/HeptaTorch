# Genuine multidimensional Mean and owned graph nodes: static replay

This independent package records the genuine Mean implementation, the conditional Python Node ownership repair, and the function-wide SSA alpha repair. It starts from the frozen 4,403-function gradient proposal and reconstructs the isolated 4,408-function result. It does not replace a running source tree.

## Run the declared offline command

```sh
python3 -I -B -S replay_local_static.py --output OUTPUT_DIRECTORY
```

Use Python 3.11 or later and a new output directory outside this package. The command uses only the standard library. It reconstructs all 82 source files and 14 client files in memory, replays the original transforms and typed effect verifiers, and checks complete forward and inverse maps for four parents. It does not invoke a compiler, linker, native runtime, Torch, a source admission, or a GC test.

The baseline runtime and source framing preserve full source text without duplicating every unchanged unit. Relative to the gradient parent, the genuine Mean delta changes four owner units: 15, 17, 27 and f32_f64_fill_joint_partition_r40_v1_extra_1. The isolated compiler records below cover owner15 and owner27 only; the two existing F32 dispatch/frame edits have static evidence and no separate recorded object compile here. The four-parent inverse includes the lifetime-v4, genuine-Mean-v1, gradient-v2, and actual original-4402 parents. The original 14 limits, all old ABIs and owners, imports, exports and the module graph are checked. Owner15 and owner22 each have exactly 256 signatures; owner27 has 241.

## Recorded compiler outcomes

The fixed compiler is identified by its full original SHA256 in the measurement records. The package includes four original relocatable objects compressed as data, the complete controller/request/launch inverses, both full successful process streams, and the original failed owner15 compile. The local runner measures the recorded ELF sections and symbols again; it does not recompile.

| Owner | Before text | After text | Text delta | Before object | After object | Object delta | Relocations |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 15 | 562753 | 575312 | +12559 | 682848 | 695856 | +13008 | 705 to 724 |
| 27 | 759336 | 836462 | +77126 | 873312 | 955320 | +82008 | 882 to 958 |

These are isolated object measurements for functional additions. They are not a linked-image result and are not added to separate capacity measurements. The original owner15 after compile exited 2 and emitted no ELF. The frozen repair changes only 45 repeated SSA definitions across four functions; it preserves physical block order, entry placement, operations and all client bytes.

## Scope and remaining qualifications

The new arithmetic and owned graph entry apply to ordinary F32 tensors of rank 0 through 4, with numel at most 262144 and every extent at most 262144. The genuine operation is kind63324; kind63325 is a private graph lease. The forward preserves a single reduction and a single F32 division. Backward retains the original sum expansion after dividing the incoming gradient once.

The Python Node cache preserves wrappers conditionally on observed native ownership, with weak session references and explicit release/close/abort paths. The complete static effects and finite ownership review are recorded; global cycle collection, numerical gradients, native graph behavior and upstream GC tests are not qualified by this package. Unknown parent arities remain explicitly unsupported for next_functions. Existing MeanBackward0 nodes do not gain the new kind63324 saved metadata.

The original failed implementation and lifetime attempts are preserved. Their statuses are not converted to successes. Source, complete cold65, linked-image, Torch, native, numerical, Saved/version and GC qualifications remain separate and unclaimed.

## Evidence identities

HIA, transforms, verifiers, parsers, typed effects, client code and recorded ELF bytes are retained exactly. Public historical metadata uses explicit aliases for private workspace, host, process and invocation identities. Original raw durable files remain archived separately without JSON reserialization; the private inverse index can restore all public metadata. Public control endpoint offsets are explicitly reencoded after projection, while original micro-splice offsets remain historical records.

LOCK.json pins all payload members. FILES.json lists the payload excluding itself and LOCK.json. SOURCE_INDEX.json identifies every source/client member and each stage. The declared CLI writes a single REPORT.json to its requested output directory.
