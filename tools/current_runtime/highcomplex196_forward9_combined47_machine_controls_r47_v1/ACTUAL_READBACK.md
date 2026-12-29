# Combined47 actual machine and independent stack review

The actual `3b17c3b2b83a19f4f30a42ac2ccae03da5ad9d5b7ba26eeddbf074553592ee72` image passed complete original64 machine readback and a separate complete graph recomputation. The exact diagnostic physical110 index is `86453fec4ba190e92a73e65bd4c073211acfc996a37a4f39ef3251647392faa4`; its original static index is `45e70aa7b1cf695c61a01e69e3c50ca9c5f86e28cdce843c8eb929435699cf1f`.

## Actual results

| Check | Result |
| --- | --- |
| Complete machine reader | PASS, job `1a2c0218b27-49c7-117d3`, 8.686028311 seconds |
| Independent graph recomputation | PASS, job `1a2c027d52d-49c7-11920`, 0.162753714 seconds |
| Original compiler/linker records and products | All 65, bound to the actual fresh build |
| Original object and source units | All 64, all 110 physical source/client files |
| Decoded graph | 8,367 nodes, 28,191 edges, 263 dependency rounds |
| Complete per-function paths | All equal in the independent recomputation |
| Maximum stack path | 460,896 bytes |
| Stack including original 4,096-byte reserve | 464,992 bytes |
| Sum of all frame weights | 9,066,576 bytes |
| Image size and headroom | 16,769,024 bytes; 8,192 bytes below the original 16-MiB limit |

The machine reader reread every physical source, all 64 ELF objects, every compiler product and the complete reconstructed linker request and final image. It retained the original 14 limits and four complete computational blocks from the original reader. The separate reviewer used the original independent 3,076-byte topological graph algorithm, including every node, edge and per-function path. It did not call the original stack inspector or execute the native image.

## Reproduction records

The controls and exact forward/inverse adaptations are in this directory. `actual/` preserves the complete machine report, handoff, raw H launch/status/stream receipts and complete compressed proof. `independent/` preserves the original and adapted graph reviewers, exact request/launch, complete report, raw actual receipts and complete recomputed graph. The zlib/base64 envelopes retain the exact original compressed bytes and decoded identities. Raw object and native files remain on H and are pinned by the complete original build and machine reports; they are not separately embedded here.

`PREPARATION_DELIVERY_LEDGER.json` and the original `README.md` describe the historical preparation handoff before these actual executions. `ROOT_ACTUAL_REVIEW.json` and the actual records supersede their pending machine state.

The canonical196 result remains 192 matches and four error-diagnostic differences until the repaired clients complete a later actual run. Complete SOURCE and full3043 acceptance remain open. These machine checks apply to the exact source/client index above; a later client index requires explicit current-source binding.
