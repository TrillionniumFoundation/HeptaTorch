# Public privacy projection of existing F32 regression evidence

The saved qualification records contain the existing 333/333 ordinary F32 regression and 494/494 normalization results on native image 91c67ab80bac8664b2739aa68319e99c447a69a52df397e07de62b7b6de43d98. The earlier failed 333 preflight and saved authority logs remain represented. Complete aggregate actual and reference JSON, comparison data, plans, input identities, source identity and authority records are indexed.

## Meaning of this directory

This is a privacy projection of existing evidence. It makes no claim to execute new native or Torch tests, to restore the original private archive from public files, or to complete the full PyTorch rewrite. Historical qualification or private-restoration statements inside projected records describe the original recorded operation. Public verification checks this projection's membership, bytes, SHA256 values and redaction constraints.

INDEX.json maps every logical evidence item to a complete projected JSON object or text stream. Identical projected objects share one file. The original record preserves the original byte count and SHA256 identity; the public record identifies the new public bytes. JSON whitespace is compacted and private text is replaced, so public files must not be used as the original byte-pinned controls.

PRIVATE_ORIGINALS.json identifies the private original archive and its manifest separately. No archive, base64 shard, machine-code image, external library, original worker or execution controller is included. Embedded execution scripts and opaque encoded streams, if present, have explicit omission records with original encoded and decoded identities. Numerical raw-word hex strings are retained after decoded-byte inspection. Nested JSON strings and inline encoded tokens are inspected as well.

Personal home-directory prefixes and RFC1918/CGNAT IPv4 addresses use stable numbered placeholders shared across both projection namespaces. The private placeholder mapping is not published. OMISSIONS.json and PROJECTION_AUDIT.json state the projection scope and transformation counts. These records preserve existing numerical results, failure history and saved H status/nonce data; they are not a new behavioral qualification.

## Verification

Run python3 -I -B -S verify.py using the script's path. It requires only the Python standard library, reads the manifest and every public file, rejects extra or missing files and mismatched bytes, and checks the public text representations. MANIFEST.json lists every other member; the complete manifest's own SHA256 is provided in the publication handoff. The verifier performs no native build, test, replay, oracle invocation or archive restoration.
