# Official fresh 2711 run and preserved original artifacts

The official [run 49958363739](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49958363739), attempt 1, completed successfully at commit `ea56d25b6323844332f19624de11d149e328d29c`. It rebuilt 2671, 2678, 2699 and 2711 from their complete cold build chain, captured fresh fixed Torch references, and executed the original 8-case and 300-case native and pure gates. The complete original artifacts are saved in Library under the exact filenames and hashes in [hosted2711-transport-v1.json](evidence/hosted2711-transport-v1.json).

The native result remains the bounded F32 direct-leaf clone extension described in [NATIVE2711.md](NATIVE2711.md): rank 5 through 64, at most 256 logical elements, overlapping and non-singleton zero-stride leaves, and both clone formats. The retained-view protocol keeps its previous non-overlap admission rule. This run does not qualify all original 35 groups or complete a PyTorch rewrite.

## Actual hosted execution

The final source is `d4f5fc7d5729fd8928d3ebf955eae970a51a0ebc7a8037ac1ddc8792ff47ed53`; the ELF is `56f847253bbac1256714b503accb8465f25021ba073bf3b0d74aa45a2861c39d`. These match the independently qualified local 2711 image. The final native build has 52 fresh units and 60 portable inputs. The coordinator records 19 executed stages and captures all 338 initial sources, including the 27 frozen original implementation and gate files.

| Original population | Fresh Torch calls | Native sessions | Frames | Owner observations | Backward calls | Pure logical Owner bytes |
|---|---:|---:|---:|---:|---:|---:|
| 8 counterexamples | 40 | 16 | 240 | 320 | 32 | 223,687,680 |
| Full 300 recipes | 1,500 | 600 | 9,000 | 12,000 | 1,200 | 8,388,288,000 |

The hosted reference collectors used Torch 2.15.0+cpu, AVX2 and one intra-op/inter-op thread. The complete original wheel, fresh installation, observations, process streams, cold source/object products, native Owner data and pure reports are in the archived evidence. The original reports retain their own conservative qualification flags.

## Full transport and Library custody

The six original provider ZIPs total 600,532,640 bytes. Their raw parts reassemble the 586,997,756-byte original gzip/PAX archive with SHA-256 `0946ba16f47f61c3497bd0e79138e8d14cd5a0137369f309fa88ff214aa0879e`. The separate official receipt ZIP is 2,260,105 bytes.

An independent bounded reader actually consumed all six provider objects and all 46,517 PAX members: 41,504 files and 1,653,235,900 original file bytes. It checked every complete provider SHA, ZIP member CRC and EOF, raw part and concatenated archive hash, PAX file hash and mode, literal link, gzip CRC and EOF. This pass took 162.93 seconds; its outer process completed with exit 0, empty stderr and both stream EOFs. The packager excludes the working `HeptaTorch` checkout while retaining the complete initial, preflight and coordinator copies of all 338 execution sources. The entire fresh oracle installation is retained.

All six original ZIPs and the receipt were then saved to Library. Each saved version was independently materialized, compared byte for byte with its original, and read through all four ZIP members, including member modes and CRC/EOF. Actual Library version and identity xattrs were checked on both copies. Seven separately saved `IndependentReadback.json` files record those checks. After the execution host became unavailable, the complete JSON contents of all seven proofs were retrieved through the Library API and matched their previously recorded byte counts and SHA-256 values exactly.

The large original and independent ZIP caches were retired one pair at a time, after saving each readback proof and rechecking the exact file hashes, modes, device/inode identities, timestamps, xattrs and visible open descriptors. This left the saved Library versions intact and avoided retaining six second copies in tmpfs. Four older, independently saved local 2711 archive/index cache files were also retired under the separate recorded authorization. Current source, builds, references and gate reports were retained.

## Preserved limitations and interrupted auxiliary work

A supplementary local program to reconcile all 19 stage reports was terminated with tool exit 137 before it produced a final report. Both captured streams were empty, and the execution environment was subsequently reported offline. The termination cause is not inferred. No successful auxiliary reconciliation, new native execution or local reexecution of all numerical predicates is claimed for this interrupted program.

The full PAX readback had already passed and all seven original artifacts and their seven independent readback proofs had already been saved. The 394,641-byte auxiliary PAX report was observed with SHA-256 `8ea4f3aa800f987ab1d55999d3ff21a5c8086f0603d8c1e361562ca63af97054`, but was not separately uploaded before the host interruption. Its complete original evidence is recoverable from the saved official ZIPs; the public receipt distinguishes the durable originals from that unavailable auxiliary cache.

One earlier cache-cleanup helper attempt encountered a `KeyError` because a single-file Library create returns one operation record while a batch create returns a `results` array. No file was deleted by that attempt. A separate, completely reversible decoder revision accepted both actual response shapes and preserved every file and member predicate.

The later trigger-only commit `21c07095fefa06ef3d430cb6654214c215a858a6` narrows push paths to the 39 literal execution inputs. It leaves every one of the 19 workflow stages unchanged. These result documents do not trigger another run.
