# Float8 seed diagnostics: current 47-function candidate

The canonical original196 execution now passes **196/196**, including the four previously failing cases 2926–2929. It completed in **196.04982251598267 seconds**, exit 0, without timeout, under the unchanged 1,200-second / 4-GiB envelope. This commit includes the complete raw execution receipts and a root check of all 196 ordered terminal rows. The full observation and Owner/replay archive is being read separately; the matching-client run has started and has no result in this snapshot.

## Repair

The previous native correctly rejected an invalid backward seed with status 2. The selected clients omitted float8 output dtypes from physical-backward metadata diagnosis, exposing a generic NativeError instead of the established shape/complexity error. Each distinct `_tensor.py` has three precise edits: add `float8_output=False`, admit the existing four `_FLOAT8_DTYPES` only when requested, and enable that flag only in the status-2 diagnostic path. Shape, complex seed, incarnation, warning and later backward behavior remain governed by the original checks. Whole before/after files and exact forward/inverse reconstructions are retained for both clients.

## Complete physical candidate and fresh build

Static index `2a124c73802a32ce90922926358795ef58468190df19a9a2119375935408453b` binds the complete 82 HIA/support files and both distinct 14-file clients. Only the two selected `_tensor.py` members change from the preceding 110-file composition; all 82 source files and the remaining 26 client files are byte-identical. The physical source still contains 64 units, 4,461 aggregate functions, 44,269 blocks and 211,637 instructions, with all 14 original limits retained.

The original65 prefix passed in **1.553715614 seconds**. The complete fresh build passed in **18.9252257529879 seconds**, with all 64 compiler children and the linker executed and every product fully read. No object was reused. Image `3b17c3b2b83a19f4f30a42ac2ccae03da5ad9d5b7ba26eeddbf074553592ee72` is **16,769,024 bytes**, leaving **8,192 bytes** under the unchanged 16-MiB limit. Root compared every source/object/stderr product, the complete linker payload and image against the preceding native build; all 64 product identities are equal. The original 3,805-byte audit/build/readback tail is unchanged.

## Client and structure controls

Actual client controls passed 20 original four-case and matching semantic checks, 1,088 metadata/flag/rank controls, 72 negative controls and 32 fallback/status/priority controls. These execute the complete selected client methods against explicitly captured or derived metadata fixtures; they do not execute NativeSession or native kernels. The retained earlier fixture-extraction failure is superseded by the v4 adapter, which keeps the two-command low-rank batch and explicitly labels its derived view-mode input.

Complete110 structure checks passed in **7.079470050986856 seconds**. They retain all original guard inputs, complete SSA/declaration/CFG analysis, negative controls, 26,485 imported calls, 4,489 physical function instances and maximum SSA slot 2,046. The large structure proof is retained on the authorized `ai395` host at the path recorded in `proposal-v1/REPORT.json`: compressed **8,248,440 bytes / d7dd2787be0c52f9a6493ab8318fb0f0fc5704372fcbf285f61ec8f62201d866**, decoded **36,987,121 bytes / 72e99ad40857c33eade9ade0babc85fe1e180e43f57d203652c6ab2aa29a91d8**. That full proof is not embedded in this Git commit.

The ready original196 requests preserve the whole original controller, population, seven batches, fourteen capture/replay children, strict comparison and Owner/wire contract. Their only five changes are client root, source index, actual cold report, native path and output path. The earlier unbound request and publication ledger remain explicitly historical preparation records.

## Remaining gates

The matching original196 result, new-client original257 regressions, exact current-candidate complete SOURCE admission and full3043 execution remain separate pending gates. Previous numerical results from other images or clients are not inherited. The prior 192/196 failure remains published in `highcomplex196_forward9_combined47_canonical196_failure_r47_v1`. Global native declaration, derivative and subsystem completion remains **0/2590, 0/688 and 0/17**.
