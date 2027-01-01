# Fixed CI artifact custody through immutable Git objects

This once workflow preserves artifact18416819240 from the original failed run53180933313/attempt1. The request fixes its18,544,719-byte extent,complete SHA256 and original commit. It does not repeat the failed CI or execute any ZIP member.

The transport worker checks all three pinned input bodies and Python syntax before running under the unchanged bounded-process wrapper. Its own limits are60 CPU seconds,180 wall seconds,512MiB andnice19. The complete archive is checked against the original API digest;every member is streamed to EOF and checked by CRC,SHA256 and Git identity. Canonical393216-byte parts preserve the raw ZIP,including every original report byte.

The job uses its scoped repository token for artifact metadata and immutable blob creation/readback. The only write endpoint admitted by the program is Git's create-blob API. It never writes a commit,branch or ref. Download redirects receive no repository authorization header,and transfer URLs and credentials are never serialized. The root agent remains the only main/ref writer.

Every created body is read back through Git before the complete index is published. Original metadata bytes and the complete ZIP remain distinct from generated observations. The whole original worker REPORT and wrapper TERMINAL are emitted as bounded canonical base64 records in the job log;the temporary execution directory is also retained as an artifact. The root subsequently reads the index and every part independently before publishing their paths.

This is a separate transport identity. Its completion cannot turn the original failed build into a pass,and it grants no source,native,Owner or full PyTorch qualification.
