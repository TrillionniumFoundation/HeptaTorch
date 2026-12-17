# Actual two-desktop cold image admission

The existing 2,831-function, 54-unit HIA image was admitted against two real
cold builds on desktop. The admitted image SHA256 is
`adc02834aa60a5402fa23c2fdea73389b5b1b0b1bab04bc398a0ed97567bcf15`.
The source SHA256 is
`b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963`.

The complete original readers checked 168 native artifact pairs, 110 original
inner tool processes, six original outer processes and 514 complete caller
inputs. The full 959,399-byte admission is stored losslessly as
`admission.json.gz`; its uncompressed SHA256 is
`681aa0ddfff8bc73282a11eba47bed84347975697e0bc07239d39a9455bf84ab`.
The exact 20,250-byte profile has SHA256
`e33555e76c7f33efb2e0424dbd835d88053102db8f8d0a16ac9890678f61bf4d`.

Both cold builds and their original process receipts remain unchanged:

- `/data/heptatorch-view2831-c10d/cold-desktop-v1`
- `/data/heptatorch-original35-root-c10d/cold-b-v1`

The read-only admission ran as durable job `1a2840c4a32-774e-2046`.
The authoritative terminal receipt records exit zero, complete durable output,
1,600 stdout bytes and zero stderr bytes. Both streams reached EOF. The exact
launch request includes all seven staged producer files, their complete encoded
bytes and the canonical source copy operation. `producer-inputs.json` gives the
published Git blob identities; the admission contains the complete original
source partition and build evidence, including the source-inverse implementation.

This is build and source admission. This reader did not execute the compiler,
Torch or the native runtime. It does not transfer numerical qualification from
another image. The original 35 gates and the full PyTorch rewrite remain open;
their explicit false qualification fields are retained in the full report.
