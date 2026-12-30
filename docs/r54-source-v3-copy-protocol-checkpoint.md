# R54 SOURCE v3 and native copy protocol checkpoint

This checkpoint preserves four completed remote jobs and their exact original MCP responses. All four have durable terminal status and complete stdout/stderr EOF. It does not mark the full HIA PyTorch rewrite or any full-acceptance gate complete.

## Actual results

| Work | Job | Result |
| --- | --- | --- |
| Bind the completed 731-case and 1,068-case reference endpoints to the original native comparison entry | `1a2c6886138-49c7-20d8d` | Exit 0; endpoint binding only |
| Run the native comparison entry | `1a2c68f14e9-49c7-20ee9` | Exit 1; legacy tracked-copy refusal control failed |
| Materialize the corrected Query v3 controls | `1a2c6936aa5-49c7-20fb7` | Exit 0; 27 outputs, with the exact asset binding retained |
| Atomically preload SOURCE v3's fourteen fixed inputs | `1a2c6997623-49c7-210fd` | Exit 0; all fourteen complete readbacks verified |

## Native failure and repair boundary

The original native comparison entry reported `('controls/inherited-copy-grad-r0-d0', 'native transaction status', 0, 7)`. The inherited control requires rejection, while the existing shared copy implementation accepts a tracked floating-point copy for differentiable `Tensor.to`. The repair being prepared separates the existing protocol version cases at the copy entry and updates the public client to select the appropriate version. The shared differentiable-copy helper and the original refusal assertion remain in place. This checkpoint records the failure; it does not claim that the new entry or either comparison population has passed a rerun.

## SOURCE continuation

Query v3 separates lexical path composition from actual file access with `PurePosixPath`. The materialization report and complete query binding are included. The preloader's complete execution request contains all fourteen exact inputs, including the eight encoded source parts, and its report records their readback identities. The final SOURCE v3 installer and full SOURCE run still require execution. Matching cold/native admission remains unbound until that work succeeds.

## Preservation

`tools/current_runtime/r54_source_copy_checkpoint_v1/` contains original launch text and original process start, status, and stream responses for each job. The raw read responses preserve file identities without rewriting integer timestamps. The derived review is explicitly separate from those original responses.

A local ephemeral-volume reset removed some uncommitted preparation packages. Their prior local checks are not substituted for missing original artifacts, and lost MCP response bytes are not reconstructed. The original remote files and the complete source-preload request remain available. The next steps are actual SOURCE execution, a rebuilt native copy-entry check, and full semantic/Owner verification.
