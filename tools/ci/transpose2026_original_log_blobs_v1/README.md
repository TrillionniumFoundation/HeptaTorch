# Preserve the original transpose2026 diagnostic log

This workflow transports existing evidence. It does not rerun the original tensor tests, rebuild any candidate, redownload the 1,220,869,773-byte product artifact, dispatch another workflow, or update a Git ref.

The source is the already successful diagnostic push run `49418759034`, attempt `1`, job `152113279043`, at commit `29384453c91365a9bc24896e9ce2f0caa3e99c28`. That diagnostic read the original failed transpose2026 run `49397953010` and artifact `16818827068`. Three ordinary dedicated whole-log reads returned the original tool error `Transport closed`; the completed diagnostic job remains successful.

## Exact operations

The controller reads the fixed source run, its attempt-1 job set, and its completed job log through the normal GitHub REST API. It follows at most three approved HTTPS log-storage redirects using fresh headers with no Authorization header. It never prints a token or temporary signed URL.

It verifies the complete downloaded log through EOF, every original protocol part, canonical base64, offsets, part hashes, whole role hashes, the start and completion frames, and the original failed product and artifact identity. The six selected paths remain exactly those in the unchanged 3,204-byte original diagnostic config, with explicit original absence where applicable.

Each complete recovered UTF8 role and the complete source job log are split at valid UTF8 boundaries into parts of at most 1 MiB. Only `POST /repos/TrillionniumFoundation/HeptaTorch/git/blobs` may create an object. Each whole part's Git SHA1 is computed before the POST; a separate complete `GET /git/blobs/<expected-sha>` must return the same bytes, size and identity. There is no API path that updates a tree, commit, tag, branch, ref, workflow, or run.

An uncertain POST is not replayed. Only a GET of its exact precomputed content identity may reconcile it. A clear 4xx rejection fails immediately, preserving the pending identity. A wall-time exception also stops without a late reconciliation request.

The final compact log supplies every part offset, byte count, SHA256 and actual Git object ID, plus whole-file identities and the original completion frame. Consumers must fetch all parts and recompute complete identities. The original 11,562-byte receiver then validates the restored original diagnostic log unchanged; no generated result is prefilled.

## Permissions and limits

The trusted same-repository push requests `actions: read` and `contents: write`. Write permission is used only for immutable content blobs. Whether an organization policy additionally restricts this token is an actual execution question; no successful POST is claimed in this draft.

The independent transport requires Linux CPython 3.12, isolated/no-site/no-bytecode/assertions enabled, a 512 MiB address-space cap, 300 CPU seconds and a 1,200-second wall alarm. The whole log is capped at 100 MiB, recovered original roles at 64 MiB, and the runner checks real free disk before download. Files are created exclusively in a new private runner-temporary directory.

The concurrency group does not cancel an in-progress run. GitHub may replace a pending run. No dispatch trigger is included.

## Evidence boundary

The original 2026 comparison failure remains a failure. The original 2044 failure and its skipped 217 steps remain separate. This transport neither grants numerical qualification nor changes either original product source. The original diagnostic controller and original comparison receiver are retained unchanged; this is a separate transport with complete source derivation and explicit immutable-object write permission.
