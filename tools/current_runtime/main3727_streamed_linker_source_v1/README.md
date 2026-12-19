# Fixed main3727: complete 64-module source preparation

This directory contains the complete, independently emitted module set for the fixed current main3727 source. It is a source preparation, with native qualification still on hold.

## Exact inputs and scope

The aggregate is 11,992,049 bytes with SHA-256 98d165ad55f57230f8c56617aca23fde128e73682375fbddfc945ba818d36836, published at 2a8d400f76156e0bb9035dd3ad5f6bef1388740f. Its four complete parts remain under reports/main3722_retained_compat_v1/whole-source-v1/. Every one of its 3,727 function bodies and ABIs is preserved.

The mapping is the complete 12-improvement result published at 8b4827b5f0799dc8d4d0a6639d2958d242803f94. All twelve forward transformations and both full mapping inverses were rechecked. The source facts are the original complete normal3727 facts from 9135c4f84cb4b1cc4dba31a4223a0b06eac41556. No main3722 mapping, function deletion, local clone, source rewrite or optimizer rerun is used.

The two support modules retain their complete original bytes: rng03 (23,515 bytes, SHA-256 7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865) and the main source's original 19-import Owner (19,708 bytes, SHA-256 eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e).

## Actual source result

The unchanged hosted emitter and strict parser generated and reparsed all 62 core modules plus the two support modules. Every complete module was saved as an immutable blob and read back byte-for-byte. The result has 3,755 module-local definitions, 3,738 unique global exports, 4,298 complete import declarations and an acyclic module dependency graph.

The largest emitted source is 294,894 bytes. The largest signature, block and instruction populations are 243, 1,000 and 3,600 respectively. All original packing thresholds (65 functions, 3,600 instructions, 1,000 blocks) and actual compiler limits (1 MiB source/object, 256 signatures, 2,560 blocks, 8,192 instructions, 256 blocks per function, 16 parameters, 3 results, 64 objects) remain unchanged.

The fresh complete emitted source census is 41,525 calls, including 34,942 cross-module calls. The original application's prediction predicate, external_calls < 32768, remains false and is explicitly recorded. Source call counts are not received ELF relocation counts. The streamed linker is a separate profile, and its actual native identity must be bound only after the complete actual native gate is received.

## Portable reproduction

partition.py retains the complete original frozen-partition algorithm and checks, with sixteen explicit source edits and full global/coordinate inverses. It reads complete-plan.json, regenerates every whole module, reparses every full ABI and body order, checks the whole manifest and all original limits, and then calls the unchanged build_portable.check_sources.

build_portable.py is the full original 18,770-byte ordinary-Owner builder, SHA-256 6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead. The new source admission uses its --check-only path. Native input32/image16 binding belongs to the separate candidate controller.

The CLI is:

    python3 -I -S -B partition.py --runtime /absolute/path/to/complete-current3727.hepta --rng units/rng03.hepta --owners units/owners.hepta --name main-normal-retained3727-complete-v1 --prefix main_normal_retained3727_v1 --output /absolute/path/to/new-output

## Evidence boundary

The hosted complete emission/reparse and complete immutable module readbacks have executed. The new Python partition and source-admission processes, native compiler/linker, application and Torch have not executed in this preparation.

The historical optimizer shared its initial metrics array with subsequent in-place updates. Its original initial_summary.metrics therefore contains final metrics for affected groups. The original record and first preparation-reader failure are retained. A separate source-bound observation recomputes the complete initial metrics, preserves the original serialized record, and verifies the final complete assignment/metrics and every forward/inverse stage. This does not change any mapping or module.

Native compilation must still establish real object sizes, complete process EOF and return codes, full native stack analysis, actual relocation handling and equality of the two separately produced complete images. No existing image qualification is transferred.
