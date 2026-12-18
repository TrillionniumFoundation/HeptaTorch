# Actual fixed Torch reference: 216 altered views

The unique reference job `1a287297a4f-774e-41ab` executed the published producer without changes. It exited 0 with 242 bytes of stdout, empty stderr, complete EOFs, no timeout and no automatic retry. All 216 cases and 648 backward calls completed. The actual fixed Python executable, official wheel, AVX2 and one-thread setting, and all seven complete core files were checked using the preserved producer and execution request.

The full original report is retained losslessly as `originals/report.json.gz`: 355,859 bytes / SHA256 `1c1c7ff6ccc2945c609fc17928bbefe7f72b8405b776603ac3732e70804a4af8`. Its complete decompressed bytes are 13,201,322 / SHA256 `2a61277f61790714f4b74003458e73057dd3d9ee8f6d9004de9fad5a80928132`. Both the remote archive operation and the independent local readback verified all bytes and CRC/EOF. The original 404,872-byte ZIP was saved in Library and independently materialized again with all eleven members, modes, whole archive bytes and Library xattrs verified.

The complete observations preserve actual clone strides, three incoming gradients, leaf/retained gradients, Versions, every held value, all physical inputs, the original data-pointer alias matrix, and a separate StorageImpl `_cdata` identity matrix for empty tensors. None of the original six leaf capacities was enlarged. Before-base and after-span views remain inside original Storage padding.

Read-only analysis of the captured report shows all 72 before/after-padding cases produce zero leaf gradients for every round. All 36 empty-view cases also produce zero leaf gradients, with leaf Versions `[1,2,1]`. The remaining 180 cases have leaf Versions `[0,1,0]`. These are exact observations for this producer and lifecycle, not a universal version contract.

This is a Torch reference result. It does not execute or qualify 2954 or another HIA image, replace the original108 population, claim complete reference-environment qualification, or replay any historical unknown task. Source ancestry and the actual source-only check remain in the parent report directory.
