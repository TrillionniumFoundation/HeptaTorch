# Complete current public runtime: fresh3838 -> Saved3840 -> floating-cumprod3844.
HT3844_RETAIN800_OUTPUT ?= $(CURDIR)/build/native3844-retain800
HT3844_RETAIN800_PYTHON ?= python3

.PHONY: native3844-retain800-build native-current-build
native3844-retain800-build:
	"$(HT3844_RETAIN800_PYTHON)" -I -S -B tools/current_runtime/float_cumprod3844_v1/portable-retain800/build.py \
	  --repository "$(CURDIR)" \
	  --output "$(HT3844_RETAIN800_OUTPUT)"

native-current-build: native3844-retain800-build
