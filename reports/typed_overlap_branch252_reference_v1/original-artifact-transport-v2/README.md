# Branch252 artifact transport: exact raw-file capture correction

The original fixed Torch reference run **50251042279**, job **154986201490**, completed successfully with the original 252 cases and 756 backward calls. Its complete official ZIP remains fixed at **698,953,419 bytes**, SHA256 **8e8078fa2c1fd34ef9eee30fc00710ce63df86cf43bf7019ff76f5d21bf8e946**.

The first file-only transport, run **50257926347**, job **155009057470**, failed before any ZIP download. Its complete original log-read process has exit code 1, zero stdout bytes and exactly 99 stderr bytes. The error says the response contains terminal escape sequences and requests the documented `--allow-escape-sequences` option. This is an observed file-output refusal, not a numerical failure, permission denial, or timeout. The old source, complete failed artifact, all 37 original files, original terminal, streams and error stack remain preserved.

## Exact change

The new driver adds that one CLI option to exactly two already-authorized GET requests: the fixed original job log and the fixed original ZIP. Both outputs already go directly to newly created regular files, bounded by the original RLIMIT_FSIZE values. No response body is printed to a terminal. Metadata and quota requests are unchanged. All other function bodies and bytes are identical; the complete reverse transformation restores the original 19,010-byte driver.

The workflow changes only the three complete input-lock SHA occurrences and the one new unique push marker. Main-only triggering, read-only Actions and Contents permissions, one first attempt, 30-minute workflow budget, 20-GiB disk floor, original process timeouts, exact artifact identity, complete original reader and six-part preservation remain unchanged. No original reference, Torch, HIA or native test is rerun.

The GitHub CLI official documentation lists the raw-output option:
https://cli.github.com/manual/gh_api

## Actual local checks

The complete failed ZIP/TAR has passed all member bytes, modes, links, ZIP/gzip CRC, physical EOF and TAR ending checks: 69 entries, 37 files, 200,182 original bytes. Its independent failure reader verifies all three actual process requests and complete stdout/stderr, the original successful reference job metadata, and that no original ZIP or parts were created.

The corrected driver passed its complete source plan, all original deterministic small-file controls, the entire source reverse/forward transformation, and an actual ordinary Python byte-stream capture containing all 256 byte values plus ANSI escape bytes. A separate real file-limit overflow was rejected with its original process evidence retained. These are file/source checks and do not claim that the new hosted transport has run.

The failed 49,680-byte ZIP is saved in Library as `libfile_fde3_f-7295ef1dbd348191abda202a43f60ad1_8da960a3c0b48191a74898256d846263`. Returned version xattrs and the complete local archive readback were checked after creation. The original failed run is never relabelled as successful.
