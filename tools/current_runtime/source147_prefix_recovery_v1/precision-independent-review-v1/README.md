# Independent prefix-reader review

The complete reviewed reader is f05d98540e57291f6b78bd8faf9d33a494daba66 (7,841 bytes). The source review and independent small V8 execution completed in 244 ms: all 92 gzip byte prefixes from three original fixtures and 3,585 tar byte prefixes from an independent two-member USTAR fixture passed.

Stored bytes advance the output length only after a complete RHS read. Complete literal/match tokens, backward-distance bounds, dynamic-tree validity, decoded caps, full tar body/padding and both end blocks are checked. An actual source mutant that increments output length before reading a stored byte was rejected: the original returns zero bytes at the 15-byte prefix, while the mutant fabricates one zero byte.

The reviewed version has a compressed-input boundary gap. It limits decoded output but not input length: stored alignment becomes negative at bit position 2^31, and the byte-index shift wraps at 2^32. Exact arithmetic counterexamples are retained without a giant allocation. The source owner confirmed the actual 16,695,296-byte archive and 10,616,832-byte prefix do not reach that boundary and is adding a 128 MiB input precondition. This report retains the original version's actual identity.

Truncated gzip output never claims complete CRC/ISIZE/EOF. Every recovered tar member still requires its independent fixed full identity. The original large capsule was not decoded or admitted by this review. No H/local process, native model or SOURCE gate was run.

COMPLETE_REVIEW_PARTS.json binds all seven stored UTF-8 parts and their exact 1,349,536-byte join (SHA256 9b9cfa71017b13cb826013f061cc943e4eee16a999e1123767724b6241dd0f1c). The complete-document Git identity is computed from that join; the seven parts are the stored Git objects. The entire independent fixture data, every outcome and mutant inverse are retained.
