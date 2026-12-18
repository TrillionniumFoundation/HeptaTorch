
# Source-only composition and capacity-aware partitioning of the frozen core.
# The historical 3670 native link and N-D numerical failures remain open.
COMBINED_CORE3670_SOURCE_OUTPUT ?= build/combined-core3670-source
COMBINED_CORE3670_PARTITION_OUTPUT ?= build/combined-core3670-partition
.PHONY: combined-core3670-source combined-core3670-partition
combined-core3670-source: weighted-rmsprop-saved3595-source
	python3 -I -S -B tools/current_runtime/combined_core3670_v3/compose.py \
	  --parent "$(WEIGHTED_RMSPROP_SAVED3595_SOURCE_OUTPUT)/aggregate.hepta" \
	  --output "$(COMBINED_CORE3670_SOURCE_OUTPUT)"

combined-core3670-partition: combined-core3670-source
	python3 -I -S -B tools/current_runtime/combined_core3670_v3/partition.py \
	  --runtime "$(COMBINED_CORE3670_SOURCE_OUTPUT)/aggregate.hepta" \
	  --rng "$(CURDIR)/tools/current_runtime/combined_core3670_v3/frozen-builder/tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta" \
	  --owners "$(CURDIR)/tools/current_runtime/combined_core3670_v3/frozen-builder/tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta" \
	  --name combined-core-public3670 --prefix combinedcore3670 \
	  --output "$(COMBINED_CORE3670_PARTITION_OUTPUT)"
