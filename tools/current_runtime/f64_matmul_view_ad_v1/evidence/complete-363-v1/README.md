# Complete original records for the F64 matmul-view increment

This additive packet preserves the 24 source and summary files already
published at commit `4c73672568e7ef38910a9f2478af1d71d2cefdfb`, with their exact
bytes. It adds all 13 original gzip containers, complete member indexes,
process results, original input sources, and a verifier. The namespace README
remains unchanged. No compiler or tensor test was rerun for this publication.

The successful physical image `393661764a92a71e63155589a9f5f357e4146744fdcd0b459afd79daa09cde91`
passed the frozen 18 new matmul cases and all 345 older cases. Every successful
summary is compared byte for byte with its report inside the original archive.
Historical results remain separate: the preceding ab343 image passed 0 of 18,
the first build launch failed before compilation because its configured tool
repository lacked a required file, and the first compiled candidate passed
only 1 of 18. Both actual compiled candidates and both admitted source attempts
are retained. A failed process can have a successfully verified archive; its
original process status is never relabeled as a successful functional result.

Run `python3 -I -S -B verify_archives.py --package /path/to/f64_matmul_view_ad_v1`
from the namespace root. The verifier decodes every base64 part, checks both
encoded and decoded SHA256 values and offsets, reconstructs the exact gzip
container, then reads every regular archive member and verifies its complete
bytes, SHA256, mode, and population. `--restore /new/absent/directory` optionally
creates new regular-file copies. Restoring bytes does not restore an old
process, file identity, or physical qualification. `--report /new/report.json`
retains the complete verification result.

This packet qualifies only the declared tracked-view matmul domain and these
363 tests. Late enabling of gradients on an already-created view remains a
separate upstream semantic investigation; no experimental late-enable source
is included in the successful matmul image.
