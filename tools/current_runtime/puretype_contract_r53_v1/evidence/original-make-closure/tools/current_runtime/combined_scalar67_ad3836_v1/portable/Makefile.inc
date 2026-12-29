# A fresh paired build of the complete combined HIA source.
HT3836_ROOT := $(abspath $(dir $(lastword $(MAKEFILE_LIST)))/../../../..)
HT3836_PYTHON ?= python3
HT3836_OUTPUT ?= $(CURDIR)/build/joint3836

.PHONY: native3836-build
native3836-build:
	"$(HT3836_PYTHON)" -I -S -B "$(HT3836_ROOT)/tools/current_runtime/combined_scalar67_ad3836_v1/portable/build.py" \
	  --repository "$(HT3836_ROOT)" --output "$(HT3836_OUTPUT)"
