# Typed3104 unused first descriptor page

This package makes one correction to the Python reader used by the typed3104 numerical qualification. When the descriptor allocator has `next_node == 1`, the first descriptor slot is still unused. Its first page may therefore be absent when both the page pointer and its Buffer token are zero. The corrected reader accepts exactly that conjunction:

```python
next_node == 1 and page_index == 0 and page == 0 and buffer == 0
```

A retained first page still goes through every original tag, Buffer, Storage, extent, reference-count, physical-length and unique-owner check. A partial pair is rejected. Missing pages at `next_node` 2, 255 or 256 are rejected, and 257 still requires two complete pages. The original 0 through 65536 directory bound is retained.

The original failed execution [49744537836](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49744537836) and diagnostic execution [49776797928](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49776797928) retain their original identities and outcomes. This package requires a new execution. It changes no HIA source or native function and transfers no numerical qualification from an earlier run.

## Complete source derivation

All original files remain in their existing directories. The new files live in `tests/typed_triangle_initial_page_v1/`. The source ledger records the entire original text, original and current byte identities, and every literal edit for each of ten current sources. The guard independently checks the complete forward transformation, its recorded-position inverse, and its global literal inverse. Every original byte must be recovered.

| Current file | Complete original | Allowed source change |
| --- | --- | --- |
| `base_observer.py` | `tests/rankn_views/observer.py` | Add the four-part condition inside `Memory.descriptor_pages`. |
| `observer.py` | `tests/typed_triangle60011_native_v1/observer.py` | Point its complete base reader dependency and SHA-256 at `base_observer.py`. |
| `native_admission.py` | The same basename in `typed_triangle60011_native_v1` | Expand the whole producer population to include the old native package, old launcher package and all fifteen new files. |
| `program.py` | The same basename in `typed_triangle60011_native_v1` | Update the admission and typed-reader dependency hashes. |
| `native.py`, `replay.py` | The same basenames in `typed_triangle60011_native_v1` | Update the complete program dependency hash. |
| `negative.py`, `resources.py` | The same basenames in `typed_triangle60011_native_v1` | Update the complete native-entry dependency hash. |
| `launch.py` | `tests/typed_triangle_launch_v2/launch.py` | Select the new package; retain the entire old launcher guard; bind the complete new guard and its live CodeTypes before and after the six stages. |
| `qualify.py` | `tests/typed_triangle_launch_v2/qualify.py` | Select the new package and independently repeat the new guard, entry and report comparisons while retaining the complete old numerical reader. |

The complete `predicates.py` remains byte-identical to the original 10041-byte file with SHA-256 `61878df4df968fa6969812c17e4477628003ff23f18eb7e4d1bb2ee4eeaf17f2`. All nineteen public immutable CodeType fields remain represented, including actual filenames, first-line numbers, line tables, exception tables and recursively typed constants. Complete `co_lines()` and `co_positions()` values are retained. No CodeType field is dropped or normalized.

The source ledger separately identifies 86 preserved complete function occurrences and both preserved whole classes. The traversal visits every AST container, including functions nested beneath control-flow statements. Function and class identities use separate populations. All functions in the typed observer, numerical program, native producer, replay reader, refusal suite and resource suite remain byte-identical. The only changed function bodies are the one base-reader method, admission's producer-path enumeration, and the two entry `main` functions.

## Complete source guard

`source.py` exposes deterministic `check(inputs=None)` and a `--output` command. It loads and invokes the entire original `typed_triangle60011_native_v1/native_check.py:check()` and the entire original `typed_triangle_launch_v2/source.py:bind()`. Both complete returned reports are retained. Their original source, transport, reference, namespace, receipt-directory, resource and live CodeType requirements remain mandatory.

The guard also checks the actual current program module graph and all six current entry modules: native, replay, negative, resources, launch and qualify. Every current program graph is checked against its complete actual source. The original six real CodeType replacement controls, typed-constant controls and immutable-reference controls are applied to the current implementation as well. Complete current wire packets for all 3104 recipes must equal the original source-preflight packet census.

The current refusal and resource populations, complete derived auxiliary functions, all nineteen actual fields of their CodeTypes, and the original bounded allocation-failure operand are checked independently. Admission's complete producer inventory must contain all original producer paths and every new package file. Every bound input is read again before the guard returns.

The guard itself does not run a native image, collect Torch observations, execute a native qualification stage or read a process. Source compilation, ordinary Python predicate calls and the declared method controls are its scope. The full native and reference jobs remain separate requirements.

## Ordinary method-input controls

The guard directly calls the actual original and corrected `descriptor_pages` methods using explicitly declared ordinary Python `q`, `row` and `storage` return values. These are method-contract inputs. They are not native Owner observations, process evidence, replacement numerical cases or evidence that a native run succeeded.

