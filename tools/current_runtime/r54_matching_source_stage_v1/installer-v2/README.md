# SOURCE26 V2: two directory argument conversions

The actual V1 installation failed before output creation because its first directory inventory passed a string to the unchanged original `closed_tree` function. The real H failure is retained in `ORIGINAL_FAILURE_BINDING.json`, with complete original START, STATUS and STREAMS Git identities. V1 is not labeled successful.

V2 changes exactly the two `closed_tree(root, names)` call sites inside `install_main` to `closed_tree(Path(root), names)`. The complete original function is unchanged, as are every other helper, all 312 fixed input rows, all four directory populations, all 26 payloads, the full stdin packet, and all budgets. The new controller has 56,079 bytes. The 1,014,733-byte stdin remains identical. Only the controller argument and v2 idempotency key change in the H launch.

`DIRECT_V1_V2_WHOLE_SOURCE_INVERSE.json` retains both entire controller texts and the two exact edits. `CUMULATIVE_ORIGINAL_WHOLE_SOURCE_INVERSE.json` retains all four edits from the original 39,823-byte materializer. The compressed launch inverse preserves both entire launch texts, including the unchanged full stdin.

## Actual complete filesystem checks

`CHECK_SOURCE_INSTALL_MAIN_V2.py` executes the exact production `install_main` against all 312 original input byte strings, written into real private filesystem trees. The sole authority substitution maps `/home/qq/...` through the module's Path constructor to the fresh local fixture root. H is never accessed. The original reader, directory walker, writer, fsync and `renameat2(RENAME_NOREPLACE)` implementation run normally.

Four scenarios actually ran:

- The V2 positive scenario published all 26 exact files, retained all four separate audit artifacts, and completed 624 complete original input reads. Its full original report and handoff are archived.
- The original V1 scenario reproduced the exact AttributeError before audit, staging, or stage creation.
- An existing target was rejected without changing its sentinel or creating audit/staging output.
- An injected exception immediately before the original atomic rename retained all 26 staging files and a complete failure report, left the target absent, and preserved every original input.

The complete pure derivation was also rerun on the exact V2 bytes: all 312 inputs, 20 full inverse/copy checks, 15 ASTs, all 26 payloads and the same 16 refusal cases passed. The complete four-step inverse was independently replayed in both directions.

These are local installation checks, not SOURCE or native qualification. Root must execute the exact V2 installation launch and verify its actual complete outcome. The subsequent original 420-second/2-GiB outer SOURCE launch is unchanged: Git `fdcca2ea7e323784617b8eb0c73bec0a627053fd`, 618 bytes, SHA256 `24c5743464baee7c42af5809cc5383e25e35f137a2a5fe426308d778c43eb62f`. The original internal SOURCE service remains 180 seconds and 2 GiB.
