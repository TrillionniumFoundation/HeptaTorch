# Complete retained F64 gradient-layout custody

This packet completes the raw custody for implementation commit `150fca0cc8fd72730887673c68ef382b1295436b`, integrated on main as `8f89f72dcf6ebabb98727ec3111e2062853993ec`. It changes no HIA or bindings.

The fixed successor source is `f65b71ebf815c7597bf733483febae06db71526a4d674e25ecbf478ce2e20903`; the cold native image is `3274a6f49c9a7ce08297bfba68de6831f93a8c2dd11decd352b2eb70ba1f25e2`. One exact call in f64clonejoin_previous_backward changes retained-output accumulation from f64ad_accumulate to the existing f64binaryad_retain. The leaf branch, 3,752 projected functions, 32,482 external calls and all 14 compiler/linker limits remain unchanged.

## Recorded outcomes

The old 4fac native passed 3 of the frozen 4 layout observations. F64 transpose-clone retained output.grad had strides [1,3] while fixed Torch 2.15.0+cpu returned [2,1]. Both full repeated-backward observations, all values, seeds and metadata are retained. The fresh 3274 image passed all 4 layout cases and the existing 41 mean + 6 scalar-view + 168 regression cases: 219 tests on this physical image, after 32 successful compiler/linker processes. The four complete successor observations match the independently executed fixed Torch observations. No native process is rerun by this reader.

The CAS archive contains all 1,746 logical originals, 153,107,892 bytes, represented by 1,070 unique bodies totaling 90,601,715 bytes. It includes complete source, build products, requests, process streams, case traces, before/after identities and the old failing baseline. The archive is 10,237,640 bytes, SHA256 `3234584927ab44874aee5cc9943fa5e28472da722fe364b0ebae78e61b9ff1c8`.

## Read or restore

```sh
python3 -I -B verify.py --package . --output /new/retained-custody-check
python3 -I -B verify.py --package . --output /new/retained-custody-restoration --restore
```

Use a new output directory outside this package. The first command verifies every public file, all 27 grouped payloads and their original 214 parts, the single CRC64 XZ stream, the entire USTAR stream, the exact index, every unique content body, all logical byte lengths and modes, and all complete H/Git response records. The second also restores all logical files to new physical identities and rereads every byte and mode. Historical physical ledgers remain historical; they are never assigned to newly restored files.

Each SDK dictionary reconstructs the entire original transient response string from exact public payload lines. Its template, occurrences and original string byte count are recorded. The producer actually compared the restored string with the complete original string before dropping the redundant in-memory copy. This does not claim that transient strings had filesystem identities.

The archive does not include the separate scalar-view peer8 or root92 runs. Those are distinct published packets. Source33, original35, default runtime and full-PyTorch qualification remain false. This packet preserves the previous implementation README and its then-pending-custody statement by linking that immutable commit rather than rewriting historical evidence.
