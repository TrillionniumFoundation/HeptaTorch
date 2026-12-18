# Ordinary opcode 57: independent source review

Status: PASS_COMPLETE_SCOPED_SOURCE_REVIEW_WITH_EXPLICIT_EXECUTION_BOUNDARY.

This review fixes the complete ordinary57 worker packet 9cad8d1fa917cf27cd1eb6623b5613afbc64600e and its complete private/admission, public32, original-helper and fallback inputs. It concerns the declared exact3394 parent (11,128,797 bytes, SHA256 01890199ff35fad722a10f2a169d237a528557966e244493c21b39d7d9d2c103). It does not certify a newly constructed whole aggregate.

## Reproduce

Read every input from inputs.json in full and verify its byte/SHA pin. The GitHub connector returns decoded UTF-8 content. The publicSession input is the complete original-public-session.js file, itself pinned to the original17 packet's complete_original_session field.

Evaluate independent-review.js as a function expression, then call:

    reviewOrdinary57Source(
      {worker, private, forward, supplement, fallback, publicSession},
      identity
    )

All six properties are complete source strings. identity accepts a string and returns exactly {bytes, sha256}. The returned object, serialized with JSON.stringify(result, null, 2) + "\n", must equal independent-review.json in its entirety.

The review invokes only the three source construction generators and the supplied typed source checker. It does not invoke the HIA engine, source session, Python, native programs or Torch.

## Completed source checks

- All complete input pins; 510 supplied complete bodies; the entire 486-row original closure manifest; two additional complete original fallback bodies.
- Five clone derivations, 15 complete edits: each whole forward and global/coordinate inverse, plus the exact header-only original backward alias.
- All three authored generator outputs, compared as complete objects.
- Nine typed functions: 85 blocks, 429 instructions, 122 calls, 108 edges and 828 SSA names.
- The selected worker/probe call closure: 512 functions and 2,144 edges, no missing callee or cycle.
- The entire 65-function probe side-effect closure; the only byte-store primitive is original putw. Parent ordering bounds temporary416 marks to the preflight-clean span, and ordinary probe exits restore scratch and the incoming error.
- Exact u64 work arithmetic; complete private statistics tail; the unchanged allocator request cap and alignment path.
- Separate required edges for shared a=b; merged capture/VJP before Saved release and pending decrement.
- F32 descriptor dtype, four-byte typed element reads/writes, scalar accumulation, and private-gradient Version/ownership paths.
- Complete original dispatcher, special semantic-error commit predicate and public session: ordinary57 is excluded from opcode142 special commits, and nonzero public status discards the complete trial.

The independent original rng03 module is bound in full; only its two exact leaf round exports enter this closure. Module-local helper names do not replace aggregate definitions.

## Evidence boundaries

The original 11 MB parent was not reloaded in this peer. Provided original body offsets are checked for bounds and associated with the fixed author source packet; they are not claimed to have been resliced from a newly received whole parent. General old fallback execution is not rerun. Full aggregate construction, module budget, fresh public-entry behavior, native compilation and numerical qualification remain separate gates.

A scoped helper execution was reported by its author during this review. Its report is not imported as this peer's execution PASS. In particular, ordinary source transaction reasoning here is not a claim that a new native process or a fresh full public fixture has run.
