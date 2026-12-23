# Exact cumulative discovery word for the original F64 protocol16

The original worker requires the exact standalone feature word (0x48544331 << 32) | 4128. This component changes that one literal to the exact composed feature word (0x48544331 << 32) | (2003 | 4128), which equals 5211864546506971123. It preserves the complete original worker, plan, and 0/16 predecessor report. All 16 malformed requests, exact status predicates, full raw owner rollback, complete eight-table / 84-word cleanup, and literal wire/raw replay remain byte-for-byte in the derived worker. The full program inverse is checked on every invocation.

Run in a new output directory:

python3 -I -S -B run.py --client /absolute/client --binary /absolute/heptatorch --expected-image-sha256 SHA --output /absolute/new/output --inputs-sha256 INPUTS_SHA

The client and image are explicit inputs with complete byte and nine-field custody checks. No native source or client source is modified. Future additional feature bits require a separate explicit derivation; this entry does not accept arbitrary extra capabilities. Original raw failed traces remain at the recorded predecessor path; the complete original request/report are included here.
