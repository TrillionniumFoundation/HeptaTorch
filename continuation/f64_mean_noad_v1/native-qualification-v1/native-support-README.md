# F64 noAD mean: native preparation and admission support

These four isolated sources extend the already published Version candidate support to the complete F64 noAD mean composition. They do not modify the original SOURCE, native contract, public Runtime operations, Owner, Session, EventJournal, or branch reference.

## Fixed executable sources

- prepare: continuation/f64_mean_noad_v1/native-qualification-v1/prepare.py; b6f3995a1f1d32d617efe003ad5528b47d175e3d; 21371 bytes; SHA256 b005b41fa741d22455efd146a491f2fc5a06e82bb13626e4244f1f46edb129a3
- build: continuation/f64_mean_noad_v1/native-qualification-v1/build.py; 67688b429e89996c6ba7bf7e7a155049de53224d; 18398 bytes; SHA256 fe63be6de994c4e1944be48d8686f2c5de408f4d21c9b999168bfe29034f459b
- admission: continuation/f64_mean_noad_v1/native-qualification-v1/candidate_admission.py; 5dd21cd5c8c8d8d12cb660289eafe5fa2b3dd016; 21900 bytes; SHA256 21f798fd5f6f65d08f25059009e5e4219afdc9cb2b91f8f132faa92da5798fa4
- typed: continuation/f64_mean_noad_v1/native-qualification-v1/typed_calls_4011.py; f6922296775bbb4d99597ce7371b16aac9029123; 3731 bytes; SHA256 25974ef1f0ef9013f018eb3b4623c6c2f6b3aad71c6452a85f54160172fdb388

The complete construction is continuation/f64_mean_noad_v1/complete-source-v1/construction.json (8e0c63264530f838cb04f93a5b12e05d065998fa). Its main population is 4011 core definitions, 4039 scoped definitions, 4022 exports, 45379 calls and 31812 external calls across 64 objects. The separate unchanged Owner probe graph has 45387 calls and 31819 external calls. Seven original function replacements and six helpers reside in units 32, 41, 42, 49, 54 and 58; 3998 original bodies are unchanged. These are checked source-construction fields, not counts independently recomputed by this derivation.

## Preserved checks and execution boundaries

The new prepare program retains the original whole baseline admission, complete old/current source and aggregate inverses, local DFS order, sorted imports, exact earlier provider ABIs, original structure and SSA checks, complete function/entry parameter identity, typed call checking, and main/probe call-graph validation. The new typed checker changes only the exact population line at byte3643: 4038/all4010 becomes 4039/all4011. A complete inverse also restores the untouched original 4033/all4005 checker.

Build retains both fresh64-object builds, their 130 actual compile/link records, original empty-stderr/EOF gates, all ELF relocation checks, and the two separate original Owner-probe preparation processes. The strict32768 external-call limit, 8384512-byte path bound, 8388608-byte total stack bound, 4096-byte reserve, 16777216-byte image bound and original120-second probe tool deadlines remain unchanged.

Admission retains the original23-file package proof, the complete single Runtime._load body forward/inverse, full actual input physical readbacks, both64-object ELF/stack audits, compiler/linker request/stdout/stderr associations, the exact original HIASTKR1 probe link packet, both dtype cold directories and the original Owner/Session/EventJournal scope. The new independent profile is profiles/f64-mean-noad-runtime.json. Its proof has mean_application_qualified=false and does not transfer old image numerical qualification.

## Interfaces

Prepare CLI is unchanged: --fixture-sha256, --active-native-sha256, --original-native, --base-source, --output.

Build CLI is unchanged: --fixture-sha256, --active-native-sha256, --base-source, --source, --compiler, --session-linker, --runtime-linker, --runtime-tool-report, --output.

Build exports admit_candidate(I, fixture_raw, source, base, native, inputs) and inspect_build(B, inspector, elf, spec, source, directory, inputs). Admission exports admit(build, repository, side, package, dtype_runtime).

Fixture schema is heptatorch.f64.mean-noad.native-fixture-input.v1, status PENDING_ACTUAL_SOURCE_AND_NATIVE. Preparation schema is heptatorch.f64.mean-noad.actual-source-preparation.v1, terminal PASS_ACTUAL_F64_MEAN_NOAD_SOURCE_ONLY. Build schema is heptatorch.f64.mean-noad.actual-build.v1, terminal PASS_F64_MEAN_NOAD_TWO_COLD_AND_ORIGINAL_OWNER_PREPARATION. Source admission, runtime loading component, isolated runtime profile and complete candidate native admission retain their original suffixes under heptatorch.f64.mean-noad.

## Complete replay

Use deriveMeanNativeSupport(I, B, H) from derive-native-support.js. Parse the whole saved native-support-fixed-input.json. B maps blob SHA to the complete UTF-8 bodies for its four before roles and original_fixture, original_typed, candidate_component, source_construction. H.identity returns Git blob SHA, UTF-8 byte length and SHA256.

The saved-input replay performed255 finite checks. Its full284114-byte return is saved in complete-native-support-forward-inverse.json, including all four complete before/after/restored bodies, every exact sequential edit, eight preserved complete functions and the original entry-parameter guard. The edit counts are prepare21, build14, admission18 and typed1. All four emitted physical output identities match the independently created/read-back source objects.

No CPython, compiler, HIA/native image, Torch or numerical experiment was executed by this source work. The complete graph and actual build predicates remain executable obligations of the future isolated qualification job.
