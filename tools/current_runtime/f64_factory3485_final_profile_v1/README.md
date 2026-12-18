# Final 3485-function dense source partition

This increment reconstructs the complete final HIA aggregate into the 30 source
units used by the dense cold-build route. The final aggregate is exactly
11,582,508 bytes, SHA-256
`8c029f6c60b42868399a68e35f25742d3d593ad6635427e83d4c4cb6b65bb84f`.
It is the argument-guard source published in commit
`3a4cd0227153460c476315886d9a419b22060934`.

## Whole-source checks

`source_partition.py` reads the complete aggregate, the complete fixed parser
and dense partitioner, and both complete support sources. It reconstructs all
3485 core function bodies byte for byte exactly once. It then parses every
resulting unit and checks the original source, instruction, block, signature,
parameter and result limits. The original support sources are included without
modification. Whole-byte pins and physical identities are checked before and
after the operation.

The unchanged dense partitioner is
`b82846dd36ffb9d6891e6da69fd97288efcbe11706a5f69f86f8f381ca5b5da9`;
the unchanged parser is
`46cd0f9365409c04cec2d79c4154183febd50e386aa47b72d9db607050d1bb71`.
Their historical build entry points are not called. The parser's historical
linker settings confer no native-build qualification.

## Actual execution

The recorded CPython CLI exited 0. The complete 16,431-byte report is stored
under `reports/f64_factory3485_final_profile_v1/dense-source-v1/report.json`,
SHA-256 `124c371341eb382a218a8f0ecffa62925664c0e2b890cb1c4cc8855e06b6ae60`.
The full actual tool request, initial session response and terminal response are
stored beside it. The result is
`PASS_COMPLETE_FINAL3485_DENSE_SOURCE_PARTITION_ONLY`: all 3485 core
definitions and all 30 unit sources were checked, and every input was unchanged.

The 30 generated source copies were read in full against the report and then
removed to release local workspace space. The cleanup record includes each
whole-byte check. They are reproducible from the fixed aggregate and this
producer. No native object, executable or original source was removed.

## Qualification boundary

No compiler or native program ran in this check. This increment supplies the
source-partition component for a subsequent final-source profile bridge. The
two independent final-source cold builds, their complete physical artifact
binding, the original numerical materializer and the original 35-domain
qualification remain separate requirements. Neither numerical qualification
nor full PyTorch rewrite completion is granted here.
