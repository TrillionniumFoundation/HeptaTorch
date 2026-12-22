# Read-only native capability discovery

`functions/runtime_capabilities_command_v1.hepta` implements opcode `61000`.
Field 1 is schema version `1`; fields 2 through 7 must be zero. The reply
combines high-word magic `0x48544331` (`HTC1`) with feature bits. Invalid fields
return status 7 under normal transaction rollback. Discovery does not mutate
tensor, gradient or mode state. A legacy unknown-opcode status 4 means unknown
capabilities; it never implies support.

| Bit | Feature |
| ---: | --- |
| 0 | Owned gradient-query results |
| 1 | Scalar64 F64 SGD at canonical opcode `61130` |
| 2 | F32 selection views |
| 3 | F32 expansion views |
| 4 | Fused F32 SGD |
| 5 | F64 selection views |
| 6 | Memory formats |
| 7 | Axis-sensitive log-softmax backward |
| 8 | Native gradient-mode protocol |
| 9 | In-place resize protocol |
| 10 | Gradient-layout warning events |
| 11 | F32 partition-group graph nodes |
| 12 | F64 partition-group graph nodes |

The phase-1 joint composer replaces the template profile with exact feature
word `2003`. Its native image is
`c22c747bb74a1b13c10c42a3715e83ab57e3673e97a91c8befa24f8e41279934`.
The evidence in `evidence/phase1-modern` records **49/49** controls in three
clean sessions, with exact runner, requests, responses and transport records.
Cases cover reserved fields, versions, invalid scalar64 handles, rollback of
earlier updates, the exact scalar64 value `0.875`, and preservation of both
native gradient modes.

Bit 8 qualifies the native mode protocol; phase-1 F64 binary `no_grad`
semantics have a separately recorded open gap. Later profiles and all dtype
paths require their own execution evidence. No fresh legacy-image execution
is claimed by this evidence set. The supported joint build entry is
[`joint_session_v1/build.py`](../joint_session_v1/build.py).
