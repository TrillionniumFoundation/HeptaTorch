# F64 high-rank package: one-file transport

This independent transport adds UTF-8 base64 chunks for the one original file that exceeds the MCP single-request limit: package/evidence/public-cold.tar.xz, **12,966,136 bytes**, Git blob **406ee54e0591104016066d4791bfa99f757acf37**. Every chunk represents at most 524,288 decoded bytes.

The original namespace is **tools/current_runtime/f64_highrank_saved_r46_v1**. It supplies 173 unchanged original paths. This transport reconstructs the remaining file in a fresh output repository and checks the entire original **174-file / 44,685,345-byte** publication, including the unchanged inner **162-file** package. It does not claim that all 174 paths are directly published in the original namespace.

The unchanged original 174-file publication index is included as package/ORIGINAL174_PUBLISH_FILES.json. CONTRACT.json binds every original path, complete byte length, SHA-256 and Git blob identity, and every encoded/decoded chunk. The 173-path original scope has Git tree **4a14d60d6de117ae81408dbc8f9c2308889aba7d**; the complete materialized 174-path scope has tree **866188f00b29d71e118aa67361ffc7d95fde5a22**. The output uses the original Git file mode 100644. Original frozen filesystem files are only read and never chmodded or modified.

## Public restore and unchanged evidence verifier

Use a checkout containing the 173 original F64 paths and both transport namespaces. The missing large file must remain absent from that source scope; exact membership is enforced. Use a new output directory. The public entry reads all 173 original paths in full, verifies all original byte/blob pins, decodes and verifies all 25 chunks, then materializes and rereads all 174 files. It also verifies the original inner INPUTS.json and all 162 inner files.

~~~sh
REPOSITORY=/absolute/checkout
TRANSPORT="$REPOSITORY/tools/current_runtime/f64_highrank_transport_r46_v1"
OUTPUT=/absolute/new-output-repository

/usr/bin/python3 -I -B -S "$TRANSPORT/package/materialize.py" \
  --repository "$REPOSITORY" --output "$OUTPUT" \
  --inputs-sha256 c7ba1ba24f0e245c169b2f06b3181a2ce2ba39009cace9fd7e56f9a5c02349dd

/usr/bin/python3 -I -B -S \
  "$OUTPUT/tools/current_runtime/f64_highrank_saved_r46_v1/package/verify_evidence.py" \
  --inputs-sha256 c73da69617dcc9ac0e78f13f3109c6f5f8387ac80b29a890f1a9e745a052d1a5 \
  --output /absolute/new-verification-directory
~~~

The second command is the original, unchanged public verifier. It verifies the entire original package, the source and original72 control packets, every complete archived byte and captured authoritative job, without rerunning numerical cases. Qualification records identify actual executions of both commands, followed by an independent complete 174-file and 162-file readback.

This is a transport-only publication. It retains the original ac781dca98dc53640d99775878fd9a553ef22b0a657d438a47c50f79efcf8123 image identity, original controls, failures and qualification scope. It changes no implementation, source, tests, comparison rule, native image or original manifest, and grants no qualification to a different image. The original package remains the authority for numerical scope and limitations.

The local executed checkout is a complete original-manifest-bound mirror of the 173-path scope, with the large original file absent. Root's separate publication receipt establishes which commit contains those 173 paths and this transport; publication must not describe the missing original path as directly present in Git.
