# Explicit operator-inputs-gc-775ed profile

This is an optional build, installation and Python entry for the combined HIA
candidate. The repository's existing `all` and `current-runtime` targets continue
to select current800. The root `heptatorch.values` package, the old installer,
the full-acceptance ledger and the existing qualification workflows are unchanged.

The profile name is `operator-inputs-gc-775ed`. Its source contract fixes the
complete 14,696,970-byte runtime to Git blob
`775ed658a4e089c07c87319302018fee264f2f42` and SHA-256
`7b72a21b16ac1bb7b762280b35a8b0605b85f2d124fdaa6beca463596e771e7c`.
The accompanying 71 source files, 53-unit manifest and all 14 Python client files
have complete individual identities in `input.json`.

## Build and install locally

Use Linux x86-64 and CPython 3.12. The build recovers the original pinned HIA
compiler and linker; it does not select a compiler from PATH or download a Torch
wheel. It needs a separate, detached clone of this repository at
`fbacd3681ba12533e41ee1aba2cfc664490a526b`, with the complete 68 retained input
files declared in `input.json`. This must be a clone with a real `.git/HEAD`
file, rather than a linked Git worktree.

One way to create that source carrier is:

~~~sh
git init ../heptatorch-retained-fbacd
git -C ../heptatorch-retained-fbacd remote add origin https://github.com/TrillionniumFoundation/HeptaTorch.git
git -C ../heptatorch-retained-fbacd fetch --depth=1 origin fbacd3681ba12533e41ee1aba2cfc664490a526b
git -C ../heptatorch-retained-fbacd checkout --detach FETCH_HEAD
~~~

From the current continuation checkout, run:

~~~sh
make operator775-python-source
make operator775-build OPERATOR775_RETAINED_ROOT="$(cd ../heptatorch-retained-fbacd && pwd)"
make operator775-read
make operator775-install
make operator775-functional
~~~

The default output directories are siblings of the current checkout:

| Variable | Default directory | Contents |
| --- | --- | --- |
| `OPERATOR775_OUTPUT` | `../heptatorch-operator775-build` | Complete recovery, source, both builds and receipts |
| `OPERATOR775_INSTALL` | `../heptatorch-operator775-python` | Small Python facade and the complete installation readback |
| `OPERATOR775_FUNCTIONAL_OUTPUT` | `../heptatorch-operator775-functional` | Three ordinary public cases and original transport evidence |
| `OPERATOR775_PYTHON_SOURCE_OUTPUT` | `../heptatorch-operator775-python-source` | The 21 finite import/factory SOURCE controls |

Build, install and functional outputs must be fresh directories. The build output
must be outside both source checkouts. Installing does not add files to the
verified build output or relocate its receipts. Keep the current repository,
retained clone, build output and installation at their recorded absolute paths.
The full reader checks those original files again whenever the profile is opened.
A moved profile must be rebuilt or reinstalled against valid complete evidence.

The direct build/read command is:

~~~sh
python3.12 -I -S -B tools/current_operator_profile_v1/build.py \
  --mode build --profile operator-inputs-gc-775ed \
  --repository "$PWD" --input "$PWD/tools/current_operator_profile_v1/input.json" \
  --input-sha256 c95c05001e3100f75a4d7c8ed902862737b7569b2f9e88a1a60b5b3d86cf30f2 \
  --retained-root /absolute/retained-clone --output /absolute/fresh-profile
~~~

For a stopped readback, change `--mode build` to `--mode read` and omit
`--retained-root`. The original retained path comes from the complete receipt.
Installation uses:

~~~sh
python3.12 -I -S -B tools/current_operator_profile_v1/install_python.py \
  --repository "$PWD" --profile-root /absolute/completed-profile \
  --output /absolute/fresh-installation --profile operator-inputs-gc-775ed
~~~

## Use the installed public package

Add the independent installation directory to Python's import path explicitly.
Importing the facade starts no native process.

~~~python
import sys
sys.path.insert(0, "/absolute/fresh-installation")

from heptatorch_profiles import open_profile

with open_profile("/absolute/fresh-installation",
                  profile="operator-inputs-gc-775ed") as profile:
    api = profile.api
    with profile.session() as session:
        x = session.tensor([2.0], dtype=api.float32, requires_grad=True)
        loss = x.square().sum()
        loss.backward()
        print(loss.item(), x.grad.tolist())
~~~

The loader imports the 14 original client files under a unique private package
name and permits their one original `nn.functional` alias. It closes its sessions
before unloading that namespace. `session()` always passes the complete binary
SHA-256 from the freshly revalidated build receipt; callers cannot substitute a
different executable or expected hash through that factory. The facade does not
replace an existing `heptatorch` or `torch` import.

