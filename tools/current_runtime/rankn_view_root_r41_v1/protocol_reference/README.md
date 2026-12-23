# Original Half/BF16 packet2: separate positive controls

This directory preserves the two original public direct-view requests and adds an explicit positive qualification on the frozen root64 image. Both cases passed complete raw metadata, exact tensor bytes, all 84 descriptor words, all eight live owner-table inventories, public-handle revocation, final family release, and recorded transport replay.

The original strict F64 population remains **1174 passed / 1 failed across 1175 sessions**. Its original packet controller stops at the historical Half rejection expectation. This supplementary population neither changes that observer nor counts its old rejection as a pass. The default profile, source33 admission, and original35 qualification remain outside this result.

## Fixed inputs and actual outcomes

| Item | Observed identity or result |
| --- | --- |
| Root64 image | d50f69524d9217e791082347bc155174f070a09e04dd69a1806aa95f8b79017a |
| Root64 runtime | 9895a14325a580929cc72416e346b2d9899af3a06f5003c170bc2cce1beb8324 |
| Frozen actual Torch reference | 13238 bytes; 113009309f6ffa75138376709f9886587f27d5c351864afa18952b5027df131c |
| Frozen reference/source inventory | 3609 bytes; 7fddc1f64fda395978a835b120300a995fc75a39727b9974ffa69047addb0e28 |
| Original input for each dtype | raw 0000; shape [1]; stride [1]; offset 0 |
| Original typed factory | 162 complete request bytes |
| Original direct-view request | 176 complete request bytes, including the unchanged 80-byte configuration |
| Historical view expectation | status 7 |
| Separately observed current outcome | status 0 for dtype 5 and dtype 6 |
| Supplementary native result | 2/2 passed; 2/2 exact complete-dictionary replays |

The actual Torch reference observes a shared Storage and Version. Dropping the caller's Python root variable leaves the root wrapper alive while its view exists. The native controller separately tests public capability revocation: after opcode 41 releases the public root handle, reusing that handle returns status 1 while the surviving view remains valid. It then releases the view, verifies retirement of the family's Storage and Version, and verifies stale-view rejection.

No numerical value is calculated from the native result to form an expectation. The controller projects metadata and literal bytes from the frozen actual Torch records. The native ownership equations are derived separately and compare the complete descriptor and owner inventories.

## Preserved driver correction

The first native driver failed before the Half view operation. It called the frozen support-inventory checker before a descriptor page had been materialized. That checker comes from the original19 session, where an F64 anchor already exists.

native_packet2_before_anchor.py preserves the complete first driver. NATIVE_PACKET2_DRIVER_CORRECTION.json records a full byte inverse to native_packet2.py. The correction creates the original19 F64 anchor with literal values [1.0, -0.0] before the unchanged Half requests and releases it at the end. The native image, original comparison functions, Torch expectations, and all owner assertions remain unchanged. Both the failed and successful runs are retained in the evidence archive.

## Running the supplementary controller

Use an independently restored original consumer tree containing the original f64_view, numeric_predicates, half_logical, and f64_half_controls modules. Their exact identities are checked by the driver. The binary and runtime must match the pins above.

~~~sh
python3 -I -S -B native_packet2.py \
  --consumer /absolute/restored-original-consumer \
  --native /absolute/root64-cold-build \
  --output /absolute/fresh-native-packet2-output
~~~

The checked execution used the original consumer at build/default-promotion-v25-root64-original-gates/candidate and the cold product at build/native-v25-root64. This command is a supplementary controller; it does not install a new default runtime.

## Complete evidence

QUALIFICATION.json records the actual terminal identities and report pins. evidence/native-packet2.tar.xz contains all 86 original payloads plus its complete internal index: frozen reference inputs and original source attribution, both complete drivers, the inverse correction, both native result trees, all raw owners/transport/replay records, and process receipts. Every member was read back and checked byte-for-byte by size, SHA-256, and mode.

The archive is 72152 bytes, SHA-256 37094398fc85e1770e2f5ef69fcc0d15307996fc8c6747aa8a3cbf31311f7781; its Git blob is afa9b37d3dc1a11b9eb6d0b7bd67bbe4dcca01df. No native implementation change is part of this directory.
