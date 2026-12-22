# Native real alpha add/sub

This bounded source package reconstructs F32/F64 real alpha add/sub from the exact gradient-layout-warning HIA basis. Forward multiplication and addition are performed in native HIA, with dtype conversion, IEEE behavior, alpha-aware VJP, broadcast reduction, and clone gradient routing.

## Source reconstruction

```sh
python3 -I -S -B tools/current_runtime/real_alpha_native_r39_v1/apply.py --basis /absolute/warning-source-root --output /absolute/new-alpha-source
```

The basis contains tools/current_runtime/source. Its runtime SHA256 is 04ec01b52323a926099945184e20ecd4f8d20455b006c83996b9ed1aabdaef57 and manifest SHA256 is 35746baa1598ffb148da3daecb8f04d9d8311ea1979a2593af0fa937874819ef. The resulting repository is OUTPUT/repository. The fixed builder and stack inspector are included as pinned source. Apply performs whole-function replacement and placement, exact aggregate inverse, complete module/DAG validation, and all 14 existing limits. It starts no compiler, native executable, or Torch.

The target runtime is 12,732,756 bytes / 570d1d70e041afb03dcde68a4640920f68b9d2b423b807e597c66130154af879; target manifest is 7,519 bytes / 46db6c0181b6832927d4d21f8f98b8e3471395ce1a7143347a480bc887fab7d9. Exactly 12 original bodies change and 16 functions are added; 3,872 original bodies and both complete support modules remain unchanged. Whole-function placement preserves every unaffected body. The 3,900-function runtime has 34 units, 32,734 actual ELF external calls and 34 calls of headroom.

## Recorded execution

Two cold builds each completed all 35 compiler/linker processes. All bytes of 38 materialized pairs (34 objects, link request, executable, runtime and manifest) match. The executable is 14,667,776 bytes / f8e57e4ff4908cc20d54eab58451112f019e855f7561634ade1e8ac5580822ac.

The original 496-case matrix passed all 73,176 strict semantic fields and all 496 lifetime/audit checks. No float tolerance or signed-zero/NaN normalization is used. All 27,872 saved frames were replayed and produced identical complete observation bytes. The reference comes from the bounded observed Torch installation (2.15.0+cpu, git d0f2af8b66b20da4baa50644c0cd3f887a2eae2e); this does not establish a production-qualified historical installation.

The original 68 positive cases pass all 1,590 checks with 98 actual native sessions and 3,002 frames. Four historical control differences remain: three formerly unsupported real alpha values now succeed, and an original incompatible-shape control incorrectly expects status 7. Its independently frozen corrected status-2 control passes. These four original failures remain preserved, with the unchanged reference.

EVIDENCE_FILES.json identifies complete reports and ordered exact text fragments. frontend/DELTA.json and frontend/source.patch describe the bounded frontend changes. The qualified 13-module companion is preserved in the finite capsule. No main/default frontend is promoted by this package.

## Restore complete finite inputs and observations

```sh
python3 -I -S -B tools/current_runtime/real_alpha_native_r39_v1/fixtures/restore_fixture.py --output /absolute/new-alpha-fixture
```

The capsule contains all 27 original pinned fixture files and their input index, the complete reference observations/report, all 13 qualified frontend modules, complete native and saved-wire-replay observation files, original qualification controller/input, and strict comparison records. Every member is verified over full bytes and mode. Historical physical identity is retained only as data; restored files have separately observed identities.

The capsule does not include the large raw native wire archive. This source/records package is not an end-to-end public native regression entry. Source reconstruction, record restoration, recorded native qualification, and future public execution remain distinct claims. Prior failed source/compile and 479/494-case rounds remain in durable raw records and SDK capsules.

All 17 global completion gates remain HOLD. This bounded result does not establish a complete PyTorch rewrite.
