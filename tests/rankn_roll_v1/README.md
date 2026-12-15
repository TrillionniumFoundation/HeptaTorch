# Frozen native roll228 checks

`cases.py` defines all 4602 deterministic input recipes. The canonical
population SHA-256 is
`c254082feb64c23ca68264249eb4f7ab8caa490c9242244441f18d45d12288be`.
Input-only JSONL emission imports neither Torch nor the native runtime:

```sh
python3 -I -S -B tests/rankn_roll_v1/reference.py \
  --emit-cases build/roll228-inputs-new.jsonl
```

The roles of the executables are separate:

| File | Purpose |
| --- | --- |
| `model.py` | Analytic result and refusal predictions derived from fixed official source; no actual Torch claim |
| `native.py` | Send every recipe to the real HIA ELF and observe complete public replies and physical Owner state |
| `controls.py` | Protocol/handle/AD/profile controls, complete late-error rollback and actual allocation failure/recovery |
| `reference.py` | Execute actual fixed Torch without importing the analytic model or native implementation |
| `reference_rows.py` | Admit the entire original actual observation set, unchanged producer sources and complete wheel custody artifacts |

Build and run commands are in the runtime module README. All output paths
must be new. `native.py --limit N` is diagnostic only; it omits the full
controls and resource group. A real comparison requires an actual reference
directory via `native.py --reference DIR`.

## Result classification

The analytic population has 3060 successes and 894 ordinary argument refusals.
Another 648 calls are refused by the native profile because the fixed CPU
expression `size - shift` would overflow signed arithmetic. These calls are
recorded as `expectation_kind=native_representation`. A reference collector
still records whether actual Torch succeeded or failed for each one.

An actual differential report must therefore distinguish 3954 accepted-domain
comparisons from 648 native profile refusals. It must not report 4602 exact
Torch comparisons, or reinterpret actual out-of-profile successes as upstream
errors. The fixed corpus does not include mixed invalid-dimension and
overflowing-shift cases. Future corpus changes must preserve independent
domain classification rather than deriving it only from an analytic exception
category.

The complete control census is 150 protocol/handle refusals, 12 late-error
transaction rollbacks, 32 explicit AD refusals, three separate native profile
boundaries and one successful exact flatten-dimension boundary. The latter
uses Bool so its entire 262144-byte result plus headers fits the wire's 1 MiB
response bound. Each of six additional children has a verified 20 MiB address
space limit, experiences a real output allocation failure, then copies and
reads all 4096 values of a small result in the same process. Every child
releases all Tensor data, Version and private geometry owners.

## Required receipts

A full analytic run must have `PASS_NATIVE_ROLL_ANALYTIC_CASES`, `smoke=false`,
4602 cases, all controls and all six resource recoveries. An actual comparison
must instead have `PASS_NATIVE_ROLL_ACTUAL_DIFFERENTIAL`, an admitted original
reference receipt and `actual_torch_comparison=true`. The collector requires
the original pinned wheel and records all 12567 immutable installed member
identities before and after actual execution. An input-only emission, an
analytic pass or an absent wheel cannot satisfy that requirement.

Each native session retains the original request and response streams, frame
records, process receipt, every complete Owner observation and the compressed
raw Owner bytes keyed by their uncompressed hash. Failed frames compare both
whole bytes and pointer. The full source, actual ELF, fresh build receipt,
complete input recipes and all 43 execution-producer source files are bound
to the local report. The additional capture auditor is not an execution
producer; it re-reads these original artifacts afterward:

```sh
python3 -I -S -B tools/current_runtime/rankn_roll_v1/reports/check_captures.py \
  --native build/roll228-native-tests-v2 \
  --binary build/roll228-native-v1/native/heptatorch \
  --build-report build/roll228-native-v1/native/build.json \
  --output build/roll228-captures-new
```

The capture audit checks every compressed Owner body, every original framed
request/response, all observed child identities and the rollback census. It
does not rerun numerical work or confer qualification on unexecuted inherited
operators. The first failed cap-read diagnostic and the interrupted resource
diagnostic are excluded from the final passing evidence.
