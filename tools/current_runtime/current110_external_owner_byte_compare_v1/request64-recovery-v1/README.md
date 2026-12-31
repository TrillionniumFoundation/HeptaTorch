# Complete request64 and machine-byte custody recovery

This is a pure readback controller. It has not been executed: the executor is
offline. It starts no subprocess and invokes no compiler, linker or application.
The full old actual-link controller and the new readback controller are retained
in `COMPLETE_CONTROLLER_RELATION.json`; they are not claimed to be identical
programs.

The original parent request is a fully recovered member inside the original
108-of-170 transport prefix: 20,700,500 bytes, SHA256
`9f0969e952e8e3f5f0b762359149eb5b3c304ed28122decc0979ff8b7b722e5f`.
Its complete tar body begins at byte 38,866,944 and its padded end is 59,567,616.
The independently frozen audit confirms that complete member. The original
gzip EOF and full-stream CRC are still unavailable and are not inherited.

The controller checks the fixed request, all 64 individual objects against the
complete actual parent build report, all 252 restored source/component logical
files, both complete source trees and the exact prior actual unit27 object.
It uses the original 4,962-byte machine inspector to reproduce all old/new
machine records and full longest-stack proofs. It preserves the complete request
header, object order, entry name and all original 14 source/machine limits.
Only the previously measured unit27 object changes in the successor request.

Every recovered machine/stack/binding/request output must match its complete
previously measured SHA256 and byte count. The exact inputs and all 64 original
object identities are listed in `INPUTS_AND_EXPECTED_OUTPUTS.json`.
The two lost whole machine JSON bodies total 6,070,353 bytes; the successor request
is 20,702,268 bytes. All 64 original object bodies are also written as newly
materialized recovery files and must individually match the historical build.

## CLI

```sh
python3 -I -S -B tools/current_runtime/current110_external_owner_byte_compare_v1/request64-recovery-v1/RECOVER_REQUEST64.py --parent-request COMPLETE_PARENT_REQUEST --restored252 COMPLETE_SOURCE_COMPONENT_RESTORE --capsule-manifest REPOSITORY/tools/current_runtime/current110_external_owner_byte_compare_v1/successor-v1/capsule/MANIFEST.json --frozen-link-reports REPOSITORY/tools/current_runtime/current110_external_owner_byte_compare_v1/link-diagnostic-v1/actual --output FRESH_RECOVERY_DIRECTORY
```

Restore the fixed 252-file capsule using its existing `RESTORE_AND_CHECK.py`
before this invocation. The original parent request must already have been
restored and independently hashed from the fixed prefix. No source or binary
may be substituted on the basis of a matching filename.

The readback retains the original pure-reader limits: 60 CPU seconds,
90 wall seconds, 1 GiB address space and nice 19. Success writes
`RECOVERY_REPORT.json`; failures retain the actual error without rerunning
native tools. It does not assign historical file versions to new files or
replay historical process records.

The previously observed 16,719,872-byte linked image with SHA256
`7f119b9cd9397f42845d507ed487d1b24ea6076712a993cf7c3e500ea36e8480`
remains missing as a raw image. This controller cannot recreate it and does not
link again. No fresh65, machine64 aggregate-cgroup, original3043 or runtime
qualification is granted by custody recovery.
