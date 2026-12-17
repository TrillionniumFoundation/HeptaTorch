# Complete official job log custody

This additive transport reader retrieves one explicitly pinned, completed GitHub
Actions job after the hosted log endpoint repeatedly returned `Transport closed`.
It verifies the run ID, job ID, exact source commit, workflow path and conclusion
both before and after reading the complete log through HTTP EOF.

Every original UTF-8 byte is divided into contiguous chunks of at most 1 MiB.
Each chunk is stored as an unattached Git blob in this same repository, and is
then fetched in full through the Git API and compared byte for byte. The final
manifest records every offset, size, SHA256 and actual Git object ID. The client
must retrieve every chunk and verify the whole log digest before interpreting
the original diagnostics. No sampled or filtered log is substituted.

The one-GiB limit is an explicit refusal bound; a larger response fails without
claiming complete custody. The complete original log, before/after official API
metadata, source and all manifests are also retained as a workflow artifact.
The GitHub bearer token is used only at api.github.com. The signed storage
redirect is validated and fetched without forwarding that credential.

The workflow requires contents write permission solely for creating Git blob
objects. The reader contains no tree, commit, branch, tag or ref mutation.
It neither executes archived source nor runs native code or Torch. Export
success does not reclassify any earlier failed run or qualify a HIA candidate.
The full public acceptance ledgers remain HOLD.
