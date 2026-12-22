# F64 scalar64 SGD ordinary command, version 1

Command `60130` belongs to the existing ordinary owned-session transaction
protocol. Each command consists of eight little-endian unsigned 64-bit words.

| Word | Meaning | Required value |
| --- | --- | --- |
| 0 | Opcode | `60130` |
| 1 | Schema version | `1` |
| 2 | Parameter | Live owned public Tensor handle |
| 3 | Learning rate | Raw IEEE-754 binary64 bits |
| 4–7 | Reserved | Zero |

The command has no data payload. A successful reply echoes opcode `60130`,
has status zero, value `1`, and an empty payload. The existing frame-level
transaction rollback applies to this command and every other command in the
same frame, including F32 command `9`.

## Admission and update

The parameter must resolve through the owned public-handle table and have
F64 dtype. The existing native F64 SGD validation governs geometry, gradient
binding, leaf or retained-gradient state, nonoverlapping layout admission,
and version capacity. The public optimizer requires a rank-zero-through-four
leaf. An ordinary computed tensor without eligible retained-gradient state
is rejected.

The learning rate must be finite and nonnegative. Positive zero and negative
zero are both accepted. It is read as the complete binary64 word and is never
narrowed to binary32. Negative nonzero values, both infinities, and all NaN
encodings are rejected before any parameter element is written.

For a defined gradient, HIA performs the inherited F64 SGD update at each
logical parameter element and advances its shared version counter once. A
zero learning rate still advances the version. A defined empty gradient also
advances the version. An absent gradient leaves values and the version
unchanged. Existing Storage and version identities remain stable. A leaf
whose tracking flag was disabled after assigning a gradient remains eligible
for this update.

The previous command `9` and its binary32 rate interpretation are unchanged.
F32 parameters use that command, and F64 parameters use `60130` in the public
optimizer. Parameter groups of either dtype can participate in one atomic
mutation frame.

## Error results verified by the protocol suite

| Condition | Native status |
| --- | --- |
| Unsupported version or nonzero reserved word | `7` |
| F32 parameter sent to `60130` | `7` |
| NaN, infinity, or negative nonzero learning rate | `7` |
| Invalid or released public handle | `1` |
| Ordinary nonleaf parameter without retained-gradient admission | `5` |

All these observed rejections preserve the parameter bytes and complete
metadata and allow a later valid request in the same session. Additional
geometry, gradient, resource, and lifecycle refusals retain their existing
native status contracts.
