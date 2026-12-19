# Complete joint3837 source and paired native build with every canonical800 definition.
HT3837_RETAIN800_ROOT := $(abspath $(dir $(lastword $(MAKEFILE_LIST)))/../../..)
HT3837_RETAIN800_PYTHON ?= python3
HT3837_RETAIN800_OUTPUT ?= $(CURDIR)/build/joint3837-retain800

.PHONY: native3837-retain800-build
native3837-retain800-build:
	"$(HT3837_RETAIN800_PYTHON)" -I -S -B "$(HT3837_RETAIN800_ROOT)/tools/current_runtime/joint3837_fill_reshape_v1/portable-retain800/build.py" \
	  --repository "$(HT3837_RETAIN800_ROOT)" --output "$(HT3837_RETAIN800_OUTPUT)"
