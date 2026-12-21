# Bounded F64 binary DAG: explicit dependency worklist

This increment admits and differentiates at most **16 distinct reachable F64
binary AD nodes** for add, sub, mul and div. It uses the existing F64 leaf and
tracked-view domains, rank 0–4 and at most 256 values. It preserves the original
descriptor, Saved, ownership and local parent-before-node checks. The dependency
algorithm itself does not infer topology from numerical IDs.

Four register words hold up to sixteen 16-bit numerical IDs. A read-only pass
validates every node, the capacity and the explicit dependency order. Backward
then checks every conditional Saved input before allocating a private
160-byte table or writing gradients. Each node waits for every reachable
downstream user; contributions are accumulated before its VJP runs once.
The step uses the existing VJP, same-parent combination, retain and Saved-release
operations. The new raw allocation's hold is captured immediately and disposed
on every execution exit. Existing leaf/view accumulation remains in use.

This is a bounded ordinary binary DAG capability, not general F64 autograd.
The old parent < node validity condition remains a separate inherited
restriction. Public handle/Storage/Version slot reuse with generation changes
was exercised through normal creation and release. No malformed private
descriptor was introduced and no global ownership proof is claimed.

## Exact production identities

| Item | Bytes | SHA256 |
| --- | ---: | --- |
| Basis runtime | 12,123,516 | `a3c330d6d93b2ecf8086b0625701411b6c4aa1e8b119dc48216f4eb77dc43de5` |
| Basis partition manifest | 6,102 | `9fb73f12fc6a927c6ff5e6b79041f442070c50a28efeafa07907b6bc81ed90fe` |
| New runtime, 3,798 functions | 12,161,914 | `6a9fa2cef9f37c9fe5237e336c0d25cbccf36b232552c65223d7c7c71cca5cc5` |
| New manifest | 6,123 | `43b32a1e1b33cfcfddb78db667bee341e4ebe2be70bc8708071f4a4b829b7ccf` |
| Native ELF | 14,086,144 | `b50229b68ae4c2fce44253761796569024043f79f16ae69458584d3e40e4b6eb` |
| Full build receipt | 48,977 | `c92e9b14e329ee33f287b5dc4f59d281db02b6df1063e5c82a8dc880ec7f2734` |

The three changed old functions are `f64binary_broadcast_forward_v1`,
`f64binaryad_backward` and `f64binaryad_node_valid`. Ten helpers implement
collection, local validation, explicit readiness, contribution routing and
iteration. Two complete functions move units to retain the original envelopes.
The remaining 3,785 old bodies are identical. The complete runtime, all unit
changes and the manifest have exact inverses. All 26 unchanged unit sources
and independently recompiled objects are byte-identical to the partition basis.

The original 14 builder limits and original compiler/linker are unchanged.
The 31-unit/32-tool cold build took 29.539 seconds and exited zero with complete
streams and no stderr. All 37 inputs were physically and byte-bound before
launch and after completion. All 66 full products and the complete link request
were independently checked. There are 32,041 external-call relocations against
the existing 32,768 bound. The longest stack path is 365,392 bytes; including
the unchanged 4,096-byte reserve requires 369,488 bytes.

## Actual populations and retained failures

| Population | Actual result | Sessions | Complete frames |
| --- | --- | ---: | ---: |
| Same frozen DAG64 on previous 4931 ELF | 4 PASS / 60 native status-5 FAIL | 64 | 1,084 |
| Frozen DAG64 on new b502 ELF | 64 PASS | 64 | 8,363 |
| Unchanged original depth-two 44 fixture on b502 | 43 PASS / 1 old-boundary FAIL | 44 | 2,866 |
| Existing complex fill44, fixed recorded Torch comparison | 44 PASS; 5,334 checks and 42,528 exact word bytes | 44 | 1,338 |
| Existing fill boundary/lifetime controls | 21 PASS | 21 | 481 |
| **All retained native populations** | Historical failures stay explicit | **237** | **14,132** |

The one old-44 failure is exactly `third_layer_refusal`: its original assertion
expects status 5, while the successor accepts that newly supported graph.
The original fixture, trace, exit 1 and FAIL report remain unchanged. New
positive three-layer and deeper cases independently check values and gradients.
The DAG64 oracle is exact rational finite arithmetic with fixed 1e-13 relative
and absolute tolerance, not a new PyTorch run or a universal IEEE promise.
It includes chains through sixteen nodes, unequal shared branches, repeated
parents, broadcast, tracked transpose, empty/rank-four inputs, retain/repeated
backward, consumed Saved errors, wrong seeds, capacity-17 refusals, release
orders and real public slot reuse. Refusal checks compare all visible values
and gradients before and after and audit the session.

The first emitted source contained an extra blank line after `end`; the original
parser rejected it before compilation. Both emitter versions, the rejection,
the corrected exact generator inverse and all subsequent actual receipts are
included. The earlier read-only `empty_like` locator failure is also retained.

## One-command public verification

```sh
python3 -I -S -B tools/current_runtime/f64_binary_dag16_ad_v1/run.py --output /absolute/new-directory
```

This command restores every archived original with a fresh identity, reconstructs
the successor from the complete previous runtime/31 units, checks exact
production files, reads all 66 original cold products, recomputes resources and
source inverses, and reconstructs every ordinary recorded request through the
unchanged Tensor client and response parser. It replays the fixed fill controls
and comparisons. It does not compile another binary, start a native runtime or
import Torch. The old FAIL reports remain FAIL during replay.

The public resource adapter preserves both original prelaunch/post-cold physical
ledgers and checks their equality. Restored copies are checked with their new
physical identities; original inode/timestamps are never assigned to copies.
All path adaptations and the explicit original-versus-copy identity distinction
have complete source inverses in the public receipts.

The archive includes both complete native producer sets, tools, source inputs,
modified/added bodies, full requests/responses, stdout/stderr, terminals,
fixtures, clients, fixed Torch observation originals and executed readers.
It does not vendor the full installed PyTorch environment or claim a new
reference execution. Original physical metadata is historical evidence.

No default image, source33/original35 acceptance, full rewrite flag or global
ownership qualification is changed or inherited by this packet.

## Reconnection custody

The first complete seal succeeded, but the environment disconnected while its
public entry was running. Its terminal remains UNKNOWN. The old root-filesystem
publication/replay copies are unavailable in the new instance; this does not
assert permanent loss. The complete workspace originals, all 310 required
files and all 37 original cold-input physical identities were rechecked. This
packet is a new seal and has a new public verification identity. No numerical,
compiler or Torch workload was repeated to replace the unavailable entry.
The historical seal observation and exact continuation paths are retained in
`new-environment-custody-v1.json` inside the archive.
