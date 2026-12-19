# Normal-view query observer correction

The original source run and its complete failure are preserved at bf83076b1538f92e8de3051861b2d58ca4360f8c. The first normal offset view returned its live public base token in public query word11. The owning-only observer had hardcoded this field to0.

The observer now reads the existing private base node/generation from the full view descriptor, verifies the live earlier owning base, shared dtype/Storage/Version and complete typed Tensor binding, and obtains the expected public handle from that base descriptor. The original query byte comparison remains complete. The runner additionally checks that this expected base handle matches the prior normal public creation result. Original14 mathematical expected fields, all245 commands, numeric engine, literal Owner, full HIA source and execution limits are unchanged.

Before a new execution, the corrected observer was actually replayed on all28 complete reconstructed original Owner states and49 original observations. All6,353 assertions passed, including the previously failing full query. This is observation replay of existing actual states, not a new HIA run. The fresh run starts from an empty literal Owner and preserves its own full outcome separately.

complete-correction.json contains both entire old/new observer and runner sources, every exact edit with coordinate/global inverse, the complete replay result and original failure locators.
