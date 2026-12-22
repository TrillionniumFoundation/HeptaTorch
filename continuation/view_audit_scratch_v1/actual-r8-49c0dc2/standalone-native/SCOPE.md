# Actual R8 standalone native result

Independent GitHub run and job metadata both report completed/success for run 51002947863, job 157460194142, at exact head 49c0dc2b6e9c203ab6a8109383d6f9185736e654. Workflow: .github/workflows/hia-unified4005-f64-mse-scalar-view44-native.yml.

The full decoded terminal was retrieved exactly once. All 155332 UTF-8 bytes are preserved in terminal/part-0000.txt and bound by terminal-manifest.json: c91da272f86b659736f30c68f99189c5e9c31c7b, SHA-256 a86cf90c7f08f18b47478e11789097f00da972535b3b6306b99ecd147686034d. The parser preserves timestamped source spans and all28 runtime JSON observations outside command echoes. All68 checks and the entire76551-byte return repeat identically with reversed input-role order.

Actual SOURCE:13317527 bytes, ef9d4a34d9b09aa9f5f963924f47776aa01ae3290d1744f4c7f1cd76bde33ad4. Both4005-function/64-object cold builds produce the same14888960-byte image:1ce8ef7a076b2c819aadaec984dab9e97e289f65d2c0d92e470d701c206caaf7.

Actual original baseline:55 native cases per image,110 sessions total,17 owned-entry processes and82 exact comparisons against the fixed41-case reference subset. Both reference environments report Torch2.15.0+cpu at d0f2af8b66b20da4baa50644c0cd3f887a2eae2e with11 wheels. All three fresh toolchain phases passed. Original25 transition controls, new9 real configuration-binder controls,17 reporting controls and32 consumer controls passed. The former R7 configuration-binding failure step now completes successfully on R8.

Artifact17525457723 is6421211344 bytes with digest ccd7343db15679491f44e75aa6d58d4224249f50cda6fee40c0b64518c496ce1. Its exact digest and download URL match the terminal. The ZIP body was not downloaded.

This qualifies the existing R8 low-level baseline only. It does not establish combined public-training success, numerical coverage of all4005 functions, any R9/opcode116 permute qualification, or completion of the PyTorch rewrite. The combined run remains independently monitored.
