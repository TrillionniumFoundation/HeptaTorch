# Complete scalar-reduction to view custody

This packet completes the raw H custody for implementation commit `5d2ecdffa4c383542c9e66628cc92ee4a38b3651`, integrated on main as `6c281d951a2609316610dc692f02bc7b38c04b6a`. It changes no HIA or binding file.

The final source is `fe23dd90085c92bdc170290c978b6c5b6a85de5eef4e3719843a3668d0507141`; its newly compiled native image is `4facb8fadd6a3c128172c1a3f298461c08b142d16937af183e5a18b75016a6ef`. Eleven complete old function bodies and four new helpers implement tracked F64 scalar sum/mean to unsqueeze/reshape/as_strided, including scalar broadcasts in the backward chain, exact parent relationships and private lifetime handling. The projected count is 3,752, external calls 32,482/32,768, and all 14 original compiler/linker limits are unchanged.

## Original attempts and finite results

The archive includes prior preparation/compiler failures and the d200 candidate, which compiled and passed the prior 209 tests but failed all six new cases. Those failures remain failures. The final v4 run contains all 32 successful compiler/linker processes and the unchanged 41 mean + 168 prior regression + 6 new scalar-view cases, all 215 passing on the new physical image. Independently published root canonical74+18 and peer8 observations are separate scopes and are not silently added to this archive population.

All 3,996 logical original files, 465,264,634 bytes, are recoverable. Deduplication stores 1,553 unique complete bodies, 174,965,569 bytes, with exact logical paths and original modes. The XZ archive is 37,101,216 bytes, SHA256 `90b9450aa19554e5ff9df5aa68387fc928664a76aa71c9d543eba7d13a317095`. The original index is 2,169,311 bytes, SHA256 `1c8ff216f6e0d4c822d51bc0be61e2303e70ae53c236dbbcc7427eea68e197e3`.

## Read or restore

```sh
python3 -I -B verify.py --package . --output /new/scalar-view-custody-check
python3 -I -B verify.py --package . --output /new/scalar-view-custody-restoration --restore
```

Use a new directory outside the package. The reader checks every public file, all 97 groups and their original 773 base64 parts, a single CRC64 XZ stream, the full USTAR stream, index and complete unique bodies, logical byte counts and modes. It reconstructs every complete H/Git SDK response from the lossless line dictionaries. The optional restoration writes and rereads all 3,996 files as new physical identities. Original physical ledgers remain historical; they are not assigned to new files. No native execution is performed by this reader.

The producer compared every dictionary reconstruction with the entire original transient SDK string, including all full H reads and Git content readback. The archive sealer reread every source file and all bytes after compression. All known failed transport probes are kept separately, with the source-version rounding mistake distinguished from a real file mutation.

Source33, original35, default-runtime and full-PyTorch qualification remain false. The earlier small implementation packet remains immutable; its then-pending raw-custody statement is historical, and this packet supplies the complete raw custody.
