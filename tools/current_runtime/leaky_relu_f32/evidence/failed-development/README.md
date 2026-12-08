# Original LeakyReLU development failures

**These are failed or incomplete development runs, not a qualification of the
runtime.** The complete original files are retained before changing the native
view-backward algorithm or the observer input bindings.

The latest archived standalone attempt, `leaky-ci4`, built the complete
904-function candidate twice with 17 objects. Both builds had source SHA-256
`f902497f61647b642be30bc124608c6dfa2ffcd55dbb89833b9aac734bd4c428`
and ELF SHA-256
`2cb77509d89653054e6aa0c1c5046b60e3773b3af13c9773aff56045efb17c66`.
Its complete 2,220-case numerical matrix finished, including 1,110 backward
cases, and 23 additional controls finished. The second allocation-refusal
control recovered the identical request after a real allocation failure, but
the following backward operation on the 8,192-element gapped view exceeded the
original 120-second wire deadline. Process finalization then also timed out.
No complete qualification report was emitted. The 20 predecessor refusals and
remaining terminal control were not reached in this run.

The retained earlier trials include the signalling-NaN backward discrepancy,
the collision of an early wire selector with existing round operation 27, and
the original failed harness expectations. The final archived selector is
65537; successful finite cases from the earlier selector are not used to
qualify the preserved-round interface.

Three additional diagnostics preserve the same 8,192-element view with the old
898-function negation implementation, the unoptimized 904-function LeakyReLU,
and a direct 8,192-element leaf. Both view diagnostics remained CPU-active and
exceeded their separate 30-second diagnostic deadlines. The direct leaf
completed and matched the locked reference. These observations motivated a
native view-backward indexing repair; they do not replace the original
120-second resource-control failure.

## Complete archive

The archive contains **16,990 original regular files, 381,464,274 bytes**, plus
its internal manifest. It includes original HIA sources, all native object and
ELF files, expected tensor bytes, requests, responses, process output, control
records and the exact LeakyReLU driver sources used at this checkpoint.

The two parts concatenate to a 15,204,728-byte XZ-compressed USTAR archive:

```sh
cat failed-development.tar.xz.part00 failed-development.tar.xz.part01 > failed-development.tar.xz
sha256sum failed-development.tar.xz
```

The required archive SHA-256 is
`ebf652305b8a7593dd2acf83c5c3741c3b0d1a5b24baac655c0f728064c3ec21`.
Part sizes, individual SHA-256 values and Git blob identities are in
`failed-development-parts.json`. Every original file was checked against the
manifest for size, mode and SHA-256 after archiving. The full XZ integrity
footer was consumed, and a second deterministic archive generation was
byte-identical. The verification status concerns archive integrity only.

The original observer's incomplete dynamic-import pin closure is also not
retroactively promoted by preserving these files. Later admission repairs and
their new executions must be reported separately. This evidence closes no
complete PyTorch declaration, derivative or subsystem contract.
