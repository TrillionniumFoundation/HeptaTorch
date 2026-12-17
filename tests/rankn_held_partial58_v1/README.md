# Held direct-matmul partial58 regression

Eight scenarios: rank5/rank64, unary or outer-matmul child, retain0/1. The original entire Owner observer and all twenty-five source dependencies are retained. The probe records actual direct58 counts, child57 success or atomic failure, runtime10 payload, gradients at every phase, full Saved/descriptor lifecycle and whole Owner captures. Public gradient handles are released after each read so repeated observations never invent an additional reference-count assumption.

The independent fixed Torch observer records both successful and failed backward phases. Child-error gradient differences are kept explicit rather than treated as numerical success. The full forward case literals are preserved from four original16 cases.
