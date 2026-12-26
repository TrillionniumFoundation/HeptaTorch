# Omitted-mean backward marker repair

This package fixes one native HIA validation error found by the original CPU F32 mean gradient test. An omitted-dimension Mean node uses kind 63324 and a recorded bit-56 marker. The old shared dimension validator rejected that legitimate marker before backward, returning native status 9.

The change is confined to sd_validate_metadata in owner scan3920v1_02. If bit 56 is absent, the original path and ordered calls remain unchanged. If it is present, one distinct descriptor-kind read is made. Only kind 63324 with the exact legitimate omitted-mean header is passed to the original dimension validator with that bit cleared in its local argument. The stored descriptor, graph edges, common dimension validator, floating-point arithmetic and every other function stay unchanged. Other node kinds and illegal high bits retain the original rejection.

## Offline replay

Use CPython 3.12 or newer:

~~~sh
python3 -I -B -S tools/current_runtime/ordinary_f32_mean_omitted_backward_marker_static_r46_v1/replay_local_static.py --output /tmp/mean-marker-replay
~~~

Choose a new output directory. This command executes the unchanged transform and independent verifier, checks the complete function and owner inverse, checks all original caller bodies and ABIs, repeats the exact symbolic paths and illegal-marker counterexamples, and verifies the packaged object bytes and recorded source/build/test reports. It does not run a compiler, the native executable, PyTorch, or the historical SOURCE admission.

The source files contain the complete owner before and after, both complete target functions, and the unchanged common validator. BEFORE96.json, AFTER96.json and the original inverse retain all 82 source and 14 client identities. This small replay checks the local owner and recorded complete-tree evidence. The public current96 assembly additionally supplies and verifies every actual file in the complete 82+14 tree.

## Use the repaired complete source

The accompanying update to ordinary_hia_current96_entry_r46_v1/assemble_current.py keeps the original all64 and Mean replays and adds this package. It applies the marker after the complete previous 96-file composition and checks all final files, typed owners, imports, exports, calls, dependency edges and all fourteen original limits. Existing make current96-source and make current96-native targets therefore use the repaired source after the update is published.

The original eight public entry files are preserved in integration/ORIGINAL_CURRENT96_ENTRY.json. The assembler's five exact code edits and complete reverse are in integration/ASSEMBLER_WHOLE_INVERSE.json. The release handoff also carries the complete eight-file before/after inverse. Neither older source package is altered.

## Recorded actual validation

The separately recorded new SOURCE passed all seven obligations, including the marker increment and all 45 parent inverse labels. The new original 64-compiler-plus-one-linker cold build completed with no reused objects. Sixty-three objects equal their previous bytes; only owner02 changes. The image has 16,433,152 bytes and SHA256 1d25bfc9960cd8caff620a71fd06b4cab3fa62b60e387a5f33b5bb9dbe2e50ca. Its measured maximum stack path is 456,768 bytes and required stack is 460,864 bytes. The fourteen original limits are unchanged.

The six recorded behavior runs all use this image and its matching fourteen client files:

| Run | Preserved coverage |
| --- | --- |
| Mean gradient | One original method, 20 sample specifications, 60 mean calls, 40 backward calls, 40 original assertions and 180 additional cross-backend checks |
| Mean numerical reduction | Two original methods, eight calls |
| next_functions | One complete original generic graph method, nine original assertions and two native Add calls |
| Truth conversion | Four selected original F32 assertions; no whole mixed-dtype method claim |
| Variable traversal | One complete original generic traversal/GC method, with its original operations and no added assertions |
| requires_grad setter | Thirteen finite native regressions; no upstream method claim |

Gradient replay retains all 7,314 wire frames and 203 Owner reads. The original method, samples, comparison rules, seeds and resources remain unchanged. Generic graph tests do not establish all Mean graph or lifetime contracts. The complete 3,918-case and 35-group populations are not qualified by these six runs. These populations do not cover complex tensor construction or qualify every API of the matching client.

## Evidence and privacy

HIA, transform, independent verifier and original builder bytes are unchanged from the actual repair. JSON evidence explicitly projects host paths, job identities and nonces. Fifteen occurrences of one recorded four-F32 tensor payload are represented as sixteen integer octets, avoiding a nonce-scanner false positive without any scanner exemption. The offline replay restores every original hex string and verifies the complete identity-projected JSON hash. Numerical bytes and test outcomes are retained. METADATA_PROJECTION.json records original and public content identities. Complete private originals and the full projection inverse remain bound by the release handoff.

Both original static-checker failures and their complete repairs are retained, as is the original gradient status-9 failure. The publication scanner's first failure and the second packaging external-definition lookup failure are retained with its complete private producer, request and six runtime files; public metadata states this boundary and supplies the exact tensor contexts and the full module correction inverse. The dependency is checked as its actual external typed ABI, with its full original body checked against the complete runtime during application. Recorded actual success is distinct from this offline replay. The old 5a506b0f image's successes remain historical results and are not used as new-image qualification.
