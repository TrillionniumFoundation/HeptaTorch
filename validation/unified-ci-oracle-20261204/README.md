# Combined runtime hosted oracle admission

In pull-request run 47270103502 (head `1d6912be`, synthetic
checkout `4b5f6053`), the 848-function image built successfully but its
first selected suite exited 2 after 0.114 seconds. The complete official
artifact ZIP 15815022731 was reconstructed from its seven published
transport parts and SHA-256 verified:

`a28ae49ce603728914d82c6e51e51b77379f6766412e455037f5be84ece523f4`

The original suite invoked `/usr/bin/python3 -I -B`. Its stderr was
empty; stdout was a structured `NOT_RUN` with
`No module named 'torch'`. The original stdout SHA-256 is
`bf609c994fa7cea9094359394e42f381409c0fc887f547b5ef4197c6731c4d8b`.
No numerical result was reached by that hosted suite. A normal non-isolated
import in a separate workflow step does not prove that an isolated
interpreter can import the same installation.

The repair gives just the combined workflow its own virtual environment
and installation report from the locked distribution. It requires the
same isolated import mode before the combined cold builds; missing
Torch, wrong interpreter selection, user-site fallback, and import
warnings stop the job at setup. The original isolated qualification and
its eleven strict oracle checks are not changed.

On Dot, the recovered **hosted ELF** SHA-256
`64b1bd0f7683e1f9abc54fcf089b49480dd2868102f3fa62dddd20543a89cdcf`
ran the unchanged first qualifier with an isolated locked Torch virtual
environment: **648 cases**, **6,844 frames**, **21 state-preserving
refusals**, and **11/11 oracle checks**. The fresh report SHA-256 is
`20ab5b596598923bf5f8156b08b7d2e9e1c89f6cf206e3cd065e205d05954a48`.
The workflow YAML and edited Bash block were parsed; the same import
preflight passed with the existing independent Dot oracle. This recovers
the blocked suite, not the entire hosted matrix or full PyTorch parity.
