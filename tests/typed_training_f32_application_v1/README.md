# Three-step native F32 training application

This regression reuses the exact earlier two-layer input/operation recipe and
extends execution to three independent forward/backward/SGD steps. Each step
clears parameter gradients to None, executes matmul/ReLU/matmul/squared-error/sum,
backpropagates the scalar loss, releases the old graph and updates both weights.
Learning rate is 1/32 with ordinary SGD, zero momentum/weight decay and no fused
or foreach optimizer. Six old gradient objects remain held across clears.

The fresh actual reference imports all eleven original Torch provenance checks
first, then executes Torch 2.15.0+cpu in AVX2, one-thread deterministic mode. The
native process runs separately under isolated Python, imports no Torch, and
uses the unchanged original wire/whole-Owner reader. Fourteen Tensor fields,
logical/physical bytes, parameter Tensor/Storage/Version identities, gradients
and held old gradients are compared after every relevant stage. Final full
Owner audit and zero-live-object lifetime checks are required.

Run run.py with --mode reference, --repo, --oracle-root and --output using the
pinned Torch interpreter. Run --mode native under python3 -I -S -B with --repo,
--build, --source-sha256, --reference pointing to the reference report.json and
a fresh --output. The build source hash is explicit and must agree with the
actual source, native image and cold-build receipt.

On typed_training2971 this passes three backwards, six native SGD updates and
eighteen forward stages: 234 frames and 468 complete Owner endpoints, with zero
differences. The observed losses before each update are 8, 3.082275390625 and
1.2521471977233887 in both processes. This is a finite application regression;
it does not close the complete optimizer or neural-network contract.
