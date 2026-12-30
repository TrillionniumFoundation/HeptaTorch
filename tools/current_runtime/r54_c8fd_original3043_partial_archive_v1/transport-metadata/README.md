# Failed matching-native archive: complete transport metadata

The actual 1043567-byte PAYLOAD_TRANSPORT.json was read in 16 bounded binary chunks from one exact version: 66306:102706398:1043567:1798612892544292431:1798612892544292431. All original MCP text bytes were persisted independently without reserializing their integer tokens. Every chunk length, offset, SHA and EOF was checked, and initial/final file_info returned the same full pin and version. Whole UTF-8 bytes match SHA256 4f4a91936f8483eecb01c12993da595d41c7aa91abd81df86418c7e83b66820e.

The complete metadata has 2979 page rows and 262 original part rows. Every name, original row field, digest format, page encoding length and contiguous decoded offset was checked against the actual REPORT and 137235763-byte payload identity. The last page contains 9523 raw bytes; the final part contains 396595 bytes.

This delivery is metadata custody only. No payload page or part was read, no 137 MB payload was reconstructed, and no payload hash or member decode is claimed. The original native run remains failed with missing final REPORT.json; all native/SOURCE qualifications remain false. There was no H process launch.

The frozen read helper is restricted to the 16 metadata chunks, two reads at a time. Batch checkpoints preserve the original MCP Git rows and exact version. The latest complete checkpoint links its predecessors. The original archive REPORT is referenced at Git 8208a54f0caec239a66a28833067f75335b23ff0 rather than re-created. Bulk transport remains paused by the root task schedule.