The stable reader API is:

~~~python
read_profile(repository, input_path, input_sha256, profile_root,
             profile="operator-inputs-gc-775ed")
~~~

Its full JSON-native return includes the actual binary path and three identities,
the actual client root and all 14 file identities, all build checks, the complete
original `PROFILE.json` value and explicit limited qualification fields. The
installer records that entire result. Every `open_profile` replays the full
reader and compares the complete result, including all original physical inputs.

## What the producer verifies

The producer first recovers and checks the original 70 source files and 14
hardsigmoid client files. It derives the runtime through the complete fixed
6fa → 71ece → acb9 → 775ed sequence, with complete function replacements and
full inverse checks. Ten separately pinned overlays and the derived aggregate
form the final 71-file tree. The selected public client14 is a separate physical
tree; it is not confused with the original recovered client or embedded source
helpers.

The unchanged builder parses all functions, ownership, imports, exports and
module dependencies and enforces all 14 original limits. The new profile checks:

| Property | Required complete result |
| --- | --- |
| Runtime functions / blocks / instructions | 4,230 / 43,453 / 199,759 |
| HIA modules | 53, in the fixed manifest order |
| Each fresh build | 53 compiler processes and one linker process |
| Two builds | 108 actual stopped tool processes |
| Each product set | 57 complete products; 114 physical instances across both builds |
| Product comparison | Every corresponding complete byte sequence agrees |
| Original objects | All 45 declared unchanged objects match their original identities in each build |
| External call / relocation total | 22,463 source call sites and actual physical relocation entries in each build |
| Source and client files | All 71 source and all 14 public client files retain their exact identities |

Every supervisor receipt, complete stdout and stderr, tool result, object,
executable and output file is retained and read back after the relevant process
has stopped. The original recovery-parent 2,040-second, recovery-driver
900-second, source 600-second, cold-builder 330-second and individual-tool
120-second limits remain intact. Reports use the explicit 64 MiB complete-report
contract; the complete output-tree bound is 1 GiB.

This entry provides physical derivation and build identity. It does not claim to
reexecute the old 506 functional SOURCE outputs. The separate Python controls
exercise 21 finite import and factory cases. The supplied functional script uses
the actual installed package for three ordinary cases: F32 square/sum and default
backward, F64 square/sum and default backward, and F32 selected-leaf backward. It
checks exact finite values and gradients and reads the original native transport
files after clean process exit. It does not execute Torch or replace the existing
28/46, 35/48, 168 or four-family validation populations.

## Qualification and experimental behavior

Publishing these files does not record a successful execution. The new workflow
must produce its own actual build, installation and functional results. Historical
SOURCE or native results from other images are not transferred by a source hash,
profile name or successful import. Full PyTorch acceptance remains unchanged.

The GC change has explicit behavioral differences from its source ancestors:

- Object statistics based on `nextnode - 1` become zero after eligible reclamation.
- The first implicit zero-boundary reset changes the reset-counter observation.
- Certain dead positive reset requests change from error 6 to error 7; nonzero-boundary states are not reclaimed.
- Fresh raw node IDs differ after reclamation; public handle generations and creation counter 120 are preserved.

This profile does not grant general protocol compatibility or new protocol/memory
testing coverage. Fixed historical unresolved/counterexample declarations remain
in the source input for provenance; the current workflow result is reported
separately. The public finite functional result never rewrites the profile's
limited qualification object.

## CI and failure retention

`.github/workflows/hia-current-operator-profile.yml` checks out exactly the
declared current and retained files. Before importing project code, an inline
stdlib-only preflight checks every full identity and compiles every complete
Python input. The workflow then runs SOURCE21, build, independent readback,
installation and the three supplied ordinary functional cases under the original
process supervisor.

These five new outer stages have fixed limits of 300 / 4,200 / 600 / 600 / 600
seconds. Their 6,300-second total fits inside the new 6,600-second controller
budget. That aggregate budget does not alter any original inner limit. The job
has a fixed 150-minute cap; checkout, preflight, emitter and artifact steps have
their own finite bounds.

One shared 2 MiB console budget reserves an index for every declared role, then
prioritizes the complete functional report, all three original case reports,
all three original transport reports, read/install summaries and original failure
fields. Larger SOURCE/build reports may be index-only on the console while their
complete files remain in the always-retained artifact. Binary traces remain
complete in that artifact and are read in full by the functional script. No
additional `cat` emits uncapped stage streams.
