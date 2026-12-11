# LogSoftmax NaN forward successor

Candidate d2ec127b50b937c41c3f42617d68d1964d0dc80c18ba69ec0cdc936da72c2c85 (1243 functions) follows exact dual-parent union 0e7e0c5fab7174169e2dc6708f226c3a8c2a7df0c7e9237487c5551f3c3afe3d (1242). It changes the two callers' op21 final subtraction and extends the private last-axis maximum/exponential profile to op21; one private output helper is added. All other 1239 bodies, global arithmetic, positive SLEEF helper and backward functions remain identical.

The actual AVX2 LogSoftmax kernel at 0x7261340 calls Sleef_logf8_u10 at 0x7261786, 0x72617b9 and 0x726191c. Complete fixed-library function bytes and disassembly are in official/.

The same native candidate executes actual Softmax 345/345 and actual LogSoftmax 345/345 official frames, plus 12 inherited non-last-axis complete output controls. The union parent matches 480/690 official frames; the candidate matches 690/690, repairing all 210 measured LogSoftmax NaN frames without Softmax regression. All 90 finite regressions remain exact. Both original Torch reference acquisitions check 12567 installed members before and after. All comparisons include NaN signs and payloads.

Candidate ELF: 0789823e17d70c0a2551adbb91399f6551f99403a71a0e2fbd28329477f610db, 122880 bytes, 45 exact production bodies. Real descriptor/storage/tget/soft_index code executes through three caller routes. The driver reads each actual fixture's opcode; its one-site adaptation has a whole-file inverse.

The union's source inverse reconstructs both full f433 Softmax and 50b SLEEF branches, intermediate 5e837 and common 4a4b. The recovery archive includes these complete sources, every projection dependency, original and combined reference/raw native streams, compiler/linker, preserved failures, exact restore checks and native replay receipts.

This is bounded kernel qualification. Full runtime, public Tensor/owner protocol, autograd, other dtypes/devices and source800 admission are separate gates. Complete PyTorch replacement is not claimed. See evidence/qualification-summary.json and recovery/README.md for exact identities, counts and recovery commands.
