# Native F32 Adagrad public state candidate

This increment implements a separate public `heptatorch.optim.Adagrad` candidate. It contains complete HIA source, the complete fourteen-file client, a newly executed fixed Torch reference, original source preparation results, and a complete reconstructible capsule. Native compilation and the new Adagrad application comparison are separate gates and are not claimed by this delivery.

## Implemented behavior

The client exposes F32 rank-0 through rank-64 ordinary dense parameters, parameter groups, scalar learning rate and learning-rate decay, weight decay, initial accumulator value, epsilon, maximize, eager public `step` and `sum` state, closure execution, zero-grad, and checkpoint state. Tensor arithmetic remains in the existing HIA Adagrad operations.

Adagrad creates state in its constructor. The new client uses the constructor-level initial accumulator value for that eager state, including when a parameter-group dictionary contains a different value, as observed in the fixed upstream implementation. The reference covers this distinction. The same construction happens for the temporary replacement optimizer used before checkpoint loading.

The parent client is the complete RMSprop candidate. Its 60,406-byte `optim.py` prefix and every original AST statement are unchanged. The new class and export are appended; the other thirteen files are byte-identical. The candidate `optim.py` is 77,541 bytes, SHA256 `3b0dfdb8c59137bde716645733107dae50fb4a05e1d50159ad9e657f63f0a709`.

## HIA boundary and complete source relation

The exact parent is the RMSprop numerical-only runtime `de372dbbb3ab0b1cb195887f28742aab4cc7d2abb6d928b070be6505c4090edd`. It already contains the single denominator call correction from `sqrtf` to the existing `adam_f32_sqrt_exha_r46_v1`. It does not include any as-yet unproved RMSprop normal-release repair.

Only `adam_scalar64_previous_owned_optimizer_command` changes among the parent's 4,543 complete functions: its ordinary type-5 delegation calls the new dispatcher. Four new complete functions implement the dedicated Adagrad public-state bridge:

- `adagrad_public_dispatch_v1`
- `adagrad_public_state_command_v1`
- `adagrad_public_state_bind_v1`
- `adagrad_public_discard_state_v1`

The ordinary `HTORCH03` envelope, optimizer type 5, and original arithmetic remain. Existing commands still delegate to `owned_adagrad_command`; only state modes 5 and 6 use the new bridge. Binding has the complete four-word payload `[step, sum, 0, 0]`, F32 scalar step, same-dtype/same-shape sum, public/private identity checks, and original parameter/canonical-state ownership rules.

The original type-5 constructor already retains a fresh step and sum. Before checkpoint adoption, the dedicated discard helper releases those four optional old slots through the original private-release primitive, clears their stored identities, releases the extra canonical parameter hold, and clears the mask. The binder then adopts the supplied state with the complete original tensor and identity predicates. This source implementation still requires its own real native lifecycle comparison; this delivery does not assert a universal Owner or first-trap proof.

All four new functions are in the existing unit 26. Its signature population is 184; all other 63 unit files are identical. The complete 113-file source package has 4,547 functions, 44,589 blocks, and 210,846 instructions across the original 64 units. All fourteen original caps are unchanged. The runtime is 15,913,287 bytes, SHA256 `9fa8aa776a03053584c82d4add83faf3b094842c97a0d5bc2557fbb53b4f6263`; the 146,024-byte PROFILE has SHA256 `66b582c314c535adab55f7d9031de32e64ed6f0b5e2d82bba8c0236c27c470a7`.

## Actual completed processes

- Original context read 72421 failed before any model or native execution because the prepared runtime pin contained one extra hexadecimal character. Its original request, stderr, and terminal are retained. The complete one-character controller inverse is provided.
- Corrected context read 90913 passed, reading the complete fixed runtime and 57 selected full functions. Two additional original field helpers are separately fixed.
- Fixed Torch reference 89155 passed all twenty cases and all 180 states, with 42.040727 seconds of child CPU and 55.048553887994785 seconds wall time, under the original 90 CPU / 120 child wall / 150 outer / 2 GiB limits.
- Complete source preparation 89434 passed both original parent and candidate source checks and final full input rereads, with 8.658209 seconds child CPU and 9.311771 seconds wall, under the original 10 CPU / 15 child wall / 20 outer / 256 MiB limits.
- Client preparation passed with 1.0812300000000001 seconds child CPU and 1.1644982180005172 seconds wall under the same original source limits; all fourteen files and all original AST statements were checked.
- Complete custody process 26374 passed with 7.025885000000001 seconds child CPU and 7.5747367209987715 seconds wall under the unchanged 60 CPU / 90 child wall / 120 outer / 512 MiB capture limits.

Every completed success has a real zero exit, both EOFs, a reaped child, and the original resource admission. No aggregate cgroup qualification is inferred from these local processes. The parent RMSprop preparation's historical 18103 failure and independent 38719 source read remain separate; the new Adagrad preparation does not rewrite either one.

## Fixed reference population

The twenty predeclared legal cases include ranks 0, 1, 2, 4, 5, 17, and 64, contiguous and gapped layouts, transposition, empty tensors, broadcast gradients, multiple groups, undefined gradients, maximize, weight decay, learning-rate decay, different accumulator initializations, and vector-boundary lengths.

Each case has exactly nine observed stages: initial eager state, undefined-gradient step, first step, closure step, checkpoint restoration, tensor zero-grad, zero-gradient step, set-to-none followed by a skipped step, and rebound-gradient step. Complete parameter/gradient/state values, raw storage words, metadata, versions, alias relations, state-dictionary index mapping, closure mode, and checkpoint tensor identities are preserved.

The reference uses the fixed CPython 3.12 / Torch 2.15.0+cpu site with Torch source commit `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, AVX2 and one thread. The original installed-site content inventory and final physical reread are retained. They are not a claim about the complete system dynamic-library closure. The exact upstream Adagrad implementation and license are included.

## Full custody and restoration

The `custody/adagrad-source-reference-capsule-v1` directory contains 48 complete binary transport records, `INDEX.json`, and the exact raw `CENSUS.json`. Concatenating the decoded parts in their indexed offset order yields the complete 9,360,331-byte ZIP, SHA256 `6da1a1702e389898ec9f030be217a48d7a9473b1587d1a3dde8cf097c54d3392`.

The ZIP has 425 unique members: 424 original files totaling 50,361,929 decoded bytes and one complete inner census. Every member was fully read for CRC, SHA256, Git blob identity, and EOF; every source was subsequently read again with identical physical and content identity. The capsule includes the actual complete 113-file source package, all fourteen client files, all reference stage files, both context-read identities, and the five complete process records. Later native controls are separate and are not retroactively counted as members of this snapshot.

Physical versions and nanosecond timestamps are represented only in their exact raw original JSON files. This installation ledger points to their raw pins and does not copy physical arrays through JavaScript numeric serialization.

The reference result, source gate, and client gate are independent of native application qualification. At this checkpoint no Adagrad native application has run, no old image is substituted, and no global rewrite or registry qualification count is increased.
