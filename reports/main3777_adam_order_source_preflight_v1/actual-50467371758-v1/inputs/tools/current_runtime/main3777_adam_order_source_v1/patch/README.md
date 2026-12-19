# Adam parameter scalar order on the immutable common3700 parent

Replace only the complete owned_adam_element and owned_amsgrad_element4 bodies. Each body has five exact reversible instruction edits. The previous expression computes lr*(exp_avg/bias1)/denom. The candidate computes the negative F32 scalar lr/bias1 first, then parameter + scalar*exp_avg/denom in the fixed Torch CPU addcdiv order. Existing powuf, gradient and moment updates, denominator, layout, lifecycle, and AdamW parameter-decay bodies are unchanged.

The fixed 16-case matrix has exact F32 bias corrections; converting its Python scalar result to F32 equals the candidate divf result. All 480 saved-state parameter tails exactly match its existing reference. This is a focused diagnosis and reversible patch, not complete native qualification or proof for other bias-correction domains. The original 72-word native failure and all original fixed observations remain immutable.

A successor composer must bind this nine-file source package and the entire original3700 source, execute every original component producer, preserve all17 ancestor inverses and all original source/mode/partition/32768-call gates, prove only these two complete functions changed, and use independent output directories for the original-budget paired cold build and public16 strict comparison.
