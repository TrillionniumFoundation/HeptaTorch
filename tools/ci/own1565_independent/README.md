# Independent own1565 CI draft

This directory provides a runnable first-stage GitHub Actions environment witness and a separate, explicitly derived SOURCE/cold entry. The witness does not need the original31 MB Python asset, a container image digest, PyTorch, ai395, or any historical executable result.

The draft has not been dispatched. It has no actual CI SOURCE, cold or numerical result. The original ai395 controllers, configurations, requests and successful/failed H records remain independent historical evidence.

## 1. First push: observe the actual Ubuntu runner

Publish the nine files in the accompanying source manifest, including:

- .github/workflows/own1565-ci-witness.yml
- tools/ci/own1565_independent/ci_common.py
- tools/ci/own1565_independent/environment_witness.py

A branch push that changes this workflow or its adapter directory triggers one finite Ubuntu24.04 job. Tag pushes are excluded. It uses only contents:read permissions. It does not use workflow_dispatch or create Git refs. With cancel-in-progress: false, a new run does not cancel an in-progress run; a pending run can still be replaced.

The job first checks out bootstrap scripts from exact HeptaTorch commit2da292ac2fd80706cd7cdf8889141cf3e19b7738, and this draft from the triggering commit into .ci-adapter. Sparse paths include every explicitly used bootstrap package and the package-manifest dependencies. They omit unrelated historical evidence from the checkout footprint. This does not reduce the product's later261-source denominator.

The original15043-byte toolchain bootstrap step block is reproduced verbatim from the inspected current-runtime.yml. Its Hepta source is f33d8da316de8fdf27b504371f1a5310997ff548. Its historical compiler comparison source is31d5b1483714b32254730ba56787884c5c76e2fb. PATH is explicitly /usr/bin:/bin, so bootstrap python3 is the same physical interpreter whose identity the witness records.

Before bootstrap, the program records:

- The full CPython executable SHA256, size, mode, physical identity and version.
- All ordinary stdlib files, existing bytecode, extension files and file-symlink targets. Site/dist-packages are excluded explicitly under -I -S. Every isolated sys.path entry is separately recorded, including an absent python312.zip.
- Whole identities of mapped Python libraries and required host tools, plus actual version-command streams.
- Actual statvfs available bytes on the output filesystem, /proc/meminfo, CPU/affinity information and cgroup files.
- Actual repository HEAD/tree, unchanged tracked files, adapter files and the original workflow's complete SHA.

The unchanged disk threshold is17179869184 available bytes. It is measured before and after bootstrap; published runner disk specifications are not used as a substitute. Physical memory is recorded, not presumed to be reserved merely because a later cgroup permits16 GiB.

After bootstrap, the program requires the complete produced native images to equal:

| Role | SHA256 |
| --- | --- |
| Stack module compiler | b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f |
| Entropy/session linker | 761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e |

Both complete tool images are copied into the artifact. The workflow also preserves the original stdout/stderr and exit status of both witness invocations. Artifact upload runs with always(), even after ordinary dependency or gate failures. A lost runner or checkout failure may prevent artifact creation; that remains an infrastructure failure, never a product pass.

The artifact is named own1565-ci-environment-RUN_ID-RUN_ATTEMPT, with seven-day retention. The useful complete binding is after/result.json and its adjacent python-stdlib.json, not an invented container lock.

This stage runs the pinned compiler bootstrap programs. It does not execute the HeptaTorch product, SOURCE controller, product cold builder, Torch, or reference cases.

## 2. Review the actual witness and derive an independent environment binding

ROOT reviews the complete actual witness and freezes its SHA256. derive_environment.py then reads the unchanged original config, payload and intent. The currently published source locations are:

