# Fixed-oracle GLU Version and layout observations

This is a reference-only semantic probe, executed once under the same private CPython 3.12 oracle pool and shared file lock used by the completed actual1009 full33 run. It asserts the exact loaded Torch git identity d0f2af8b66b20da4baa50644c0cd3f887a2eae2e and the private package path. It does not claim a native qualification or a fresh standalone replay of all eleven provenance predicates.

All ten observed direct aten.glu_backward outputs and autograd.grad outputs had fresh contiguous full-input shape, offset 0 and Version 0, including empty tensors. Contiguous leaf gradients started at Version 0 and became 1 after the second backward. When AccumulateGrad copied to a noncanonical leaf layout, the first leaf gradient was Version 1 and the second was Version 2. The full report retains each input/half/output/seed/gradient shape, stride, offset and Version.

For input (6,4) with strides (1,6), GLU along axis 0 produced (3,4) with compacted strides (1,3); its raw backward result used strides (4,1), while the leaf gradient used (1,6). For input (2,1,6) with strides (1,100,2), axis -1 produced (2,1,3) with strides (1,100,2), including the original singleton-axis stride. Zero-stride and empty cases are separate observations in the same report.

probe.py contains the complete executed stdin Python source. operator.stdout contains the complete recorded process output; operator-terminal.json is the authoritative exit-0/EOF/no-timeout terminal. The original report bytes are unchanged. These observations inform the pending HIA implementation; they grant no native result to GLU, SELU, or a combined image.
