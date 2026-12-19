# Public Tensor inspection protocol v1

This component keeps the complete original HTORCH03 frame and entry bodies under exact declaration aliases. The public wrappers choose the new branch only for the distinct eight-byte request magic HTINSP01. Every original HTORCH03 command, including opcode 96/query 2 refusal, retains the original route.

The new request is exactly 96 bytes: eight-byte HTINSP01 magic, then little-endian u64 command_count=1, total_bytes=96, protocol_version=1, followed by one eight-u64 command [96, live_public_Tensor_handle, 2, 0, 0, 0, 0, 0]. The existing owned service envelope is unchanged. Replies keep the complete HTORSP03 framing and existing error rules. A successful record returns five u64 words: dtype, element size, Tensor incarnation, is_leaf, is_view.

The two flags use the existing operation-kind predicate and the actual descriptor view field. Full existing public handle, rank-N geometry, view refresh, command-finish, transaction and response-capacity paths remain in the private complete-body route. The original owned-state helper is unchanged. No address or owner capability is accepted from the request.

Other commands and query values in HTINSP01 are rejected before any Tensor operation. Unsupported protocol versions and malformed sizes return the original malformed-frame status. Storage serialization is not implemented in this protocol version; a later explicit version will be required to add it without changing this version's refusal domain.

The failed ABI assumption in the former HTORCH03/mode2 candidate remains recorded. Its successful cold build does not qualify this new source. The complete 3700-function parent, all 17 ancestor inverses, original SSA/ABI/DAG and 32768 call-site partition gates remain required. No native, Torch, original14, full35 or Owner qualification is transferred.