| Role | Repository path |
| --- | --- |
| All261 product source files | tools/current_runtime/tensor_rankn_overlap_view_vjp1565_source_gate_v2 |
| All9 original auxiliary files | tools/current_runtime/tensor_rankn_overlap_view_vjp1565_source_gate_v2_support |
| Original config/payload/intent | evidence/tensor-overlap-vjp1565-source-v2/review |

They were published at7d8bff7ccf54bf56f21530cde862dc3ebe8f9457. frozen-original-inputs.json binds every original source, auxiliary, contract, request and budget. Git transport modes are recorded separately from the original file modes installed in the independent CI namespace.

Example after ROOT has reviewed an actual artifact, with CI_SOURCE_CHECKOUT pointing to a checkout containing the full published source package. CI_ADAPTER is the new draft checkout, distinct from the pinned bootstrap checkout:

    CI_ADAPTER="$GITHUB_WORKSPACE/.ci-adapter/tools/ci/own1565_independent"

    /usr/bin/python3 -I -S -B "$CI_ADAPTER/derive_environment.py" \
      --frozen "$CI_ADAPTER/frozen-original-inputs.json" \
      --config "$CI_SOURCE_CHECKOUT/evidence/tensor-overlap-vjp1565-source-v2/review/source-stdin-config.json" \
      --payload "$CI_SOURCE_CHECKOUT/evidence/tensor-overlap-vjp1565-source-v2/review/source-payload.json" \
      --intent "$CI_SOURCE_CHECKOUT/evidence/tensor-overlap-vjp1565-source-v2/review/exact-source-intent.json" \
      --environment "$CI_WITNESS_ARTIFACT/after/result.json" \
      --environment-sha256 "$ROOT_REVIEWED_WITNESS_SHA256" \
      --output "$RUNNER_TEMP/own1565-ci-derived"

The first push does not depend on those review variables. They exist only after real environment evidence has been collected.

The complete allowed derivation is narrow and executable:

| Object | Permitted difference |
| --- | --- |
| SOURCE controller | One whole literal: the Python SHA in read(Path(sys.executable),...). Its before-image is preserved. |
| Controller derivation document | Append that exact edit, retain all original edits/endpoints and add the actual CI witness identity. |
| Payload | Update only source-controller.py and source-controller-derivation.json text/pins. All30 production inline bodies and7 other auxiliaries remain identical. |
| Config | Update only materialization.bytes, materialization.sha256 and materialization.git_blob_sha1. |
| Independent CI command | Replace executable, args[4], args[5] and stdin consistently. This is a new CI command, not an H request. |
| Product sources/contract/partition/builder | No changes:261 files, original16-parameter limit and complete original checks remain. |

The complete174c5-to-own1565 controller inverse is extended and checked in both directions. All nine original helper functions remain identical; only main's environmental hash literal can change. The old ai395 request is retained as data and is never dispatched.

The original controller/config paths are preserved as logical aliases inside a fresh CI-owned layout. No historical inode, timestamp or H authority is copied into a current CI claim. There is no SOURCE-output hash in its own input digest and no self-referential admission binding.

## 3. Separately reviewed SOURCE/cold execution

run_bound_stage.py is not called by the witness workflow. ROOT first reviews and freezes the generated derivation.json. A later independent run must reproduce the witnessed Python/stdlib/host-tool content fingerprint and exact compiler/linker images before proceeding.

The runner:

1. Fully verifies the13 payload files plus their complete derivation manifest, all261 original sources and all9 original auxiliaries.
2. Copies every231 original physical input and the explicit CI-derived inputs into a fresh private layout, preserving exact original destination modes.
3. Requires the old absolute base path to be absent on that runner, then bind-mounts the private layout at that path. This is an ephemeral runner alias, not a connection to ai395. The physical layout remains in the result artifact after unmount.
4. Starts exactly one independently named systemd service for SOURCE, then optionally one for cold. No automatic replay exists.
5. Reads actual cgroup cpu.max and memory.max inside each wrapper before creating the child and again after its exit.
6. Requires full launcher streams, both EOFs, a matching complete child terminal, exact argv/stdin and empty successful stderr. Launcher zero alone never grants success.
7. Rechecks all source inputs and whole outputs after the final child.

