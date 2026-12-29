# Original R54 fresh 64+1 build: source 2c09

This evidence records an actual, independent cold build of the complete unified R54 source index **2c09dfcb6810f219cc2f601c61cc36bfee7dedd26a78875dec8ab3f3a74a118e** (22,935 bytes). It does not grant complete SOURCE admission, a runtime release qualification, or full PyTorch compatibility.

The unchanged original builder compiled all 64 units and linked a new ELF. All 65 tool processes exited with code 0, complete stdout/stderr EOF, and empty stderr. No previous object was reused. The controller read all 110 source inputs before and after execution and verified that every input remained unchanged. Compiler, linker, builder, manifest, complete aggregate, unit count and all fourteen resource limits were pinned.

## Actual result

| Item | Recorded result |
| --- | --- |
| Native ELF | 16,777,216 bytes |
| Native SHA256 | 61272971de830762f424adc92c2577bbdff4dd46ee1946c980ba29eab15b5744 |
| Original image limit | 16,777,216 bytes |
| File-size headroom | 0 bytes |
| Builder elapsed time | 17.665154268 seconds |
| Child maximum RSS | 184,368 KiB |
| Authoritative process job | 1a2c16e6e67-49c7-14d38 |
| Authoritative terminal | succeeded, exit 0, no timeout, complete and durable output |

The file-size headroom describes the linked file; it is not a claim that the code has no possible equivalent reduction. Compilation did not run any tensor test or native application workload.

## Complete retained originals

COMPLETE_COLD_ORIGINALS.tar.xz is 3,364,520 bytes with SHA256 **ac09135084d5d1f4b2f0ac8b81ac0721ce30a28c287aebc68bf96d4e1efb7b6c**. Its 207 regular members contain 91,676,011 decoded bytes. They include all 64 newly emitted objects, complete unit source copies, original compiler and linker, the linked ELF, build/link requests and receipts, stderr files, the full cold controller and its input index, and the embedded complete archive index.

The creating controller checked every archive member against the original file. A second local readback reconstructed the archive from 52 version-bound reads, checked every chunk and the full archive digest, decoded every member, and compared all 207 member identities with the complete embedded index. LOCAL_READBACK.json records those identities and independently checks the complete 65-process terminal population. TRANSPORT_READS.json preserves the actual fixed-version transport records. MCP_EXECUTION.json preserves the original launch, complete captured stdout/stderr, and the later authoritative terminal receipt. No run was restarted after a control-plane timeout.

COLD_CONTROLLER.py is the exact executed controller, including its original fixed host paths. It invokes the original builder rather than a substitute compiler pipeline. The source package's client files are bound by the complete input index and actual before/after reads; this archive is the complete cold-output archive, not a replacement source-distribution archive.

## Resource and qualification boundaries

The original native-tool wall limit remains 120 seconds per process. The controller's 900-second wall limit and outer 1,100-second / 4-GiB process allowance are recorded separately. They are cold-build execution limits. They do not replace or relax the distinct complete SOURCE gate's original 180-second / 2-GiB envelope.

This source retained a pre-existing stale nn.py entry in source82/CLIENT_INPUTS.json. The exact bytes and original build remain frozen here. The later 0467 metadata successor updates only that one metadata file and has its own independent fresh 64+1 execution and records. Those records are separate even though the two independently produced ELF files are byte-identical.

The original complete SOURCE models, control relations, final reads, machine/stack proof, and finite native populations require their own exact-source bindings. None is inferred from a successful cold build.
