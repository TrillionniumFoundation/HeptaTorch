# proc_text EOF repair and independent environment validation

The original raw FileIO helper returned after a single positive read. Failed product CI49344264769 recorded approximately4KiB map prefixes and then rejected full environment compatibility equality. The [complete original diagnosis](../own1565-ci-environment-actual49358647249-v1/README.md) preserves every original field.

The exact repair repeatedly reads at most64KiB, observes actual EOF and retains the original maximum-size rejection. It changes only proc_text; all other23 functions are byte-identical. The witness and artifact installer change only their whole common-module SHA.

The [real Linux regression](../own1565-proc-text-real-linux1aa37-v1/README.md) actually passed. The [new adapter](../../tools/ci/own1565_proc_environment_repair_v1/README.md) runs two separate fresh Python environment witnesses. Both must reach actual EOF, preserve all frozen Python/stdlib/host-tool identities, and produce exactly equal complete compatibility dictionaries. Compiler and linker artifacts are installed and hashed without execution.

This commit triggers a branch-scoped CI. Its result is pending original run/job/log verification. No SOURCE, cold, HIA numerical or whole-PyTorch qualification is added by this environment validation; the old product failure remains unchanged.
