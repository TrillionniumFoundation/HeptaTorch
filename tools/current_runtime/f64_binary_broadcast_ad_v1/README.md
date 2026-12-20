# Bounded real F64 binary operations and autograd

This packet implements the eleven real-F64 forward gaps observed in the frozen 32-case binary fixture. It adds broadcast-aware add, subtract, multiply and divide to the existing bounded F64 path and computes parent-shaped reverse-mode contributions. The candidate includes the preceding retained-gradient-layout fix unchanged.

The production change is exactly four complete function replacements and five new helpers. No Python binding, default image, acceptance flag, owner proof or historical qualification is changed here.

## Exact candidate

| Item | Frozen identity |
| --- | --- |
| Runtime source | 11,943,621 bytes; SHA256 108770d918418be66e5fc09314c664cba33ea80ee02ccd41b54c55c60e17ff3e |
| Source manifest | SHA256 1ebf06667138b66d7bdb66af983f90e1e999b4e3f1deddcb66aeb33431e87b37 |
| Native ELF | 13,864,960 bytes; SHA256 07fa83c5b60b717807390820a7675f86dd2047c1d66f1829648ca8ace8f06003 |
| Actual cold receipt | 47,771 bytes; SHA256 4f580321f539d301ee2bddf2ae46a324f890d99a608afbb3065071a785ca50dc |
| Parent runtime | SHA256 f65b71ebf815c7597bf733483febae06db71526a4d674e25ecbf478ce2e20903 |
| Parent native ELF | SHA256 3274a6f49c9a7ce08297bfba68de6831f93a8c2dd11decd352b2eb70ba1f25e2 |

The original H root is /var/tmp/HeptaTorch-numeric-f64-binary-v1 on the configured ai395 host. Candidate source is under candidate-v2/tools/current_runtime/source. Cold products are under cold-candidate-v2-v1/native. Restoring the archive creates new physical objects; it does not recreate producer identity.

## Change and domain

Changed functions: binary, f64binaryad_node_valid, f64binaryad_saved_check, f64binaryad_backward.

New helpers: f64binary_broadcast_operand_v1 (unit03), f64binary_broadcast_shape_v1 (unit02), f64binary_broadcast_vjp_v1, f64binary_broadcast_forward_v1 and f64binaryad_divide_tensor (the last three in unit18). Four units change: scan3920v1_02, scan3920v1_03, scan3920v1_18 and scan3920v1_19. All 27 other units and reproduced objects remain byte-identical. f64clonejoin_previous_backward and f64binaryad_retain are unchanged.

The admitted domain remains real F64 tensors, rank at most four and at most 256 elements, with ordinary eager leaves and admitted tracked views. Existing F32 and other fallback routes remain in place. Broadcast shape validation handles later zero axes correctly, including shape [257, 0], while rejecting nonempty products above the bound. Non-gradient parents contribute values without receiving gradient accumulation.

The reverse pass reduces each output contribution into its parent's logical shape. Shared-parent edges keep both contributions. The division right derivative follows the upstream operation order -grad * ((left / right) / right). Empty outputs, scalar seeds, transpose parents, shared parents, release ordering and repeated backward are covered by the new focused fixture.

Saved-value validation remains conditional on the operation and which operand requires gradients. Add/subtract do not manufacture saved values or a freed flag. Multiply saves the opposite operand when required. Divide saves the left operand when the right requires gradients and the right operand when either parent requires gradients. Required saved records use the existing validator; absent slots must remain zero. Existing stale status 6 and freed-saved status 5 remain meaningful. Parent node references and saved-value holds remain separate.

The existing F64 record route still calls f64inplacead_record and mixed_original_record. This packet does not insert the generic view_previous_record/binary_saved_bind route. Late or captured-view qualification is explicitly outside the new claim. The complete independent saved-value source review, including the correction concerning this distinction, is retained.

## Actual finite results

| Run | Numerical cases | Native parameter controls | Authoritative outcome |
| --- | ---: | ---: | --- |
| fe23 baseline, original fixture | 21 / 32 | 12 / 12 | exit 1; all eleven forward status-5 failures retained |
| f65 baseline, same fixture bytes | 21 / 32 | 12 / 12 | exit 1; same eleven failures retained |
| 07fa candidate, same fixture bytes | 32 / 32 | 12 / 12 | exit 0; 44 clean sessions, 1,240 frames |
| f65 baseline, focused lifecycle/broadcast fixture | 10 / 40 | — | exit 1; all thirty failures retained |
| 07fa candidate, same focused fixture bytes | 40 / 40 | — | exit 0; 40 sessions, 1,664 frames |
| Existing layout4 + mean41 + extra6 + regressions168 | 219 / 219 | — | all four child stages exit 0 |

