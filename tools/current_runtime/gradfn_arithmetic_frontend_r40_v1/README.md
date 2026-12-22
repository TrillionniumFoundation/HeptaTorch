# Arithmetic grad_fn frontend and decoder controls

This layer extends the fixed query5 Node decoder with six immutable Python Node types:
AddBackward0, MulBackward0, SumBackward0, NegBackward0, ReluBackward0, and SigmoidBackward0.
It applies one exact source replacement to the query6 frontend. The other twelve modules
must remain byte-identical. Source construction and inverse are checked over every byte.

## Reproduce

First materialize the query6 frontend from
`tools/current_runtime/physical_metadata_query6_r40_v1`, including its pinned query5 parent.
Use its candidate `client/heptatorch` directory as BASE. In a fresh directory, run:

```sh
python3 -I -S -B run.py --base /absolute/path/to/client/heptatorch --inputs-sha256 VERIFIED_INPUTS_SHA256 --output /absolute/new/output
```

Use the exact INPUTS.json digest in the publication manifest. The output parent must exist,
and the output directory must be absent. The program validates the complete finite package,
all thirteen baseline modules, both source transforms and their inverses before creating output.
The reconstructed frontend is written under `output/frontend/client/heptatorch`.

The decoder executable is byte-identical to the qualified 31,244-byte source
SHA-256 603ed9ea98bca5bc18f68bf24ed5c5978327214c2cd90c60e6368520740dba35.
Its original 67-control source is exported in decoder67-request.json as the args[4] source carrier;
that public carrier omits the original remote process metadata. Nine exact replacements reconstruct
the new source, and applying their inverses reconstructs the original source.
The original plan and all 67 original observed result rows are retained byte-for-byte.
The former unknown-enum rejection changes only its label and enum from 5 to 11 because
values 5 through 10 now identify the six new types.

## Observations

The 97 checks comprise the original 67 checks and thirty arithmetic Node controls:
two grad-mode settings, repeated identity, conflicting description rejection, independent
birth and epoch identities, weak-cache collection, immutable fields, guarded constructors,
and held snapshots after closing the injected transport. Each new type receives five checks.
The original checks retain malformed owner/application frames, payload-length validation,
status handling, session separation, concurrent access, thread grad-mode restoration,
and all six dtype string/repr/itemsize/format checks.

The decoder executes the real request encoder, response parser and immutable Node cache
against fixed in-memory transport bytes. Its run starts no HIA executable or Torch process.
Native numerical observations are qualified separately by
`tools/current_runtime/gradfn_arithmetic12_source_r40_v1`; this package does not infer
numeric results from its decoder fixtures. The native layer uses exact creation provenance
and the existing fixed wire payload; this frontend does not manufacture native Node records.

The positive portable execution must report 97 passed and zero failed, preserve original
observations except the unknown-enum label, and retain all resource bytes and nine physical
file fields. Four independent rejection controls exercise wrong input digest, altered ABI
fixture, altered baseline module, and an existing output directory. Each rejects before
writing into its requested output. No full PyTorch compatibility gate is closed by this layer.
