# Complete fixed scan480 reference originals

This packet preserves all ten original files from the one completed reference job `1a2900fd892-774e-9b57`, including both complete environment custody reports, the fixed mathematical observations, the original process request and both original streams. The cases are the independently frozen 240 cumprod and 240 cumsum cases. The reference contains 5,976 snapshots, 928 successful backward calls and 16 genuine Saved-version errors.

The archive is represented by 44 lossless base64 transport parts. The archive producer verified all archive members and reread every original file. The client independently checked every complete transport part and the whole compressed archive. Its initial transport verification did not decompress the archive; independent recovery is reported separately when executed.

Run `python3 recover.py --output /new/empty/directory` from this packet to validate every chunk, Git blob, whole compressed stream, gzip CRC/EOF, tar census, all original bytes and modes, and complete before/after custody equality. The script restores originals without importing Torch or running a native runtime. No older reference is resampled. The original35 and Owner-table gates remain open.
