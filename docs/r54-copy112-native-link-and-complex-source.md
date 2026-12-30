# R54: copy autograd native build and complex logical_not

## Delivered changes

The seven-function copy-autograd candidate has reached a fresh native build. All 64 compilation processes succeeded. The original linker returned exit code 2 with empty stdout and stderr; no new native application was accepted. This checkpoint retains the complete failed build, original process receipts, fixed limits and object inventory.

The complex logical-not repair is merged on top of the same copy-autograd source. Actual source materialization on the execution host passed for all110 members: 3 changed, 107 unchanged, 4,470 functions, 44,425 blocks, 211,740 instructions and 26,562 imported call occurrences. The whole actual source index equals the prepared bytes.

## HIA behavior

Three HIA functions now admit the runtime's complex64 and complex128 identities and inspect both components without scalar floating-point conversion. Logical-not returns true exactly when both components are signed or unsigned zero. NaNs, infinities and other nonzero components return false. Complex128 uses two existing eight-byte storage reads; the shared typed loader retains its width restrictions. Integer behavior, Boolean output geometry and the complete existing Owner failure-cleanup suffix remain in the derivation.

The merged source preserves all seven copy-autograd bodies from the preceding checkpoint. The original112 public logical-not cases were replayed in the source interpreter: the previous18 complex failures were reproduced first, followed by the expected results for all112 on the repaired source. The old94 successful cases retained complete call and byte-access traces. This model executes49 whole HIA functions with10 named allocator/storage/Owner boundaries; it does not establish native or full Owner-system equivalence.

## Actual identities

| Candidate | Actual job | Result |
| --- | --- | --- |
| Copy-autograd source6bac | 1a2c86e1985-49c7-26af9 | Complete110 materialization passed |
| Copy-autograd fresh65 | 1a2c8909203-49c7-27121 | All64 compilers passed; link exited2 |
| Copy plus complex source e1bc | 1a2c8960259-49c7-2721d | Complete110 materialization passed |

Copy source index SHA-256: `6bac3c1eaab911c690550805a45702822568c954795c2b73c5764d978505c3ad`.

Merged source index SHA-256: `e1bc1fa97cebdde604129cff5dbf4cade487412b3d4f1df23cb25ca8a391a050`.

Merged runtime: 15,742,986 bytes, SHA-256 `d267a849f892460ce9599205306575bca03f751e9ec788578bd8184f0c29d0c8`.

## Verification

The copy fresh65 package retains all61 cumulative controller edits and all three original computation blocks. Its source binder checks four complete source generations; the recorded complete local check covered624 inputs and3,155 reads. Actual installation checked27 exact controls and seven Python syntax units before the cold build.

The failed cold report is87,178 bytes, SHA-256 `5bcc9cad446e80aca96cee7e754b88ccab216e7466c819d3f28057b0c012f469`. All64 unit records and65 process records are present. The linker input was20,773,380 bytes, SHA-256 `6e5d261d9cf85e3248a5eaa5dc7d83876c80d279c1d74c597b6145d0d02661fe`. The link process exited2 after approximately0.0104 seconds. Its empty stderr was independently read to EOF. No final image size is reported, so the refusal is not assigned to a specific guard in this checkpoint.

For the merged source, the root reviewer replayed all five complete source/metadata inverse documents and independently ran the original prewrite check:7.73 seconds,179,588 KiB peak RSS,115 whole inputs,345 reads and121 payloads. Actual materialization then passed under the original15 CPU-second/30-second alarm/35-second outer/256 MiB profile. Its230 derivation reads and345 complete runtime readbacks are preserved as distinct counts.

The cold-build limits remain unchanged, including the16 MiB image bound,600-second outer limit and4 GiB address-space limit. The next link diagnosis reads the full ELF objects and applies the original linker layout rules.

## Acceptance still required

A successfully linked candidate, complete64 machine/stack readback and the original copy112 plus fixed208 native/reference replay remain required. The previous copy112 baseline of80 observations and32 errors remains recorded until the new native replay runs. The full SOURCE gate, complete PyTorch acceptance and unsupported dtype/API domains remain open. Source-interpreter results do not replace these gates.
