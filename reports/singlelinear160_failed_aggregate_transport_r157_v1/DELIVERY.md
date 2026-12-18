# Complete assigned failed160 transport

All 23 assigned parts, 3 through 25, are complete. The fixed transport index is Git blob 8102e046884dcb887843e7a7de4db954e448cba5 at commit 7abb1ae35832c10e942404cd1853a0737a155b27. Filter its responses by COMPLETE_VERIFIED_CHUNK; every original response blob, full pin, offset, chunk SHA, length, next offset and EOF is present. All 11 failed reads are preserved separately.

The selected interval [196608,1667866) contains 1,471,258 bytes. Parts 3–24 have 65,536 bytes each; part 25 has 29,466 bytes and EOF true. The selected suffix SHA-256 is b2844e521bd386d1799466d205e819f4fe3e796e47c57c3c3617458cbb3785c6. This is not the complete gzip SHA. The coordinating reader owns parts 0–2 and the full gzip/90,748,439-byte report reconstruction.

The frozen local verifier actually exited 0. It checked all 34 original responses, 23 binary copies, complete contiguous offsets and all 60 unchanged local inputs. Full stdout is 279 bytes; stderr is empty. This verifier made no H requests and ran no native, Torch, observer or copy job. The earlier transport used individual readonly H binary_read calls. The original failed native160 run remains failed; no numerical or default-runtime qualification is granted here.
