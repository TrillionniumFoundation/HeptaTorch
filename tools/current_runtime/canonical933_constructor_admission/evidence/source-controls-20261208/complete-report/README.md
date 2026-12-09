# Complete constructor source-controls report

This capsule preserves every byte of the original 145,544-byte report, SHA256 `cfcf9a5ce8afa54af39dbae48f43c0b4af85f67058d47a86371b1c00ae5c3b2d`. The prior summary remains a summary; it is not used as the full report.

Run `python3 readback.py --directory .` to verify the complete base64 payload, exactly one complete XZ stream, the full restored JSON bytes and their fixed digest. To save those verified bytes, run `python3 readback.py --directory . --output /existing/directory/restored-source-controls-report.json`. The output file must not already exist. Only Python standard-library modules are required.

The historical report records 23 source rejection controls, 27 unchanged HIA bodies, and actual 933-source/17-object build admission. It records zero new current35 numerical cases and no native or Torch execution. This reader does not rerun the controls or any numerical test. The earlier v4 current35 failure and the prior publication-v1 summary remain unchanged.
