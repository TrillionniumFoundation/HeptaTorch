> Execution update, 2026-12-10: the original 1102 cold attempt failed the frozen 16-parameter parser limit before compiler/linker/native execution. See the [ABI correction](../integrated_activation1102_abi/README.md) and preserved evidence. The source narrative below records the earlier preparation.

# Integrated1102: PReLU on the complete actual1083 source

This source layer adds the independently frozen PReLU implementation to the
complete actual1083 source. It does not modify the running1083 candidate or
transfer any historical numerical qualification.

## Exact source construction

The parent is the1083 source
`c17b578ffcb56e2895efc4e54c88226499d9a4ce3c2fdc5a525b8240696ff214`,
with project
`427f2fe3d7ba54054a7f494e8fb1771efc460dd844edeab064b5556e6f7c211d`
and source contract
`611532efcd68f27a6234f69ff36cc9896f54b3e911293bbeb57acb6c233c469b`.

The independent PReLU source is
`5ad6d4dea63ee9176f7565310bc1e21e673833448510d07842a7b6b094013a67`,
with project
`f96b924257c4b8fd6d93958138330874b0dc7c8d7588a4ccd03bff8d580f3419`
and source contract
`6b5c39592db95d271687f9d66faeaff08f0e717b38b9de636c873feb1f726d6d`.
Its complete independent source has1082 functions and derives from the same
frozen1063 ancestor recovered from1083.

The combined HIA source is
`f03ac441d2adc99a2ff21f32dc6c095ea540997165ce7aaf495e19dc176a0777`.
It has1102 functions:19 added functions,6 changed original integration bodies,
and1077 byte-identical parent bodies. All original PReLU numeric, layout,
phase, reduction and backward helpers remain complete and byte-identical.
There are no host arithmetic replacements or placeholder native functions.

The two dispatch aliases contain the complete current1083 dispatch bodies.
The parameterized route becomes PReLU then GLU then the previous parameterized
chain. The backward route becomes PReLU then SELU then GLU then Mish and the
older operations. These existing bodies are preserved with only their function
header names changed.

PReLU retains command3 / selector65556 / AD graph77. Its payload+24 remains
the actual weight Tensor handle resolved by the frozen native dispatcher.
The original input/weight dtype, channel/rank, saved-input/saved-weight,
view refresh, layout and error semantics remain in the frozen HIA kernels.

The shared Saved-input and direct-edge predicates extend the complete current
GLU/SELU membership prefix. The separate Saved-weight hook extends the existing
second-parent rule. The incoming-layout branch and merge-preservation hook
retain the exact original PReLU operations. Metadata-only opcode13 inspection
and all earlier view-refresh corrections remain unchanged.

## Complete ancestry and source controls

The production reader removes the entire fixed PReLU kernel suffix, restores
both complete predecessor dispatch bodies, reverses all five exact integration
sites, and requires the whole recovered parent to equal the actual1083 SHA256.
It independently reconstructs every combined source byte. It also reconstructs
and reverses the independently sealed PReLU source from the common1063 ancestor.
The parent reader then verifies the complete ancestry down to original800.

The control generator retains all143 actual1083 local variants and all54
PReLU variants. Each is lifted onto the corresponding complete function in the
executing1102 source, including dispatch aliases and shared membership
changes. Both production readers must reject every complete damaged candidate:
197 variants and394 refusals. The guards also interpret the actual refresh and
metadata source, all2106 membership assignments, and complete HIA function,
block and call interfaces.

An eventual full source-control run invokes the unchanged inherited111 suite
exactly once. It does not recursively execute the same143 local controls
again. Thus the eventual full gate requires308 variants and616 refusals.
The current source-only preparation executes197/394 and the complete800
source inverse; it starts no compiler or native process.

## Retained first preflight failure

The first preflight correctly stopped before seal, cold build or native
execution. Its control-lifting helper handled two existing invalid envelopes
but omitted the refresh layer's third exact spelling,`incorrect_runtime`.
The malformed source reached the complete function parser, which rejected it.
The v2 change adds that exact original envelope mapping; it does not alter any
HIA source byte, original negative control, production source reader, numeric
predicate or execution budget.

The complete original five source files, candidate container, traceback,
authoritative failed process terminal and stdout/stderr are retained under
`evidence/preflight-v1`. The original external run remains intact. Its
candidate SHA256 is identical to the subsequent source-only candidate.

## Qualification boundary

Source construction, source interpretation and complete-source rejection
checks establish only their stated source properties. Future independent
cold builds and all native/reference gates must bind the exact final project,
source contract and ELF. No result from1083 or the independent PReLU source is
a numerical PASS for this image.

These bounded domains and function counts do not establish full PyTorch API,
dtype, backend, autograd or lifecycle parity. Higher-order AD and broad
PyTorch compatibility are not claimed by this source layer.
