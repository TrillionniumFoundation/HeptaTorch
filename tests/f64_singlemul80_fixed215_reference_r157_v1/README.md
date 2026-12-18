# Fixed215 single-gradient multiplication reference80

This separate source capsule projects each of the complete original single-gradient division80 cases to multiplication (opcode 3). It retains all literal input bits, geometry, gradient-side flags, public releases, retained targets and all original observation functions.

The declared population is 80 cases, 240 events, 204 backward calls, 24 mutations, 12 releases and 16 expected errors: 12 Saved-version errors and 4 freed-Saved errors. A left gradient needs the original right operand; a right gradient needs the original left operand. Only original cases 59, 65, 71 and 77 change their unsaved-right mutation action from backward_saved_error to the existing backward_after_unsaved_mutation route. That route still uses seed index 1 and retain_graph=False. The four prior unsaved-left actions remain unchanged. Both-operand mutations and every freed-Saved rejection remain intact.

The capsule retains all 34 complete parent sources and 18 whole-source inverse chains. Original fixed215 eleven checks, actual PID/argv, full private custody, the lock interval, source immutability, RNG, receipt and stream predicates remain in the actual runner. Source-proof.verify is pure source/data verification. It does not execute Torch, run the reference worker or give numerical qualification. The actual reference run must independently satisfy the declared operation/error counts.

Root: /data/heptatorch-ng6-singlemul80-fixed-reference-r157-v1
