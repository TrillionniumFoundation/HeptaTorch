# Complete typed3104 failed-run recovery

The original run [49912204253](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49912204253) remains **FAIL**. Its original native report records **2,924 completed cases and 182 completed session reports**, then failure in case `typed-triangle-2924-depth-5-r37-mixed-1` at `create-view8`: actual status 7, expected 0. The full population remains 3,104 cases / 194 sessions.

Recovery [49952578555](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49952578555) completed successfully on `d453aec5eef29f9a53ee13e29d9520051408ba7f`. It authenticated the complete original 3,441,577,965-byte ZIP and all 382,306 TAR members, including all selected original files through EOF. Recovery success qualifies this byte recovery only.

## Complete original data

[complete-recovery-manifest.json](complete-recovery-manifest.json) binds all fourteen chunks of the **13,961,749-byte official recovery job log**, all **5,259 unfiltered JSON records**, all **5,257 diagnostic records**, twenty-eight complete reconstructed original source/report/reference text files, and the complete **1,749,136-byte recorded pre-failure Owner**. Its official log SHA256 is `f2645c80fe42b653df41b165d203d3824da888884986d46e74a758dfe33c1f17`.

The 14 MiB log exceeded the connector's single-response log path. The successful [official log export run49955488837](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49955488837) read the entire original GitHub job log, wrote bounded unattached Git blobs, and read every whole blob back. Root then independently fetched and joined every blob, checked every byte offset and chunk hash, and reproduced the whole original hash. These same blobs are now ordinary files in this directory. The exporter did not change a branch, tree or commit.

## Actual depth diagnosis

[readonly-prefailure-depth-observation.json](readonly-prefailure-depth-observation.json) records source-derived read-only decoding of the original Owner. The failed scoped217 request uses opcode 2300 / action 11 and public parent handle 73031221261. That handle resolves to descriptor 1785, whose actual metadata has **depth 8**. All eight metadata edges descend through descriptors 1785, 1784, 1783, 1782, 1781, 1780, 1779 and 1778 to leaf 1773. Every edge binds its stored descriptor and parent incarnation and the same leaf. All share Storage 55868129283 and Version 55884906497; the leaf has rank 37, dtype 5, 68 elements, zero offset and 136 storage bytes.

The complete original `cross217220_attach217` function rejects a parent whose depth is not less than 8. The recorded request would create depth 9; its complete actual response contains status 7. [original-complete-depth-functions.hepta](original-complete-depth-functions.hepta) preserves all four recovered original function bodies, each checked against the complete original runtime source. The source observation identifies the obsolete bound; it does not execute the original full Owner verifier or manufacture the missing post-failure Owner.

The separate scope64 candidate and full regression were published in [ca2c2f2](https://github.com/TrillionniumFoundation/HeptaTorch/commit/ca2c2f29ae0abbc070c7354d09a0d6dcea9bf6fa). Its actual [run49957146730](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49957146730) and the dedicated depth64/depth65/singleton boundary route must qualify their own fresh images. This recovery assigns neither runtime credit nor public PyTorch acceptance.

Public acceptance remains **HOLD: 0/2590 native declarations, 0/688 derivative declarations, 0/17 complete subsystems**.
