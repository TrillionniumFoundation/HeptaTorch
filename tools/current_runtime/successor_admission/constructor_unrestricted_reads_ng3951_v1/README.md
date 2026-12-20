# Constructor proofs with unrestricted descriptor reads

This is a stronger source-only result for the exact NG3951 source. All 124
previously proved constructor functions, all 25 parameter contracts and the
complete constructor caller population remain unchanged. The proof no longer
assumes that a descriptor kind read excludes the scan kinds 63320 and 63321.
Every such read retains the full unsigned 64-bit range.

The original 43 induction records correspond to 13 distinct instructions in
nine functions. The new proof covers all 43 records without that assumption.
Four explicit edits to the original projection, including its explanation,
have a checked whole-file inverse. Original native source, original guard
source, projection budgets, caller census and fixed source identities remain
unchanged.

## Actual validation

The formal source-only process exited 0 with empty stderr. It checked all 124
constructor proofs, then ran the original 14 controls unchanged. An additional
26 controls force each of the 13 reads to return each scan kind. All constructor
argument obligations still hold. A final control forwards an unrestricted
descriptor read directly to a kind sink and requires the proof to remain HOLD.
This checks that removing the assumption cannot silently admit an unsafe sink.

The complete proof and all three complete control reports are preserved in the
container, together with every one of the 101 registered inputs, original
process request/stdout/stderr/terminal, and the earlier development process.
Nothing is represented by a report digest alone.

## Reproduce

From this directory, using Python with the standard library:

```sh
python3 -I -B verify.py --output /tmp/heptatorch-constructor-unrestricted-replay --replay
```

The output directory must not exist. The reader validates every encoded part,
the complete original container, one complete CRC64 XZ stream, every complete
object, logical member, mode and registered input. It restores the sources and
re-runs the unchanged published driver in a new isolated Python process. All
four resulting proof/control files must equal the original complete bytes.
Omit `--replay` to restore and verify custody only.

The actual native runtime identity is
`0613c882874d69b0fa83bc64a656a9805ba4eb4bf0abb9583af6735c90fab5c3`;
the full aggregate identity is
`7076f5fee64719658bf2f2f39ced8962a4fa249bb5e3a37ae01165e5500af235`.
The predecessor complete constructor proof is
`003b3c6e63a7639b330861211645e634de2f25aa5cd59fe35762a4f663c6ef2c`.

## Remaining obligations

The constructor argument theorem alone does not prove that arbitrary memory
writes preserve descriptor kinds or that every lookup sees a valid initialized
owner. Those require the complete owner/address and initialization invariants.
The two scan constructor callers remain explicitly unresolved by this old
command-domain theorem; separate original-request and complete linked-callgraph
proofs establish their unreachability in that domain.

No native process or Torch reference runs here. This package does not qualify
the final 33 source stages, the original 35 groups or a complete PyTorch rewrite.
Existing source/native qualification is not transferred to a new run.
