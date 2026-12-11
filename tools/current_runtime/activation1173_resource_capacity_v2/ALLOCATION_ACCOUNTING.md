# Fixed allocation accounting for the new resource fixture

This fixture changes the resource window. It does not reclassify either original fixed-window failure and does not change the native runtime, the original 128-attempt bound, the requirement for at least one successful forward pressure allocation, status3/no-record refusal, complete Owner rollback, or the original word/metadata/recovery predicates.

## Actual allocator identity

The actual1173 ELF SHA256 is 934fd5e51bf6adae90fe6d5c4275b3cebcfd0aa8c9e59cd799d740f91dbabe71. Both already completed cold builds contain exactly the same complete emitted allocator at file offset0x501e86 (149 bytes, SHA2560d261348d23b4c9e27ffb4b3f5c417288ef75d3cbc6bc8b050987b40a632dfcc) and free helper at offset0x501f1b (47 bytes, SHA25604c281c9c08baa1b6dccb4578984ade361ff81e78ed3dd2e38ccb03daa4e2550).

The allocator multiplies element count by element size with overflow and zero checks. It then adds exactly16 bytes, checks overflow and the signed bound, and passes this complete size to Linux x86_64 mmap (syscall9, read/write, private anonymous). A successful mapping stores that size at its base and returns base+16. The free helper subtracts16 and passes the stored complete size to munmap (syscall11). The production admission compares all149 and47 bytes against both complete fixed ELF files; it does not search for a short instruction pattern or treat a similar VmPeak value as proof.

The HIA tensor_step body requests a5056-byte scratch buffer before step_impl/make_trial. make_trial requests object_size(actual slots,actual pool) while the original Owner remains live. The complete body pins for these functions, object_size, so_state_size, so_data_base, so_uget, and clone_state are checked against the executed source in both build receipts.

The original recorded failed Owner has64 slots and524288 pool bytes. Its complete size is:
139264 +64*552 +144 +524288 =699024 bytes.
Including actual allocator headers, the two mapping request lengths are699040 and5072 bytes.

## Declared finite window

The producer reads the exact native PID's complete status, limits, and auxiliary-vector files, and captures every Owner byte, length, pointer, and live flag before pressure. AT_PAGESZ must be exactly4096. Linux mmap mappings occupy whole pages; the two requests above therefore occupy700416 and8192 bytes.

The only new soft limit is:
recorded VmSize +ceil((object_size(actual slots,actual pool)+16)/4096)*4096
+ceil((5056+16)/4096)*4096 +65536.

For the recorded64-slot/524288-pool capacity this adds774144 bytes, including the original65536-byte margin. For another actual capacity, only the complete fixed object_size formula and the observed valid Owner slots/pool are used. Slots must satisfy the unchanged power-of-two4..65536 domain; pool must satisfy the unchanged16-byte alignment and1GiB bound. The calculated object size must equal the complete captured Owner length. No free percentage, multiplier, arbitrary extra pages, guessed public tensor size, retries, or adaptive expansion are allowed. The original hard limit is never increased.

Page rounding is applied after the proven16-byte header. An earlier unsealed draft rounded payload alone; that entire draft is preserved and the complete new file has an explicit byte inverse. The two observed payloads happen to round to the same page counts, but that coincidence is not the argument for the final formula.

## What remains an actual test

The budget is a construction condition. It does not prove that the first allocation will succeed, that a later allocation will fail, or which allocation failed in the original traces. The existing predicates must still observe real successful forward allocations followed by status3, no returned records, and exact entire Owner rollback within128 attempts. The original backward resource predicate must observe its own real status3 and entire Owner rollback. Both directions must restore the exact complete original limits file and then run the unchanged recovery and release sequence.

The original frozen numeric reference remains exact. Each selected operator runs its original two modes and both resource directions, four resource cases total. GELU main5430/34 rejections/86 lifecycle and CELU main1612/86 supplemental lifecycle are not rerun by this entry. GELU and CELU are independently qualified; completing one operator's four resources does not qualify the other.

The pure reader verifies all original physical frames, every Owner file, the complete counter dictionary and whole resource result, both cold builds and original800 inverse, and all11 provenance checks plus12567 installed wheel members before and after. At the first actual recorded pressure frame it recomputes the entire budget from that frame's exact Owner and the saved status/auxv/limits, including the native PID. It refuses any changed field, enlarged window, missing or extra field, mismatched capacity, or incomplete limit restoration. Its audit hook refuses live /proc reads, Torch imports, child processes, and limit changes.

Source controls use the original recorded full699024-byte Owner together with explicitly synthetic auxiliary-vector and restricted-limit records. These are source models, not new physical or native observations. Real native execution is pending separate root review and authorization of this concrete new fixture.
