# Proof interface and boundaries

## Source execution model

owner_flow.py validates the whole make_trial CFG, every SSA input/output type, all block arguments, the multi-owner return type and every operation. The operation whitelist includes only the actual allocator, length, loan, unsigned cast and comparison instructions and the three explicitly declared calls. Every call has an explicit effect. The checker explores all normal return paths with the unchanged 4096 step and 128 guard budgets. It checks parent-owner tokens for each loan, rejects conflicting loans, and rejects ended or duplicate loans and duplicate linear owner returns.

This is a source-level resource-flow check. Exact allocation length, successful fresh allocation and the compiled resource semantics remain explicit contracts. Tokens distinguish provenance; they do not independently establish physical nonaliasing.

clone_flow.py derives a complete scalar-engine extension with two exact replacements. One validates the actual five-argument buffer.copy_range signature; the other records its destination, source, offsets and complete byte interval. Reversing those two replacements recovers every byte of the frozen 17,390-byte scalar engine, SHA-256 bb4c38e9c71f367fc9064f692c28013beeb3c7017578fbd81d561d0409aef8ce. The full derived source, replacements and inverse are in the proof. The guard/step limits are unchanged.

The migration call is represented as whole-destination havoc. The caller baseline similarly retains whole-owner havoc for extent release until the separately checked complete source and frame contracts are applied. No unknown callee effect is treated as readonly.

## Capacity and initializer equation

Let D(S) = 144 + 552*S. Capacity is admitted when 4 <= S <= 65536, S&(S-1) = 0, 16 <= P <= 2^30 and P&15 = 0. The complete typed so_state_size equations then select D(S)+P. The complete object_size equation adds H = 139264.

initializer_composition.py rewrites only exact admitted unsigned facts and exact source-bound call/length terms. It does not assign truth to unknown expressions. It checks every actual size path, excludes the out-of-range path under the admitted facts, and derives the admitted result. It then substitutes that exact result into object_size and into the initializer's actual length-mismatch comparison.

The actual allocation amount is linked to the actual object_size call result; the actual init_state capacity operands are identical to that call's operands; and the mutable initializer loan is linked to the actual trial allocation result. Under successful allocation's exact-length contract and usize64 semantics, the mismatch guard is false. The only admitted initializer path returns 1. Consequently the actual caller's ignored status is harmless within this stated domain. No claim is made for an invalid capacity or an incorrect allocator resource contract.

## Universal family-copy exclusion

Use old/new capacities S0,S1 and P0,P1, with admitted geometry and S1>=S0, P1>=P0. Set B(S)=128+512*S. For arbitrary tail family 0<=J<8:

    Tstart = H + 128 + 64*J*S1 + 64*S0
    Tend   = H + 128 + 64*(J+1)*S1

For an active copy family 0<=I<8, the actual complete copy writes:

    Cstart = H + 128 + 64*I*S1
    Cend   = Cstart + 64*S0

If I<=J, Tstart-Cend = 64*(J-I)*S1 >= 0. Otherwise integer order gives I>=J+1, and Cstart-Tend = 64*(I-J-1)*S1 >= 0. Thus every actual copy is disjoint from every added tail, including copies in the same family. Tail length is 64*(S1-S0), so equal slot capacities give empty tails.

The source's loop starts at zero, executes only under I<8, increments by one and exits at eight. The complete typed source validates the entry, active edge, return arguments and exit. The ranking 8-I proves finite traversal without unsigned wrap. An explicit renaming binds source family_index to the arbitrary copy_family in the integer certificates; both actual address and length match the certificate expressions.

All 18 integer certificates are exact polynomial identities represented as sums of nonnegative products of declared premises. The checker verifies the identities; it does not infer premises by sampling. In particular, the free-copy bound uses F<=S0+1 and S1>=S0, preserving the possible F=65537 endpoint when S0=65536.

The greatest complete owner size is:

    H + 144 + 552*65536 + 2^30 = 1,110,057,104

All source intermediate offsets and the private allocation-header endpoint fit below 2^31. The exact polynomial upper-bound certificate connects this maximum to arbitrary admitted S1/P1. The positive allocation plus its 16-byte private header also fits the pinned allocator's signed mapping bound.

## Other writes and local header binding

The complete migration prefix contains the unique new S1/P1 stores at physical H+16 and H+24. It first initializes count to one and then replaces it with the actual old free count before the family loop. The local-geometry checker verifies these exact stores and payloads; it does not assume the old contents of the fresh destination header.

All other migration header words lie below H+56. The clone prefix ends at H. Both are before every tail. All free-table writes start at H+B(S1), which is at or after Tend for every family. Data copies start at H+D(S1), farther beyond the tails. The complete new free table ends at H+144+528*S1, leaving at least 96 bytes before the data base under S1>=4. Old data length P0 fits the new pool under P1>=P0.

The migration write census includes every write from every complete typed prefix, family-loop and finish path: 17 records including repeated finish paths. It retains and explicitly classifies the release havoc record. The release frame is independently re-derived from the full pinned release-source proof, the full range proof, the complete remove contract and the exact caller-argument links.

Under the release contract's legal free-list and pending-suffix premises, release writes only [H+32,H+40) or [H+B(S1),H+144+528*S1). It preserves all slot rows, S1/P1 and pool data. This frame application requires the copied old free list to remain legal, the suffix [P0,P1) to be genuinely new pending capacity, and exclusive destination mutation. These remain named composition premises.

## Induction conclusion and open composition

The pinned positive successful allocation supplies an initially zero payload. The clone prefix, every migration store/copy and the conditional release frame are disjoint from the new family tails. Induction over the complete prefix, eight family iterations and finish therefore preserves zero bytes throughout those tails. The complete same-capacity clone branch simply copies the legal old owner; it adds no rows.

A failure does not establish a legal destination. The allocation-failure status is forwarded as 3; the clone/migration status is forwarded unchanged. The destination may already be modified before a release failure, and neither rollback nor caller disposal is established here.

The trusted boundary still includes pinned HIA ownership/bounds semantics, successful allocation length/freshness, the existing compiled helper/object lineage, x86 instruction semantics and Linux anonymous private mapping semantics. Global descriptor/reference lifetimes and the legality of all old states and calling transactions are separate obligations. The flags global_owner_induction_proved, all_descriptor_lifetimes_proved and source33_admitted remain false.
