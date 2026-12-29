# A fresh paired build of the complete combined HIA source.
HT3836_RETAIN800_ROOT := $(abspath $(dir $(lastword $(MAKEFILE_LIST)))/../../../..)
HT3836_RETAIN800_PYTHON ?= python3
HT3836_RETAIN800_OUTPUT ?= $(CURDIR)/build/joint3836-retain800

.PHONY: native3836-retain800-build
native3836-retain800-build:
	"$(HT3836_RETAIN800_PYTHON)" -I -S -B "$(HT3836_RETAIN800_ROOT)/tools/current_runtime/combined_scalar67_ad3836_v1/portable-retain800/build.py" \
	  --repository "$(HT3836_RETAIN800_ROOT)" --output "$(HT3836_RETAIN800_OUTPUT)"

HT3836_RETAIN800_REPRO_OUTPUT ?= $(CURDIR)/build/joint3836-retain800-regressions

.PHONY: native3836-retain800-reproduce
native3836-retain800-reproduce:
	"$(HT3836_RETAIN800_PYTHON)" -I -S -B "$(HT3836_RETAIN800_ROOT)/tools/current_runtime/combined_scalar67_ad3836_v1/portable-retain800/reproduce.py" \
	  --repository "$(HT3836_RETAIN800_ROOT)" --output "$(HT3836_RETAIN800_REPRO_OUTPUT)"
