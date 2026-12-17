# Fixed reference Python bootstrap in the F64 controller

The complete run 50147290167 passed its original33 source gate and public192
context checks, then failed during the original fresh-reference Torch import:
the fixed CPython 3.12.3 ELF was paired with the hosted Python 3.12.16 standard
library, and _ctypes required an unavailable _PyErr_SetLocaleString symbol.
The original failed run and its full artifacts retain that failure.

The controller now calls tools/ci/fixed_python312_reference_v1/environment.py.
That helper is fixed as a complete 17,239-byte input with SHA-256
d5b098d855935973c33927d2af1dbbb2f4beddc744554dd03c52b97ab62f0584.
All original18 fixed inputs and the original 7,500-second reference-environment
stage remain unchanged. The outer original33 Python3.12.16 executable and paths
are also unchanged. Only reference bootstrap and installation children use the
system Python base and the helper's explicit loader policy.

The controller requires the helper's complete non-preflight admission, actual
ctypes and Torch imports, all seven original installation processes, unchanged
original sources, and exact linkage to the entire original environment report.
It then executes its original fixed-interpreter, wheel, source and F64 checks.
The helper's complete result is a bound input, not a replacement numerical PASS.

The exact controller inverse, original input index, executed controls, receipts
and complete logs are retained here. Four positive source/contract checks and
16 refusal controls passed. They are counterfactual contract tests; they do not
claim that this revised F64 controller or the full F64 population has executed.
The first pure-source control attempt named the target function main rather than
run; its failed original log and exact script are retained separately.
