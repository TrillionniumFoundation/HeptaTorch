# Exact8b83 F64 rank64 MOV32 release: one original four-stage CI

This new workflow binds runtime/current8b83_mov32_f64_rank64_sgd_duplicates_release_v1. Only its new TRIGGER.v1.json path starts work; it retains a separate concurrency identity, cancel-in-progress:false and first-attempt-only guard. No schedule or workflow_dispatch is added. Successful old CI53174234280 is not rerun.

## Fixed release

| Role | Complete bytes | SHA256 |
|---|---:|---|
| Runtime |15869210|8b83e0a19c9142758dd3c590645e15e236c5a51871d4c4f2c91490d99e41e6fd|
| PROFILE |129472|6bcb9635dfc935c44239150c7507d83093bc7f72d0c28a94ad22ff33a8dd3b1b|
| Installed and expected fresh image |16445440|663807752024027e9f3cb9f08348e58b8fc5d70fdc2117415324e06ffb5b5057|
| Release MANIFEST |60512|26e80857568b587a48fe467bc383caae7706a6cc907b25ab48e938c0b626e6ac|
| Client optim.py |43041|c6e85cb582b6a213d66065d1e3dcc86cd5bdbc52a4368cf23f5b6bb160a949e0|

The complete130 members include113 source files and14 client files, with all47 ZIP parts fixed. Source population is4540 functions/44506 blocks/210363 instructions/64 units; imported calls26770. Independent release ledger6459bbf41a7f61559323289439cfe9b3f12b8617 retains the original build/install/2smoke/48 results; those observations do not replace this new CI.

## Original execution contract

All four original stages remain: complete source gate, four-process toolchain,64 compilers plus one link, and independent MACHINE64. The original computational blocks, full header checker and source82-to-executed builder relation are retained. That relation still requires both exact compiler/linker substitutions and whole forward/reverse equality.

Every stage retains4GiB aggregate memory and600 seconds; each native tool retains120 seconds. All14 source/image/object/stack limits remain. Service nice levels stay0/19/0/19. The final90CPU/120wall/2GiB reader checks all stages and compares the entire fresh image with the installed image.

The actual package already uses MOV32. REFERENCE_PREMOV32_PROFILE.json is explicitly an unexecuted reference: only toolchain.compiler and builder.sha256 are projected to fixed predecessor values. It is never a historical F64 run or a second installed package. The real installed/prepared package is always the exact6bcb9635 profile. No qualification is inherited from this reference.

## Whole input custody and actual local checks

CONTROL_INPUTS.json contains88 execution inputs. All58 existing dependency bodies were read wholly from Git, including binary bootstrap through canonical base64. All30 new control bodies were reconstructed in cloud and individually matched the complete pins consumed by the actual local preflight, then created and wholly read from Git. The11695-byte workflow also matched its observed full pin. Only deterministic code/data relationships were reconstructed, never missing actual run reports.

Before executor disconnection, the original preflight exited0 and rejected26 metadata,6 real double-binding and9 image-equality mutants. Complete88 local Git inputs and checkout passed. Complete130 install and original113/64 source admission exited0 with11.121591 child CPU/12.81821678 wall under120CPU/180wall/2GiB. Nested installer retained60CPU/90wall/512MiB. Complete block/header review exited0 under its original read-only budget. No native/compiler/HIA model or formal service was launched.

ACTUAL_EXECUTOR_OBSERVATIONS.json preserves returned commands and actual terminal observations. LOCAL_ORIGINAL_REPORTS_PENDING.json lists extra raw local outputs whose transport was blocked after those processes finished. Three principal REPORT pins were observed; the block-review REPORT pin was unread and remains null. These files are not CI execution prerequisites. Their missing bodies are neither reconstructed nor called archived. The new workflow must produce its own complete original outputs.

The unexecuted first deriver and two exact filename corrections are retained. A materializer source derivation rejected an overlapping edit before writing/executing a controller; that failure and corrected full inverse are preserved.

Root alone writes main and triggers this new workflow. No workflow has been dispatched by this agent. Runtime qualification remains false, full SOURCE remains null, full PyTorch completion remains false and original source job11116 remains UNKNOWN.
