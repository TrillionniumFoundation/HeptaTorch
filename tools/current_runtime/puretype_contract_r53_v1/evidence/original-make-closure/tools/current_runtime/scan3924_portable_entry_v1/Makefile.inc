HT3924_RETAIN800_OUTPUT ?= build/native3924-retain800

.PHONY: native3924-retain800-build
native3924-retain800-build:
	$(HEPTA_TORCH_PYTHON) -I -S -B tools/current_runtime/scan3924_portable_entry_v1/run-tracked-leaf.py \
	  --source-lock-sha256 e4a7ffc10b2f47794d0a0a18315d79785375008bfea8283786a6e287274ed3d6 \
	  --output "$(HT3924_RETAIN800_OUTPUT)"
