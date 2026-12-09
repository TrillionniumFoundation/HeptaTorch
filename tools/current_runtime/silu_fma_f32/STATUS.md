# FMA successor checkpoint

The source seal completed in actual job `1a25b0d508b-e37d-2330f`, followed by the complete 16 negative-source controls and two independent cold builds in `1a25b0e6890-e37d-2331f`. Both jobs have authoritative exit 0 and complete durable stdout/stderr. The latter produced 1015 functions, 21 units and 44 compiler/linker executions; no object reuse or numerical qualification is claimed by those builds.

- Runtime SHA256: `a40ce0d133c76ef6c6bab7ed619dedb757504d06930380eb773382eabc0f6dc2`
- ELF SHA256: `060fa9aabc0f5ea2ffc3c993bcd3c1a5d4ff14acf913db81fd24eb780501e3d9`
- First build receipt: `f7e4a782288389b89cf4e147baa8545b7b7a90f22ee1bd20a15793c972df5217`
- Second build receipt: `b71238db0e771d47680f0aaf59bd55e1475ab17a4929d5400e628e1d67fa3ea6`
- Observer SHA256: `1145abc9e643f67564e9767dc5ce8ebcfe93a279794aaca22e7a1e1e5e41af8e`

The complete observer derivation succeeded in `1a25b1541db-e37d-23389`. It changes four explicit metadata roles, reconstructs the entire preceding observer byte for byte, keeps every numerical/helper function AST-identical, and preserves all 820 inputs and 772 backwards. The first derivation attempt, `1a25b13bd70-e37d-23375`, failed at the fixed original-import guard because its input callback recursively imported a parent projector. Its source and actual exit-1 logs remain under `evidence/observer-derivation-v1/`. Version 2 binds the original static regular-file reader before entering that guard; it does not change the guard or any native source/build bytes.

The preserved layout diagnostic `1a25b04d315-e37d-23286` actually exited 1 after 19 cases, at original case 739. Its complete failure JSON, input row, terminal receipt and log bytes remain in `../silu_layout_f32/evidence/saved-reference-diagnostic-v1/`. Native returned root gradient 00000000 while the saved reference held b13ef43e. The original case816 layout failure also remains unchanged.

The new 97-case saved-reference diagnostic and a new complete strict 820-case qualification are separate steps. No successful strict numerical matrix, resource gate or independent positive readback is asserted by this checkpoint. All actual raw captures remain at their recorded physical paths; the small checked-in receipts do not stand in for omitted raw bytes.