The resource envelope is explicit:

| Stage | CPU | Memory maximum | Runtime | Other unchanged gates |
| --- | ---: | ---: | ---: | --- |
| SOURCE | 100% of one CPU | 4294967296 B | 600 s |261 sources;18 variants;36 refusals;2 positives;18 SSA bodies; original17-parameter negative case |
| Cold | 100% of one CPU |17179869184 B |3600 s |30 fresh objects +1 link; original120 s per native tool; all fixed parser/link/stack limits |
| Disk | — | — | — | Actual free bytes >=17179869184 immediately before the relevant stage |

MemorySwapMax=0 is an explicit independent CI setting. memory.max is a ceiling, not a promise that physical RAM is reserved. The host and parent constraints are still part of the measured environment.

RuntimeMaxSec covers the wrapper as well as its child. On timeout or OOM, a child terminal may never be written. Such a run remains FAIL_OR_UNCONFIRMED; the adapter never synthesizes success from partial logs. The post-timeout stop/grace interval is only a termination bound and does not add successful product runtime.

Example only after ROOT reviews the generated exact binding:

    /usr/bin/python3 -I -S -B "$CI_ADAPTER/run_bound_stage.py" \
      --derivation "$RUNNER_TEMP/own1565-ci-derived" \
      --derivation-sha256 "$ROOT_REVIEWED_DERIVATION_SHA256" \
      --package "$CI_SOURCE_CHECKOUT/tools/current_runtime/tensor_rankn_overlap_view_vjp1565_source_gate_v2" \
      --auxiliary "$CI_SOURCE_CHECKOUT/tools/current_runtime/tensor_rankn_overlap_view_vjp1565_source_gate_v2_support" \
      --bootstrap "$GITHUB_WORKSPACE" --temporary "$RUNNER_TEMP" \
      --output "$RUNNER_TEMP/own1565-ci-independent-result" \
      --stage source-cold

The cold stage uses the complete original18770-byte portable builder, SHA6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead. It is distinct from the repository's older default builder. The adapter checks all55 SOURCE outputs, all98 cold files, all36 builder inputs, the ordered31 real tool processes, complete object bodies, complete link packet, unexecuted ELF identity and full final input rechecks.

The resulting SOURCE/cold outcome belongs solely to this CI environment. It does not establish a tensor numerical result, run the new ELF, import Torch, reuse earlier native qualification, or establish complete upstream PyTorch compatibility.

## Failure evidence and remaining validation

The programs stop with concrete evidence for missing tools, wrong source bytes, unsupported Python, insufficient measured disk, changed inputs, source-counter/contract mismatches, unexpected object counts, resource-limit mismatches, incomplete streams or absent child terminal. They do not download substitute compilers, chmod an original source to hide a mismatch, delete unrelated runner data to pass a gate, or regenerate historical reports.

This draft was prepared with V8/Git operations. The local executor reported no selected execution environment, so no Python AST, systemd, workflow, SOURCE, cold, native or Torch execution is claimed. The supplied static checks cover complete textual pins, original bootstrap retention, source-count/limit binding and reversible environment-only construction. Native_ops independently reviewed the launch/cgroup/terminal interface without finding a blocker in that narrow static scope.

The earlier container/original-Python draft18cd97471966d637d0d52c489c87c6b3562e8283 remains an unexecuted superseded design. No null image or old Python manifest from it gates this witness workflow.

Official interface references:

- https://docs.github.com/en/actions/reference/runners/github-hosted-runners
- https://docs.github.com/en/actions/reference/limits
- https://www.freedesktop.org/software/systemd/man/255/systemd-run.html
- https://www.freedesktop.org/software/systemd/man/255/systemd.resource-control.html
