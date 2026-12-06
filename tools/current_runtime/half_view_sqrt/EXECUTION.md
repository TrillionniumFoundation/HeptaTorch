# Executed direct Half square root qualification

The original successful full driver report is `execution.json`. All 193 files
from the run are published in the multipart `evidence.tar.xz` archive, including
both cold builds, every original process stream, oracle inputs and outputs,
native memory/transport observations, source controls and final reports.
`evidence-index.json` binds each part and every uncompressed member; the archive
was read back byte for byte before publication. Concatenate parts in index order
then read as an xz-compressed tar archive. Producer absolute paths in the reports
record the actual run; archive member names are portable relative paths.

The run passed 422 cases and 38,764 elements, 9,412 protocol frames, two mutation
controls and two real allocation refusals followed by successful recovery.
Source: `770b1751ba409238858ad0c36d6e5a2afabb993a4c8653d5c8ed160e61e3e3ad`.
ELF: `c4e55c92922b7e26b5d22db5e52c577ecc6f04aba8bc45352448807745246704`.
All sixteen application objects and the ELF matched between the two cold builds.
The 73 source mutation controls and all eleven locked Torch provenance checks
also passed. This is local execution evidence, separate from hosted CI.
