# Complete joint3838 source, paired native build and current physical admission.
HT3838_RETAIN800_ROOT := $(abspath $(dir $(lastword $(MAKEFILE_LIST)))/../../..)
HT3838_RETAIN800_PYTHON ?= python3
HT3838_RETAIN800_OUTPUT ?= $(CURDIR)/build/joint3838-retain800

.PHONY: native3838-retain800-build
native3838-retain800-build:
	"$(HT3838_RETAIN800_PYTHON)" -I -S -B "$(HT3838_RETAIN800_ROOT)/tools/current_runtime/f32_saved_fill_incoming3838_v1/portable-retain800/build.py" \
	  --repository "$(HT3838_RETAIN800_ROOT)" --output "$(HT3838_RETAIN800_OUTPUT)"
