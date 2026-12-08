# Half/BF16 view owner audit: bounded native repair

The first repair admitted legitimate Half and BF16 roots and views. Its unchanged 140-case native matrix then exposed four real audit misacceptances: odd byte offsets and nonempty spans outside actual Storage were accepted with status 0 where the control required status 9. Both dtype families were affected. The complete original failure is retained.

The geometry_v2 directory changes only half_dtype_audit, adds two-byte alignment and overflow-safe reachable-span checks against actual Storage, and preserves the original AD prohibitions, true-root, incarnation, version, strong-count and flag checks. Legal empty offsets, zero strides, overlaps and singleton large strides remain allowed. Its producer verifies the exact whole-source inverse and every other function body.

The unchanged 140-case matrix passed on source 2e21500c523f148b44376a054204246686ccc2b90bc7b9494bd68fbdb7c7c8be, ELF 4c81b6962de1b70e710be3baa00316bcb19338fbc4e8067def3ecad9d2781939: 40 independently observed legal Torch cases, 96 corruption controls, four rollback controls, 5,376 native frames and 36,012 assertions. All recorded frame, owner, mapping and EOF checks were physically replayed. The reference retained the original eleven oracle checks and installed-wheel custody.

This image uses the older Leaky933 parent 079bc0a2485552bd1d0577efa11f5987ab3b50ce96ae9dcc98c69fe600b8f702. It is an owner-repair result only; it is not final combined-image, canonical35/1124 or full PyTorch-rewrite acceptance. The newer Leaky phase and generic view-gradient repairs require a new explicitly bound combined build and real rerun.

The evidence directory currently publishes source admission, complete per-case status census, public terminal receipt and the four original failures. Complete raw execution directories remain retained on the execution host but are not included in this first publication. These summaries do not replace the raw archives. The earlier launcher timeout while waiting for the shared oracle lock is also retained and receives no native-pass credit.
