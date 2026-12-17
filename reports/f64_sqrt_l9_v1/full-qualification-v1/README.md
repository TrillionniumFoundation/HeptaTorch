# Intel L9 sqrt: complete original numerical evidence

This increment contains all 19 complete original reports, losslessly compressed
as independent XZ streams: 271,045,738 uncompressed bytes. The original manifest
pins every compressed and original SHA256. `restore.py` checks every complete
stream, restores every byte, and verifies the preserved FAIL/new PASS boundary.
The original archive producer and its complete member readback are retained.

The explicit Intel L9 image has source SHA256
`e2002ecbe0bbfa316b3faa5a07f0575c8d74277474aa9452ce6dfed72385c660`
and ELF SHA256
`28c17552f610efd51bfc1c588b5e3d7309783f110d7a0f69dd0710ed65f82080`.
Its 2,505-function source, both cold builds, complete build reader and the
unchanged 51-case successor gate are published separately in commit
`4f4c6fbca7099436696f3cd3aae85c284b3cb146`. The old build-only checkpoint remains
build-only. This later increment records actual native execution and full raw
replay on that exact image.

The original Intel observation on the older AMD-profile image remains FAIL:
12 cases and 6,251 finite one-ULP differences. Its independent pure reader
successfully reproduced those differences with `numerical_qualified=false`.
All old AMD profile functions remain byte-identical in the successor source;
their previous CPU profile is not replaced or automatically requalified.
The separate exact-rounding diagnostic is retained as a diagnostic, not an
oracle and not a substitute for the fixed Torch profile.

The new actual execution and independent raw replay both pass all 51 cases and
236,978 words. Every observed word is identical: 174,900 finite nonzero values,
8 zeros, 4 infinities and 62,066 NaNs; NaN sign/payload/quiet-bit differences
are also zero. The original finite zero-ULP, signed-zero, infinity and NaN
predicates, case population and actual reference are unchanged. The replay
read all 723 recorded files and 1,810,300,864 logical Owner observation bytes,
covering 1,077 frames, 2,511 Owner observations and 4,296 checks.

The archive embeds complete reports, not the separate native raw case/Owner
directories or the installed reference wheel. Their complete identities and
readback are recorded by the retained original reports. Controller status and
complete stdout/stderr are included separately, alongside both subprocess
streams. The controller reports succeeded, exit zero and complete durable
output; each numerical subprocess also reports exit zero and both EOFs.

Restore from a fresh checkout using:

```sh
python3 -I -S -B reports/f64_sqrt_l9_v1/full-qualification-v1/restore.py \
  --output /absolute/fresh/sqrt-l9-originals
```

This finite profile does not establish complete PyTorch operator, derivative
or subsystem coverage. Numerical qualification does not transfer to a later
composed image. That image must run its own complete gates.
