# Original native80 archive: complete middle segment

Parts 77 through 99 were explicitly transferred from the head-recovery task after it confirmed that none of those reads were in flight. All 23 original successful H responses and three failed transport responses are preserved byte for byte. The original file version, archive identity and 65,536-byte chunk size are unchanged.

The independent pure Python verifier actually ran once and returned exit code 0. It checked every complete raw response against its SHA-256 and original Git blob SHA-1, strictly decoded base64, checked every chunk hash and original offset/next-offset/version/size/EOF, verified the exact 1,507,328-byte range from offset 5,046,272 to 6,553,600, and re-read every complete input unchanged. All middle chunks have 65,536 bytes and their EOF is false. No network or child-process attempts were made by the verifier.

verify_middle.py is derived from the complete frozen tail verifier with a complete original/effective source and reversible explicit range/schema/output edits in whole-verifier-inverse.json. Code, index and request were full Git POST/GET frozen before the pure data execution. The original native, Torch reference, replay and observers were not executed or restarted.

This segment joins the independently recovered head parts 0..76 and fully verified tail parts 100..192. Its proof does not claim to decompress or verify the whole archive, the full tar file census, physical Owner images, or numerical behavior. Those checks require the assembled 193-part archive. No qualification is transferred from fe365 / eca371 to another source/image; full PyTorch rewrite completion is not claimed.
