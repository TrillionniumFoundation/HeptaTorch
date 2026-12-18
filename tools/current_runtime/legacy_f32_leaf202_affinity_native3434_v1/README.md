# Fixed3434 call-affinity native build

The controller builds the complete fixed 3434-function HIA source. It first executes the unchanged legacy3434 source gate, including the original 65 object-limit refusal, original block/SSA/call checks and complete first-fit 62 baseline. It then emits the frozen 60 core groups plus the unchanged rng03 and owners modules and runs the unchanged portable source builder independently.

The grouping retains every function body and ABI. Its source census is 38,626 call sites and 32,057 external calls, a static margin of 711 below the unchanged 32,768 relocation capacity. Actual object relocations and native linking decide acceptance.

The source builder retains its original 8 MiB template link_bytes field. Actual native compilation uses the fixed input32/image16 linker chain and original 8 MiB stack bound. All original compiler, linker, object, parameter, instruction, process timeout and whole-output predicates remain. Two cold builds independently generate 62 units and 124 objects and compare complete source/object/request/image bytes.

Source admission and native builds remain separate from runtime applications and pinned Torch comparisons. Earlier failed builds retain their original conclusions.
