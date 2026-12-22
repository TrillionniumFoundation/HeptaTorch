# Independent execution of the public cold-build entry

ROOT checked all six runtime input files against the shared publication source,
then executed the public `build.py` entry in a new directory. The complete
materialization, function-delta application and cold build completed in
19.2455667 seconds. All 31 fresh object files and the whole 14,458,880-byte
executable match the candidate. The source contains 3,852 functions across
31 units, and all fourteen original resource limits are preserved.

The final image SHA-256 is
`7a8ca50004adc92456114f9ad86c02588dab85afd1c818331166f35436bf156a`.
[`report.json`](report.json) records the actual phases and input identities.
[`records.tar.gz`](records.tar.gz) contains 49 complete original controller,
source-delta, manifest, compiler and linker records. It is 17,688 bytes,
SHA-256 `4b9a381047646642c564330d2d31efb7f071d817ad7afae9377ada5401f31ba6`.

The cold-build entry starts compilers and a linker. Numerical execution is
recorded separately in the
[final-client integration](../../../../../tests/python_l1_f64_v1/integration/README.md),
which uses this independently rebuilt image.
