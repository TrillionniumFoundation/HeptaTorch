# Independent review of the five-axis 2912 source

The fixed source was read and independently inverted to every byte of its exact 2904 parent. Only the three geometry, plan and decode wrappers changed; 2,901 original functions remain byte-identical, and the three old wrappers remain complete aliases. The report and compressed evidence retain the full bodies and call edges of 26 reviewed functions.

The review covers the five-axis permutation, unsigned collision search, 18-bit weight packing, modular decoder, and the actual internal allocation and Hold lifetime chain. The packed weights originate in the unchanged gradient descriptor allocator. A successful plan holds 160 bytes; its caller saves the allocation's Hold before later stage allocations, and releases that same Hold after successful scattering.

The biased collision expression is bounded by 2^30, while its final shifted pair target is bounded by 2^29. Zero plane difference is still a collision candidate. All original typed arithmetic, Version logic, prior marker routes and empty routes retain their complete old bodies.

This is a source review. It launches neither a native runtime nor Torch, and transfers no numerical qualification. Error paths continue to rely on the original host shadow transaction rollback. The plan decoder is an internal consumer, not an arbitrary-memory validator. Its worst-case plane enumeration bound also remains a performance limit to test in suitable populations.

`review_source.py` records exact input identities and performs the complete parent inverse and caller checks. `complete-reviewed-functions.json.gz` contains complete function text, call edges and identities, rather than excerpts. `terminal.json` records the actual isolated Python source-check execution.
