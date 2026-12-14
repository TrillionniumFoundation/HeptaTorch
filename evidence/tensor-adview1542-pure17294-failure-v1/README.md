# Original pure replay installation failure17294

Original job1a2737659d9-10ced-17294 exited1 before the pure replay entry. Its complete stdout was0 bytes and stderr278 bytes; the original launch, terminal and both stream EOFs are preserved. The installer failed its first file check after creating README.md: the complete2412-byte body and SHA matched the frozen source, while the actual mode was0600 and the required mode0644. The installer had not explicitly applied fchmod after creation.

Root independently checked the whole README against the frozen13-file payload and the original file_info version. Separate authority and output path probes returned explicit FileNotFoundError. The origin listing was empty. These directory listings are gitignore-aware; they are not a complete filesystem census.

The frozen13 replay sources, original112 producer inputs, original native16970 result and all74 captured files remain unchanged. No pure semantic qualification is credited. A separate resume request must first inspect the full partial directory with scandir, bind the original README version, repair only that mode and explicitly set modes on newly created remaining files. The failed job must remain preserved; this evidence does not authorize an automatic retry.

The five JSON files here retain the original first response, full original H, initial physical observation, partial read-only scope and root failure review. [The frozen pure source package](../tensor-adview1542-pure4-source-v1/README.md) remains its original pre-execution snapshot.
