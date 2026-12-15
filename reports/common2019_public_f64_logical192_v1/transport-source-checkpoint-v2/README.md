# Indexed archive transport source

These additive helpers bind the complete archive V2, retain the original V1 source/checkpoints, use complete 6 MiB raw fragments and exact branch leases, and require every downloaded blob including zero-byte files to reach EOF and match SHA-256 and Git blob identity. Each helper underwent its explicit entire-source inverse and Python AST validation. The never-executed sealer V2 draft retains three obsolete archive paths; V3 corrects exactly those paths and is the selected sealer.

Only source validation and the archive itself have passed at this checkpoint. No raw Git publication, full remote download, transport sealer or final proof publisher execution is claimed here.
