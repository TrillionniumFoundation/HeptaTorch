HEPTA_TORCH_PYTHON ?= python3
HT3924_LEAF_OUTPUT ?= build/native3924-leaf

.PHONY: native3924-leaf-build native3924-leaf-reproduce
native3924-leaf-build:
	$(HEPTA_TORCH_PYTHON) -I -S -B tools/current_runtime/detached_leaf3924_v1/build.py \
	  --output "$(HT3924_LEAF_OUTPUT)"

native3924-leaf-reproduce:
	$(HEPTA_TORCH_PYTHON) -I -S -B tools/current_runtime/detached_leaf3924_v1/build.py \
	  --output "$(HT3924_LEAF_OUTPUT)" --reproduce
