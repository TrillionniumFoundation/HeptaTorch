# Half/BFloat16 ordinary contiguous APIs

This isolated client16 connects Tensor.is_contiguous() and Tensor.contiguous() for Half/BFloat16 rank0..4 to the existing HIA144/145 typed-copy paths. Only three whole Tensor bodies change: an opt-in metadata gate and its two public callers. clone(), all other Tensor bodies and the other15 complete modules are unchanged. No tensor numerical copying is implemented in Python and no HIA algorithm changes in this candidate.

The new fixed plan covers28 low-precision cases and4 F32/F64 controls. Geometries are scalar, dense rank2, transpose, offset/gapped, empty, dense rank4 and channels-last rank4, with18 tracked and14 plain cases. Ranks1 and3 are inside the source gate but are not separate tested geometries. All32/96 observations passed in new fixed Torch session44234, with original90/120/150 seconds and2GiB bounds, two complete15400-file/794430212-byte site audits, exit0/dualEOF/reaping/cleanup. The strict outer observed43.243949 childCPU seconds and41.440370165 wall seconds. The indexed carrier preserves all39 originals/1149321 decoded bytes with full CRC/SHA/Git readback.

Observations include raw tensor bits, shape/strides/offset, version, gradients, storage sharing and identity, plus ordinary format errors. Actual preserve behavior agrees with the existing HIA branch: contiguous inputs return self, noncontiguous preserve requests raise the original RuntimeError. That algorithm remains unchanged.

The complete client source check and three-body inverse passed in ai395 job1a2d5a9df70-2493-e48. Preparation1a2d5abc54a-2493-e76 fully verified316 bound inputs/64 objects and the new16 modules. Root alone dispatched the new application job1a2d5ae74f6-2493-eb3; its terminal is independent of source/reference/preparation checks.

Remote prepared root: /home/qq/HeptaTorch-work/owner-memory-format-extension-r70-v1/prepared-native-R5-v1. REQUEST.json SHA256 ff141c1c1fb46eae62446593a47f4c40055c0b0d76dd3f1513c317361e4435f9. Launcher casts-controls/RUN_CONTIGUOUS32_ONCE.v1.py takes --request, --request-sha256 and --directory run-v1/process. New client root: /home/qq/HeptaTorch-work/owner-memory-format-extension-r70-v1/client-v1/client.

The original control-relation file omitted the module docstring as an explicit edit row. Its original bytes remain preserved; the actual preparer already reversed it explicitly. Root's complete docstring-plus-three-body relation and actual preflight are now included. See CONTROL_RELATION_DISCLOSURE.json. Frozen worker/request/reference are unchanged.

This delivery by itself claims no native application, whole-Owner, aggregate-cgroup or global acceptance qualification. Original finite comparison/resource bounds and all prior execution identities remain separate.
