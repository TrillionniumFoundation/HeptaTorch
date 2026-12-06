# Portable F32 bit-correction replay

Run the unchanged recovered qualifiers against a freshly prepared fixed858 runtime:

```sh
python3 -I -S -B tools/current_runtime/unified_autograd/prepare.py \
  --repository "$PWD" --profile fixed --output "$RUNNER_TEMP/fixed858"

python3 -I -S -B tools/current_runtime/unified_autograd/f32_bits_ci.py \
  --prepared-runtime "$RUNNER_TEMP/fixed858" \
  --oracle-python "$RUNNER_TEMP/oracle/bin/python" \
  --install-report "$RUNNER_TEMP/pytorch-install.json" \
  --output "$RUNNER_TEMP/f32-bits"
```

The installed Oracle and its genuine pip installation report must come from the
same pinned wheel used by the current native qualifications. This entry point
does not download, install, replace or relabel an Oracle. Each frozen observer
still performs its original eleven checks.

## Mandatory executions

1. Strictly reverse the incoming correction and then the forward correction in
   fixed858 (`6df49457...`). Verify both complete predecessor identities with
   the original projectors and the parent854-to-expanded source proof. Cold
   build expanded858 (`4003b187...`, ELF `ca22ffd9...`) and forward-only858
   (`334716a5...`, ELF `d16a92f2...`); verify every source unit, object,
   compiler/linker process and full ELF. The two prepared fixed builds must
   contain the same sixteen freshly compiled objects and ELF `efa3e716...`.
2. Execute the original mixed observer on expanded858. Require its original
   trunc/trunc fanout fixture 2 forward mismatch, including the exact source
   input, seed, physical word and expected word. An arbitrary failure is not
   accepted.
3. Execute the same observer on forward-only858. Require its original trunc/abs
   fanout fixture 2 incoming-gradient mismatch and exact word receipts.
4. Execute the same observer on fixed858, including all 950 chain/fanout cases
   and 50 retained graphs (150 backward rounds). Execute the original add
   observer on the same fixed ELF, including all 686 cases and 32,864 elements.
5. Invoke the frozen `mixed_evidence.py archive` and `verify`. The archive
   contains both counterexamples, raw native traffic, physical readbacks,
   actual Torch words and mapped-code/installation provenance, all four image
   build trees, executed input bytes, wrapper source, and process receipts.
   The checker still requires exactly 32,938 successful mixed/add wire frames.

The four runtime executions are serial and mandatory. There is no skip,
relabel, denominator override or numerical-comparison override. AVX2 and the
original single-thread environment are recorded in every process receipt.
Every output directory is created once. The repository's default runtime is
unchanged.

## CI publication

Publish the entire output directory with an always-run artifact step, including
when the command fails. A successful output has
`qualification.json.status == PASS_FRESH_FOUR_RUNS`,
`retained/archive.json`, and `retained/verification.json`. The two expected
counterexamples are successes only for their exact reproduction; the original
observer exit code remains 1 and its failure files remain unchanged.

The recovered source checkpoint and the new portable preparation test do not
establish fresh Torch success. The earlier unuploaded pre-restart evidence
archive was lost. Fresh runtime success is credited only after these four
executions and raw-archive readback complete.
