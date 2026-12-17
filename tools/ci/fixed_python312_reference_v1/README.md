# Fixed CPython reference environment

The F64 workflow run 50147290167 reached the original reference installer but failed
during its actual Torch import. The copied reference executable was the fixed
CPython 3.12.3 ELF. The venv was created by the hosted CPython 3.12.16 controller,
so its base standard library and _ctypes extension still came from that toolcache.
That extension required _PyErr_SetLocaleString, which the fixed executable did not
provide. The original failure remains a failure.

This directory supplies a separate entry point. It retains the entire original
tools/ci/typed_leaf_hole2894_v1/environment.py byte for byte and invokes that
installer using /usr/bin/python3.12. It does not replace or reconfigure the outer
hosted controller, which the F64 source and physical-custody gates still require.

## Invocation

Run with assertions and isolation enabled:

    python3.12 -I -S -B tools/ci/fixed_python312_reference_v1/environment.py \
      --repository /absolute/immutable-reference-source \
      --prefix /absolute/new-reference-prefix \
      --output /absolute/new-reference-environment

The source repository must contain the same original fixed Python capsule,
dependency verifier, oracle lock and NumPy requirement. The original installer
is loaded from this checkout's sibling directory and must match all 8779 bytes
and SHA256 257c8c0517b1c1565c365358e28da1de1ffe8f2c3d9dab02bf926eb6dd2b196f.

The three output paths must be new, mutually independent paths outside the
immutable reference source. The wrapper writes its own records next to the
original output at <output>-bootstrap-admission. The original installer continues
to write its unchanged report at <output>/report.json.

## Actual preflight and installation

The wrapper first creates a new system-home probe venv and replaces only that
new copied executable with the exact 8020928-byte e50d468e... reference ELF.
It then actually imports ctypes twice: once with LD_LIBRARY_PATH removed from
the child environment and once with the caller's original inherited value.
Both complete results must be identical, use /usr/lib/python3.12, and identify
the same complete ctypes source and extension bytes.

The unchanged original installer then performs all seven original processes,
including fresh dependency resolution, direct-wheel hashed installation, pip
check, dependency provenance and real Torch/NumPy imports. Its own six-GiB disk
floor, fixed Python and Torch wheel identities, and all acceptance predicates
remain in place.

After installation the wrapper imports Torch again with the caller's inherited
loader environment. The actual private Python, Torch version and Git commit,
AVX2 and one-thread settings, and all three complete loaded Torch members must
match the fixed identities. The standard-library bytes must also equal the
preflighted inputs. A small float64 sum is only an import smoke operation.

The whole wrapper shares the original 7500-second F64 environment budget;
20 seconds are reserved for process-group timeout cleanup. Existing installation
subprocess deadlines are unchanged. No original numerical test deadline is
increased.

--preflight-only stops before installing packages. Its status is
PASS_ACTUAL_FIXED_PYTHON_CTYPES_PREFLIGHT_ONLY and does not claim a Torch import,
a new installation or any runtime qualification. Normal success additionally
requires PASS_FRESH_FIXED_REFERENCE_FROM_SYSTEM_BASE_AND_INHERITED_IMPORT and
the unchanged original successful environment report.

## Scope and retained evidence

The first desktop compatibility experiment actually created a separate venv,
loaded the exact fixed ELF with the system standard library, and imported the
three original fixed Torch members. All original input bytes were unchanged.
It reused an existing read-only site-packages directory, so it is explicitly
not a fresh pip installation or a complete private17467 environment qualification.

The complete new installation is a separate job and retains its own terminal,
all original seven process captures, actual pip reports and import records.
A running or failed attempt is not upgraded by the earlier compatibility result.
Likewise, this environment repair does not qualify F64, the HIA application,
Owner behavior, or a complete PyTorch rewrite.

The public source audit and actual compatibility receipts live under
reports/fixed_python312_reference_v1. The supplied independent source review
does not claim execution. Historical failures and later actual results use
separate paths.

## Source basis

CPython v3.12.3 Modules/getpath.py uses the venv configuration's home to locate
its base interpreter and standard library:

https://github.com/python/cpython/blob/v3.12.3/Modules/getpath.py

The v3.12.16 ctypes implementation refers to the private error helper involved
in the observed failure:

https://github.com/python/cpython/blob/v3.12.16/Modules/_ctypes/callproc.c
