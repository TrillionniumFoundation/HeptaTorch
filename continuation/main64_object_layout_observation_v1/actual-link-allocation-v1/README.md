# Actual observer: fixed linker allocation diagnosis

## Result

The complete cold-a report for job 160075660243 records 64 compiler exits of zero and linker exit 2 with complete, empty stdout and stderr. Its actual ELF layouts cannot pass the unchanged 16 MiB image gate. The first capacity rejection reconstructed from the fixed source is object 63, `normalization_activation_interop_low_r46_v1`, section 1 (`.text`).

This is not a claim that an actual branch trace was captured. Earlier linked-string-table byte checks retain the evidence boundary described below. The author previously authored cold-workflow and observer outer wiring; this report is a limited observed-layout/source diagnosis, not an independent review of those components.

## Start and ordering

The complete fixed builder appends the actual objects and layout observations in the same original units order. Its request contains the 32-byte HIACGS01 header, four-byte entry name `step`, then 64 object-length fields and the same in-memory object bodies. Thus 20,702,248 object bytes + 548 framing bytes = the reported 20,702,796-byte linker input. This fits the unchanged 33,554,432-byte input cap. This review did not read the whole 20.7 MiB request body.

Fixed `f0.b24` clears the initial state and sets non-writable cursor field 40 to **4,096**. Writable cursor field 48 starts at zero. Fixed `f1` traverses objects in frame order and section headers by increasing index. It does not sort or reorder objects.

All 64 observed allocated sections are PROGBITS `.text`, index 1, flags 6, alignment 16. There are no writable allocated sections, allocated NOTE sections, or NOBITS sections. The actual alignment helper computes `(cursor + align - 1) & (-align)`, normalizing a declared zero alignment to one.

| Ordinal | Unit | Cursor before alignment | Start | Text bytes | End | Result |
|---:|---|---:|---:|---:|---:|---|
| 62 | normalization_activation_interop_high_r46_v1 | 16,582,000 | 16,582,000 | 120,894 | 16,702,894 | Fits |
| 63 | normalization_activation_interop_low_r46_v1 | 16,702,894 | 16,702,896 | 132,068 | 16,834,964 | Exceeds by 57,748 |
| 64 | owners | 16,834,964 | 16,834,976 | 39,875 | 16,874,851 | Arithmetic projection only |

At object 63, `f1.b67` has 74,320 bytes remaining and needs 132,068. Its second capacity predicate is true. `f1.b68` returns zero, `f0.b25` returns u32 4,294,967,295, and the fixed filter maps that invalid result to exit 2. Object 64 is not reached on this path.

The fixed filter has 32 MiB input/output buffers and 32 MiB workspace. These are distinct from the linker's 16 MiB application-image gate. The later `f0.b26-b31` final page/data/output bounds map to exit 3; they follow the call to `f1`.

## Conditions before the capacity point

The small review decoded all 64 complete 64-byte ELF headers and all 576 complete 64-byte section headers from the report. Each redundant JSON value equals its recorded header bytes. All observable earlier predicates pass:

- Original ELF ident, type, machine, version, entry and program-header fields.
- Complete object/section framing and file-backed extents.
- Section-table bounds, all-zero section 0, normalized alignment and allowed allocated flags.
- Exactly one canonical symtab per object, its linked STRTAB header/range, symbol-entry width and local-symbol boundary.
- Cumulative sections 576 below 4,096 and symbols 8,253 below 32,768. Before object 63, 8,173 symbols have been declared.
- No nonempty SHT_REL or allocated property NOTE path.

The recorded maximum path stack is 475,664 bytes against the original 8,384,512-byte path bound. It is not the sum of all function frames.

One actual payload condition is not contained in layout headers: `f1.b91-b93` requires the first byte of every linked `.strtab` to be zero. The original observer records each section's complete hash and extent, but not this byte. The fixed stack inspector does not assert it. The base finding therefore records 62 unobserved first-byte checks before object 63. It does not infer zero from a format convention, a hash, or compiler success.

After the base finding was sealed, root supplied a separate complete validation report for 33 captured object bodies. This agent read and cross-bound that report's identities and symbol-string-table facts, without rerunning its binary validation. Of those 33 objects, 31 precede object 63; the other two are objects 63 and 64. The addendum discharges 31 of the base finding's 62 first-byte gaps and explicitly lists the **remaining 31 INDEX-only object bodies**. The base finding and its replay remain unchanged.

Consequently, the layout cannot succeed under the fixed cap. If the remaining earlier byte checks pass, object 63 must reject at capacity. If one fails, it can reject earlier with the same exit 2. The exact actual first executed refusal branch remains unproven.

Symbol-content checks, module contracts, stack contracts, entry lookup and relocations are reached only after `f1` succeeds. They cannot precede the reconstructed object-63 capacity return. This report does not certify that these later gates would pass.

## Projection totals

The observed .text payloads sum to 16,870,305 bytes. Inter-section padding is 450 bytes. Zero-based extent is 16,870,755; adding the fixed initial image page gives an arithmetic final extent of 16,874,851. Final page alignment would be 16,875,520. These all-64 totals are projections, not emitted image lengths or executed allocations past the rejection.

## Reproduction and limits

`review.js` exposes `reviewActualObserverLinkAllocation(IO,H)`. The entry API is `Function(entryRaw)()(IO,H)`. It reads 14 complete pinned UTF-8 inputs totaling 1,394,450 bytes and completes 15,240 checks. Its sealed entry reproduced the whole finding byte-for-byte. The separate root-report cross-binding completed 168 checks; it did not reexecute root's 8,679-check object validator.

No CPython, compiler, linker, HIA image, old closed entry, new test population, Actions log/artifact access, limit change, missing body reconstruction, ref mutation or native qualification occurs in this package.
