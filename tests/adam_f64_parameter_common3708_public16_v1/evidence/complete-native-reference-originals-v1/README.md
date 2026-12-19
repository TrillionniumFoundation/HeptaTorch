# Complete whole3708 native/reference original records

This package preserves the unchanged 42,492,110-byte original gzip (27e07d13…) and the complete 302,912,962-byte archive (3ce778b4…). It contains all763 original records and430 distinct blobs, including338 files per native consumer,38 launch/control files, both10-file fixed-reference outputs,28 paired-cold records and the full frozen aggregate. Restoring all records produces745,870,154 bytes. Every original byte, original mode and complete historical physical-identity record is retained.

The original945 transport chunks are indexed in the unchanged original792,343-byte index. For publication only, the same gzip bytes are repartitioned into71 files, each at most800,001 bytes. No gzip recompression occurs. prepare.py checks the complete fixed gzip, reconstructs the full original index and all945 original text/decoded chunks, and verifies every old chunk pin. restore.py then verifies gzip CRC/EOF/no trailing data, whole raw SHA, all430 complete blobs, all763 record mappings and all restored file bytes/modes. Both stages have actually passed on Primary. The archived historical identities are evidence of the original H files, not claims about newly created Primary inodes.

Run with an isolated ordinary Python:

    python3 -I -S -B prepare.py --package /absolute/path/to/this/package --output /new/transport-root
    python3 -I -S -B restore.py --index /new/transport-root/index.json --parts /new/transport-root/parts --output /new/restored-root

The readback producer7e7a and every recovery receipt are preserved. Eleven read/transport errors remain recorded; missing chunks alone were retried. No Torch observation, compiler, linker or native consumer was reexecuted for this archive. Full F32/F64 strict16 results remain in their separately frozen complete strict packages. This restoration grants no additional numerical scope or current environment identity qualification.
