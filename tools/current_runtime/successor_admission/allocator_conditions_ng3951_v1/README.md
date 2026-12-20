# NG3951 allocator: completed-work snapshot

This namespace preserves the allocator work completed before the request to
freeze it for review. It contains complete draft sources, all selected old/new
HIA function bodies, and the four unchanged development output objects. The
source checks listed below completed with exit code zero. Whole-owner memory
induction, the 43 kind-read obligations, and source33 admission remain **HOLD**.

## Preserved execution results

| Original output | Bytes | SHA-256 | Result and scope |
| --- | ---: | --- | --- |
| `actual/development-v1/core.json` | 228242 | `45d348b45adc9f8150144d69cb252698e604e67bb7a41d3348a75b8b35109ba7` | Complete source transitions matched for 13 segments; all instructions of the five allocator/search loops were covered. |
| `actual/development-v2/new-contracts.json` | 742592 | `10cdbf9ec2afa8144e743a1e8217099e249af72727d775251a73ff84c825ea2a` | Initialization, readonly growth and capacity diagnostics passed. This earlier version used a bounded capacity request input and is retained unchanged. |
| `actual/development-v3/integers.json` | 47826 | `c3d8d95a5603ebaaabeed6613b7ac2e62f9c75e019da1a7376057e908002091d` | 25 exact integer nonnegative identities checked, with explicit premises; alignment covers all 16 symbolic residue classes. |
| `actual/development-v4/caller-lookup.json` | 725889 | `eb07f363575c2220ddaebdc6c2c0bb2ebfdd8d4429b6cb51547e5f930d2e5863` | Generic lookup and whole alloc callsite checks passed; capacity request input now spans all u64 values and its upper bound comes from the source guard. |

The original files are complete JSON objects, including source instructions,
symbolic paths, arguments, guards, return values and relevant effects. They
are not summaries substituted for unavailable reports. The visible tool
result fields and combined output are explicitly labelled transcriptions in
`records/`. Those executions did not expose separate stdout/stderr streams,
so this packet makes no claim that a separately measured stderr was empty.

## Source and arithmetic scope

The frozen draft consists of five complete Python modules under `source/`.
There are 29 selected current HIA functions and 28 previous functions. The
freeze-time binder verifies each complete body against the full pinned
0613c882 current and 8556f9bf previous aggregate sources. `source-binding.json`
contains every full SHA-256 and path; `dependencies.json` locates the already
published complete aggregate archive at an immutable Git commit.

The actual allocator loops preserve S under their stated legal-state and
family/index conditions. Slot rows end at or before `128+512*S`; the complete
free metadata table ends at or before `528*S+144`; data begins at `552*S+144`.
The checked identities establish the intervening gaps and exclude the whole
S word from those metadata writes. Selected allocation prefixes stay within
their prior free interval, and the source-exact split/removal preserves the
remaining intervals under a legal prior free/live reservation invariant.

`storage_capacity` is not byte-identical to the previous version. Its full
inverse isolates the new growth call; the complete new growth function has
its own readonly and positive-return derivation. The caller control proof
retains opaque callee effects explicitly. A control/dataflow result does not
by itself prove those callees pure or establish the whole owner theorem.

## Boundaries kept open

The legal free-list invariant must still be established at every relevant
caller. Release, clone/resize relocation, all other owner writes and
descriptor containment require their own induction. Header acceptance alone
does not prove free-interval disjointness. No owner snapshot population is
used in place of these obligations. The written arbitrary-list/set induction
and the new checker still require independent review. New allocator semantic
mutation controls have not been executed.

Earlier development processes did not pre-hash every imported Python module.
The current five-module snapshot includes later additions, while each earlier
output retains its own version. No historical execution is retroactively
relabelled as a run of the final combined snapshot. No native HIA or numerical
regression suite was run in this increment, and no historical qualification,
original assertion, population or main branch is changed by this packet.

## Integrity and optional replay

`verify_archive.py` reads every archived snapshot byte, checks part hashes,
the complete gzip/raw tar, and every member's bytes, SHA-256 and mode. It
executes no proof modules. Its result means archive integrity only.

```bash
python3 -I -S -B verify_archive.py --output /run/allocator-review-integrity.json
```

The optional reviewer driver replays three completed component objects using
the frozen modules and compares the full bytes. It leaves the earlier bounded
capacity diagnostic untouched. This driver is supplied for review; no
independent run of the final combined snapshot is claimed in this packet.

```bash
python3 -I -S -B replay_snapshot.py --output /run/allocator-review-components
```

`status.json` is the authoritative qualification boundary. The archive reader
and optional component replay both retain source33 and whole-owner **HOLD**.
