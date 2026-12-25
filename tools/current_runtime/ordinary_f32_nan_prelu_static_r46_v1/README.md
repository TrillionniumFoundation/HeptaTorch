# NanToNum and PReLU: local static source increment

This capsule preserves the two complete original F32 functions, their complete replacements, and one shared HIA helper in the same owner unit. It is a static increment for the frozen 4,396-function source context. The independent result contains 4,397 functions and 24,161 external calls; these are source inventory counts.

## Run the local replay

```sh
python3 -I -B -S tools/current_runtime/ordinary_f32_nan_prelu_static_r46_v1/replay_local_static.py --output /tmp/nan-prelu-static-check
```

Use a fresh output directory outside this capsule. The replay checks every package member and mode, loads the original pinned transform and both independent symbolic checkers, reconstructs both complete wrapper bodies and the shared helper, and reproduces the original effect, inverse, and guard proofs byte for byte. It invokes no compiler, linker, source admission, ancestor admission, native program, Torch, or network service.

## Preserved scope and order

Both original public HIA functions retain their own full valid_f32 prefixes, which restrict successful input descriptors to F32 and rank 0 through 4. PReLU retains its separate weight validation and original rank 0 or 1 requirement. Its complete shape, refresh, allocation, failure, and record paths are unchanged.

The shared suffix is checked at 16 original cutpoints across all 16 helper blocks. The mode proof covers every u64 value as zero or nonzero, with arbitrary original block parameters and arbitrary opaque call results. The wrappers call only literal modes 0 and 1. The original two and four prefix partitions, two weight-rank intervals, and 14 guard partitions remain explicit.

NanToNum retains its original count read without gaining an input-descriptor or weight read. PReLU retains output descriptor, input descriptor, and count order, followed by weight index, input word, weight word, phase, scalar operation, output address, store, and record. No floating-point formula, layout kernel, or generic geometry implementation is expanded or changed.

The capsule binds both complete 82-source/14-client inverses, every old ABI and owner, all 64 unit limits, all actual callers, the unchanged six NLL components, and the unchanged client files. Existing parameter-helper delegation was previously rejected; this independent whole-loop design does not replace that old helper.

## History and qualification

The original screen TypeError, its complete repair, the independent review's mistaken error-classification assertion and its complete repair, and every successful original job retain full status, six durable files, and complete stdout/stderr pages. Public operator paths and execution identities use consistent placeholders; complete original bytes and inverse correspondence remain in the private publication evidence. Numerical values, including raw uint64 data, are preserved.

The local replay is a static check. It does not establish a usable combined native image, machine-code or image savings, runtime qualification, or behavior coverage. Those fields remain explicitly unqualified. All original 14 limits and stopped scope boundaries remain in force.
