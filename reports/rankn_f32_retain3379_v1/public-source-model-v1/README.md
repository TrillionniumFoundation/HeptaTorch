# Current3390 retained public source executions

Three complete executions of the exact published current3390 HIA source are retained here. Together they contain 320 public commands, 323 original entry attempts, and 134 complete Owner states. Every original request/reply and every complete initial-relative state delta is preserved. Each final original Owner inspection reports no live tensor nodes; retained allocator pages are not described as absent.

The F32 shared-binding case temporarily assigns a leaf gradient to a retained nonleaf gradient through public92, so the actual gradient private-reference count is two. Public53 executes the shared census, including retained matmul targets, and leaves the whole committed Owner unchanged. The original leaf binding is restored through the public interface before the subsequent backward and cleanup.

The F64 and F32 shared-inner cases execute A@B followed by m@m, retain both nonleaf gradients, and use a nonuniform seed. They check two backward cycles, fresh nonleaf Storage/Version objects, existing leaf accumulation, old private-only root-gradient reclamation, and held gradients after releasing graph parents. The F32 case records actual execution of all three modified F32 double-matmul predicates.

The initial shared-F32 run failed because public147 returned status9 for its multiply bound gradient. The complete failure and the same-whole-state public147/public202/public53 diagnosis are retained. The runner uses the existing public202 query/read route for this state; this publication does not claim to repair public147. The complete runner and the exact F64-to-F32 fixture derivation are included.

These are executions of the complete source model. They are not Python-composer, machine-code, or Torch executions. Native verification and the wider no-retain regression population remain separate gates, and production qualification remains HOLD.
