# Fixed-main 2352 Saved / narrow / select composition

This independent product fixes main at 6d117db685b11021665edcd9c877fc85bae251b6. It combines that complete 2313-function endpoint with the production select60003 v2 source, 38a7e59f7a75c5156671cbfaf83975263ad55078. No experimental or injected-test aggregate is an input. A later main head is not automatically adopted.

The aggregate contains 2352 complete HIA functions. Four complete current-main functions are replaced: command, optimizer_audit, saved_release and so_audit_records. Thirty-nine extension functions are added. Thirty-eight added bodies are exact production v2 bytes. Only saved_adleaf60001_previous_command is rebased: its body is the complete fixed-main command with the declaration name changed. This preserves both main extensions 60010 and 60012.

All other 2309 main bodies, including the seven updated SGD/captured-state bodies, remain exact. All 2275 common-parent ABIs and all 2313 main ABIs retain parameter types/order, results and effects. The full candidate can be reversed exactly to either parent using whole-inverse.json. Main source ordering is preserved and v2-only functions are appended in their original v2 order.

The exact outer command chain is 60003, 60002, 60001, 60012, 60010, 229, 227, 226, 225, followed by the unmodified state-dependent family dispatcher. The original main 225-229 registry and captured optimizer mode-1 registry are input records and are not edited. opcode-map.json binds the independent product's complete wrapper chain and handler bodies; it does not claim global registry changes.

## Reproduce the product source

Use Python with assertions and the original isolated flags:

python3 -I -S -B compose.py --base parents/base2275.hepta --main parents/main2313.hepta --extension parents/select60003-v2.hepta --registry main-registry.json --request-modes main-request-modes.json --output /absolute/new/output

The output directory must be absent. Every input is pinned by bytes, SHA-256 and Git blob identity, read completely, and re-read unchanged. The five generated files are aggregate.hepta, whole-inverse.json, opcode-map.json, source-lock.json and source-report.json.

The identity graph is acyclic: the composer and parent inputs determine the aggregate, inverse and opcode map; source-lock binds those; source-report then binds the lock. No file embeds its own identity. The source report records creation-time UNBOUND qualification and is not modified after later runs.

## Executed source checks

The composer actually completed with a whole 7,321,478-byte aggregate:
SHA-256 e95b6f387248a918c5b6bfd99ce1a834f28dd256b93c10f14aa6abfd819feeb4.

The unchanged original Python parser and partitioner also actually completed:
2352 functions, 25070 blocks, 101906 assignment instructions, 42 units (40 core plus rng03 and owners). The composer separately counts 126976 total indented instruction/control lines; that lexical total is not the portable parser's assignment-instruction count.

The profile is combined-main6d117-extensions2352-v1 and module prefix combined_main6d117_extensions2352_v1. The actual source manifest SHA-256 is cab6eb35ef5e59e2f1e921aac8d92ca2097383d9e3cd531063917fc2551479d5.

These are source-only results. The parser's full unit ABI/import checks and original 16-parameter/3-result gates are retained. Actual new compilation, ELF and numerical/Owner qualifications remain independent evidence, never inherited from main2313, own2303 or standalone select60003.

## Shared-state boundary

Saved F32 rank<=4 root retention and captured typed optimizer Half/BF16 rank>4 nodes have separate admission domains. The global Owner audit still must combine their live holds correctly. Current-main captured empty-key semantics, Saved stale-Version release, original Storage/Version reference accounting, family 220/221 and optimizer kind-3 dispatch are retained as complete source bodies.

New same-image validation is required for Saved20, narrow144, production select60003 v2, current-main operators, mixed Owner lifetimes, empty captured optimizer keys, both release orders and failure rollback. Source-lock leaves all such actual values null.

This product uses the fixed main 16 MiB image tool contract, 32 MiB link input and original stack/parameter gates. It does not import the older standalone 8 MiB endpoint's qualification. Only a new own cold build can bind its executable.
