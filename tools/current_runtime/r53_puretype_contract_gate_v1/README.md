# Complete R53 ScalarType verifier and actual admission gate

The exact R53 source `cd7bd2193731d36c090addab7d71fdd62619a1e1f0e2cbed31eb5400c7e85d63` and native image `b7c2cf460eacb4fdfdcc75809bb54c5baf2a268bb0eba57a14f989700c9818b6` now pass the two complete native ScalarType declarations through the original admission engine:

- `can_cast(ScalarType from_, ScalarType to) -> bool`
- `promote_types(ScalarType type1, ScalarType type2) -> ScalarType`

The actual gate `1a2c1b35835-49c7-158ff` exits 0 without timeout, with all 138 stdout bytes and empty stderr at EOF. [Its full report](actual/REPORT.json) records three complete callbacks (one direct and two original-engine admissions), all 4,608 legal type pairs and eight original negative gates. The fixed five evidence roles are build, execution, native image, readback and reference. The exact original admission engine is also byte-identical to the engine currently in main.

## Complete source and original obligations

[verifier.py](verifier.py) is 116,572 bytes, SHA-256 `9a15aee9371521337ae540b2efc848c1b1188eefdb5f7dfa7466933435356cf6`. Its eight full before/after transformations preserve the original 18,763-byte source/parser/wire region, 5,224-byte provenance predicates and 10,260-byte Owner region. The full 25-file official reference bridge is unchanged. The original behavioral predicates change only three explicit source-identity statements from 3,335 to 4,463 functions.

The current backend checks both independent original 65-process cold builds, every one of the 64 objects, both complete 110-member source trees, all 70 original build inputs and fourteen limits. It independently decodes every frame and stack path and reconstructs the whole 16,764,928-byte ELF. The 5,603-byte machine calculation remains identical to the original complete R53 machine reader. The callback consumes immutable snapshots and executes no code from evidence.

The manifest's complete inverse adds exactly the expected native identity and 64 expected object identities. All 65 runtime/unit source files retain their complete bytes. The exact qualified manifest is [preserved here](capture/manifest.json). Both successful candidate [claim envelopes](actual/claims/) remain paired to that manifest and image.

## Actual capture and failures

The capture contains 718 build members and 143 native readback members. The successful recovery rereads 937 complete inputs, consumes 9.697674461 CPU seconds and 44.06488696401357 wall seconds, and stays within the original 30 CPU seconds / 60 alarm seconds / 512 MiB limits.

The first capture's actual signal-14 termination and the second attempt's create-only rejection are retained in [CAPTURE_DELIVERY.json](CAPTURE_DELIVERY.json), together with the final successful recovery and both read-only diagnoses. Recovery verifies every existing archive member, mode, manifest and CRC against the original files; it does not rerun native observations.

## Reproduction files and delivery scope

[run.py](run.py), [request-inputs.json](request-inputs.json), the complete control package, original driver/outer inverses, source inverse and accepted envelopes reproduce the isolated original gate when the five exact recorded evidence files and source root are present. The original inner 1,800-second and outer 2,100-second limits remain unchanged. Paths identify the actual frozen run; the separately developed production-profile materializer will provide a relocatable entry.

All twelve delivered files, 2,590,457 bytes, were read completely from Git and checked against whole-file identities. [ROOT_REVIEW.json](ROOT_REVIEW.json) records the independently recomputed source inverses, all capture/report relationships, exact original engine and independently checked terminal status. [DELIVERY_LEDGER.json](DELIVERY_LEDGER.json) identifies each immutable remote blob.

The complete 17,213,350-byte predicate output and 3,001,806-byte original native observation are frozen by exact identity and are undergoing complete independent transport. They will be preserved in the next increment. This gate does not change the default canonical runtime, install a production registry or update project-wide counts. The paired profile installation, unchanged framework controls and complete accounting are the next required gates; SOURCE admission and the whole-PyTorch target retain their separate obligations.
