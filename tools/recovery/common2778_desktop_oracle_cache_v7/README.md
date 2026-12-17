# Fresh P7 with explicit POSIX creation mask

P6's real Torch and NumPy installation stages both passed, but its unchanged original immutable-member validation failed. A complete read of all 12,567 installed members found no content difference: 12,405 modes were 0600 rather than 0644 and 162 were 0711 rather than 0755. The diagnostic process observed mask 0077; the prior installation did not record its historical mask.

This successor creates another fresh prefix and explicitly selects process creation mask 0022 before invoking the entire byte-identical v6 installer. It preserves the old failed environment and every original permission predicate. It does not repair permissions on the old installation or copy its environment. The v6 original 120/600/180/240-second stages, resource floors, full provenance functions, real pip reports and PEP610 generation remain unchanged. The launcher captures its real invocation and source bytes separately, restores its own prior mask on exit, and grants no HIA numerical qualification.

At source publication this is a preparation/launcher implementation, not a successful new Oracle installation.