The control records preserve the full declared returns, actual method lookup traces, exact Python exception types and messages, and complete returned Storage and Buffer sets. The actual old and new method CodeType identities are recorded separately.

| Input family | Required behavior |
| --- | --- |
| `next_node == 1`, both first-page entries absent | The sole changed outcome: the corrected method returns two empty owner sets. |
| `next_node == 1`, a complete retained first page | Accept one pair and perform the original Buffer and Storage lookups. |
| Pointer only, hold only or a missing Owner-relative tag | Reject. |
| Incorrect Buffer owner, Storage extent or capacity | Reject. |
| Incorrect strong or weak reference count, expired Storage, or short physical page | Reject. |
| `next_node` 2, 255 or 256 | Require a complete first page; reject an absent one. |
| `next_node == 257` | Require both pages; reject a missing second page or duplicated page ownership. |
| Directory boundaries 0 and 65536 | Retain the original accepted domain; at 65536 validate all 256 pages. |
| `next_node == -1` or 65537 | Reject at the original capacity check. |

There are 25 declared controls. The corrected method must accept eight and reject seventeen. Original and current results, including error fields and lookup traces, must agree in every case except the absent unused first pair. The retained-page test prevents a broad `next_node == 1` shortcut, and the boundary test requires 513 directory reads plus 256 Buffer and 256 Storage lookups.

## Unchanged numerical and resource obligations

The new run retains the whole original typed3104 population and its complete comparison and lifetime checks:

- 3104 Half/BFloat16 public graph recipes in 194 native sessions.
- 24832 committed backward calls and 49664 lifetime phases.
- Complete raw16 values, shapes, strides, offsets, Versions, all 84 descriptor words and all eight Owner tables.
- The original 102 actual-byte corruption controls and complete actual transport frames.
- Four noncontiguous direct-domain sessions with 24 atomic refusals.
- Twelve sessions at the original 20 MiB and 128 MiB limits, with 96 allocation failures and 96 complete backward recoveries in the same processes.
- Full fresh Torch reference custody, the unchanged 7200-second reference collection budget, complete cold-source and native-artifact admission, and pure physical replay.

Noncontiguous direct VJP support remains open. The other original same-image qualification gates remain required. This scoped correction does not establish completion of the full PyTorch rewrite.

The complete six-stage function is byte-identical. Its stages and deadlines are:

| Stage | Entry | Deadline, seconds |
| --- | --- | ---: |
| native | `native.py` | 7200 |
| replay | `replay.py` | 7200 |
| negative-native | `negative.py --mode native` | 600 |
| negative-replay | `negative.py --mode replay` | 600 |
| resources-native | `resources.py --mode native` | 1800 |
| resources-replay | `resources.py --mode replay` | 1800 |

The launcher retains fresh per-stage receipt-directory creation immediately before the unchanged supervisor call. The final qualifier independently rebinds the entire current guard, its actual live CodeTypes, all original launcher evidence, all six complete process receipts, and every original numerical, physical, refusal, resource and private-reference result.

## Workflow and pin chain

The new workflow is `.github/workflows/hia-typed-triangle-initial-page.yml`. Its complete ancestor is `.github/workflows/hia-typed-triangle-native-launch-v2.yml`, 227469 bytes, SHA-256 `32620a6f934be7268c4329dd82d2426ab92a1b25819e7fd93ffd3cd121f2eda5`.

The workflow ledger carries a complete forward transformation and both complete inverse forms. The guard compares all eighteen preserved old step bodies byte for byte, requires all twenty original named steps plus one new source-admission step, and retains the original 360-minute job budget. The two execution-entry steps select the new launcher and qualifier. The original construction, cold-build, private reference, numerical and custody gates are preserved.

Fourteen complete package files are explicitly pinned in the workflow. They include `source.py`, `README.md` and `native-source-edits.json`. The workflow ledger is bound through the complete old/current workflow identities and whole inverse, avoiding a circular workflow pin. The source guard does not hardcode its own source-ledger hash: the source ledger binds the finalized guard and README; the launcher pins that finalized guard; the qualifier pins the finalized launcher.

A standalone source preflight uses:

```sh
python3 -I -S -B tests/typed_triangle_initial_page_v1/source.py --output evidence/initial-page-source-preflight.json
```

The launcher retains `--binary --candidate --reference --output`. The qualifier retains `--binary --candidate --reference --suite --reference-custody --reference-budget --output`. The complete source report is included in the launcher and final qualification report and compared again after execution.

A source-only review or preflight pass is not a native qualification result. New execution evidence must pass all retained gates before any result can be described as qualified.
