# Native StepLR and finite signed SGD learning rates

This isolated candidate adds `heptatorch.optim.lr_scheduler.StepLR` and `LRScheduler`. LR multiplication, closed-form coefficient evaluation, signed epoch progression, and step-count progression use the HIA 61131/version-2 path. Python retains object compatibility, scalar validation, warnings, state dictionaries, and transport. It does not calculate learning-rate updates.

The client becomes a real `optim` package: `optim.py` moves to `optim/__init__.py` with four required relative-import edits, and `optim/lr_scheduler.py` is added. The thirteen other client files and the complete Adam, AdamW, RMSprop, and Adagrad class bodies are unchanged. SGD preserves `initial_lr`, integer scalar metadata, and the observed distinction between a negative constructor default and negative LR supplied through an existing/explicit parameter group.

The HIA signed-LR increment changes only the configuration-predicate argument in `r56_sgd_shared_call_9_v1`: modes 4 and 5 validate the magnitude of a finite signed LR, while the original signed payload reaches the numeric update. Mode 2, mode 3, nonfinite-LR admission, and other option checks retain their old behavior. No global floating-point or Owner predicate is widened.

## Actual results

- Source session 96912: complete 113 members, all 64 units, all original ABI and 14 limits passed. Runtime 6ced6faa98b2aaf71129ecaf67e1fb6a8e19bd25b287506ceb98d1422de4d1a0 has 4,648 functions, 45,165 blocks and 214,050 instructions.
- Native session 54214: 64 fresh compilations plus one link passed with the independently validated disp8 producer, under the original 600-second/120-second/4-GiB bounds. The new image is 16,310,272 bytes, SHA256 62902a6941d1d12feccc06e1c9b6d856a425f956eef6ff00c1253b9aba4e41d5.
- MACHINE session 46259: all 64 objects and complete linked machine proof passed, including 27,388 imported calls and a 471,744-byte required stack.
- Native public session 60570: all 6 cases and 47 stages matched the independently frozen Torch session 9140, including 1,071 complete frames, 63 scheduler commands, 16 SGD updates and 47 successful public Owner audits. Actual outer child CPU was 7.275742 seconds and wall time 8.136673 seconds. Both streams reached observed EOF; exit and cleanup succeeded.

The fixed cases cover negative gamma, signed current learning rates, integer scalar return types, negative explicit epochs, zero-gamma exceptions, empty groups, checkpoint save/load, and exception ordering. The original 55169 reference failure, 97918 VM discrepancy, and 7445 compiler rejection remain historical failures. None was relabeled or replayed.

## Complete artifacts and reconstruction

`V6_NATIVE_CLIENT_APPLICATION_DELIVERY.json` pins every installable payload. The fourteen `v6-core-capsule-v1/parts` files reconstruct the exact 1,721,856-byte ZIP with 115 complete original files, including the full source inverse, complete MACHINE proof, all six application protocol traces and terminal files, and the exact client. Every member was checked through CRC, SHA256, Git identity, raw DEFLATE EOF and byte equality with its original. The complete native object/image bodies are still outside this core capsule and are recorded as pending additional custody; their exact identities are already bound by the original build and machine proofs.

To rebuild the source from the fixed complete e157 package, use `RESTORE_STEPLR113_PORTABLE.v4.py --package <e157113> --entry <e157ENTRY> --patch source-v6/patch/PATCH.json --constructor CONSTRUCT_STEPLR113.v6.py --common <fixed CONSTRUCT_COMPLETE113.v2.py> --output <new-directory> --control-report <new-external-report>`. The portable adapter was syntax checked; its unchanged underlying constructor actually passed as 96912. The exact compact-profile and builder change is preserved separately in `compact-native-v3/COMPLETE_COMPILER_AND_CONTROL_RELATION.json`.

## Limits of these results

This is a finite public cohort, not full PyTorch qualification. Arbitrary-size Python integer LR results, Tensor-valued LRs, fractional epochs, and general float-gamma closed-form `pow` bit equivalence remain open. Local resource observations do not grant aggregate cgroup, full SOURCE, or whole-Owner qualification. No malformed wire or damaged Owner execution was used. All old failure identities and all original limits remain unchanged.