The final candidate therefore passed 291 numerical cases and 12 native parameter controls in these distinct suites. The existing regression168 comprises release34, focused20, flatten46 and shape68. All original assertions were retained; only explicit image/output/path adapters selected the new image. All controller inputs were unchanged across their runs. Complete stdout, stderr, wire traces, session closes, reports and input identities are included.

The original binary fixture is 34,187 bytes / 70bc7258add51cb0cc63c256d396d665b00e663f8a6f6ceee56ee7494136da29. Its historical image field remains unchanged and the runner explicitly binds the actual image separately. The new 40-case fixture is 40,328 bytes / d022b276324ea7462bbca274987bd06eb6ae06c18880f9e4cba267b702998503. It uses independent Fraction-based value/Jacobian expectations.

ROOT independently owns the fixed-interpreter Torch32 observation and the integrated frontend replay. Those are separate evidence, not a new Torch execution in this packet. In that observation the 32 real numerical cases passed, but only 8 of the 12 parameter controls matched: four complex-other inputs were accepted and promoted by Torch while the native frontend rejects them. Those complex differences remain open. Do not label the 12 native controls as full Torch agreement.

## Actual construction and resource limits

One new cold build executed all 31 compiler processes and one linker process with the original builder, compiler, linker, inspector and all fourteen original limits. It reused no objects. The producer bound 37 complete inputs. The full runtime inverse, every complete unit inverse, all 32 tool streams, the whole 17,263,668-byte link request and every object were independently rechecked.

The observed source has 3,757 projected functions, 3,785 local definitions across all units and 3,768 global exports. External calls are 32,547 / 32,768. Unit03 has 8,172 / 8,192 instructions. The decoded maximum stack path is 361,760 bytes; including the original 4,096-byte reserve requires 365,856 bytes, within the original 8,388,608-byte stack. The sum of all decoded frames is 7,524,912 bytes and is not substituted for a path budget.

The final source/product verifier executed no native image or compiler and independently passed in 1.142082797 seconds. Its report contains the full per-unit accounting and physical observations. No second cold or strict producer pair was run for this candidate. source33, original35, default promotion and full-rewrite flags remain false.

## Retained unsuccessful preparation

The complete operator records preserve a source-inspection KeyError for the nonexistent guessed function f64clonejoin_previous_tensor_row_release, and a materializer-v1 local signature-check failure caused by Python str versus bytes types. The materializer failed before creating a candidate directory. Corrected checker v2 succeeded in a fresh output directory with identical proposed production bodies. Earlier unavailable-Primary observations and all actual baseline failures remain present. An aborted-before-dispatch tool call is not treated as an executed command.

## Recovery and review

Run the public reader from this namespace:

    python3 -I -B restore.py --verify-only --report /new/path/verify.json
    python3 -I -B restore.py --output /new/path/restored --report /new/path/restore.json

A full preserved XZ can instead be supplied with --compressed. On the original host, --compare-root /var/tmp/HeptaTorch-numeric-f64-binary-v1 verifies every member against the original bytes and mode without creating a second tree. The reader validates every encoded part, compressed byte, tar byte and complete member. It records copy identity separately.

After full restoration, independently recheck the source and products:

    python3 -I -S -B verify_source_products_v1.py --root /new/path/restored --report /new/path/products.json

This reconstructs the complete parent source and all units, uses the unchanged source checker and decoded-frame inspector, and verifies existing test receipts. It does not rerun numerical tests. To rerun the frozen matrix or focused fixture, use the restored tests/runner-v1/run_native_relocated_v1.py or tests/focused40-v1/run_focused.py with IMAGE, BYTES, SHA256 and a new output directory as positional arguments. New execution needs a suitable Linux x86-64 environment and receives new process/physical identity.

All contents are supplied for ordinary functional review. Existing source33 entry prerequisites, owner/source proofs, complex promotion and the broader original PyTorch contract remain separate unfinished work.
