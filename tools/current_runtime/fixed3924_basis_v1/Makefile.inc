# Standalone checkout entry. The repository root Makefile stays unchanged.
HT_FIXED3924_ROOT := $(abspath $(dir $(lastword $(MAKEFILE_LIST)))/../../..)
HT_FIXED3924_PYTHON ?= python3
HT_FIXED3924_OUTPUT ?= /tmp/heptatorch-fixed3924-basis
HT_FIXED3924_WORKERS ?= 4
HT_F64_STRIDED_CHECKOUT_OUTPUT ?= /tmp/heptatorch-f64-strided-checkout
HT_F64_MATMUL_CHECKOUT_OUTPUT ?= /tmp/heptatorch-f64-matmul-checkout

.PHONY: native3924-restore-basis native-f64-strided-checkout-build native-f64-strided-checkout-reproduce native-f64-matmul-checkout-build native-f64-matmul-checkout-reproduce
native3924-restore-basis:
	"$(HT_FIXED3924_PYTHON)" -I -S -B "$(HT_FIXED3924_ROOT)/tools/current_runtime/fixed3924_basis_v1/restore.py" --repository "$(HT_FIXED3924_ROOT)" --output "$(HT_FIXED3924_OUTPUT)"

native-f64-strided-checkout-build:
	"$(HT_FIXED3924_PYTHON)" -I -S -B "$(HT_FIXED3924_ROOT)/tools/current_runtime/fixed3924_basis_v1/run.py" --repository "$(HT_FIXED3924_ROOT)" --entry f64-strided --output "$(HT_F64_STRIDED_CHECKOUT_OUTPUT)" --workers "$(HT_FIXED3924_WORKERS)"

native-f64-strided-checkout-reproduce:
	"$(HT_FIXED3924_PYTHON)" -I -S -B "$(HT_FIXED3924_ROOT)/tools/current_runtime/fixed3924_basis_v1/run.py" --repository "$(HT_FIXED3924_ROOT)" --entry f64-strided --output "$(HT_F64_STRIDED_CHECKOUT_OUTPUT)" --workers "$(HT_FIXED3924_WORKERS)" --reproduce

native-f64-matmul-checkout-build:
	"$(HT_FIXED3924_PYTHON)" -I -S -B "$(HT_FIXED3924_ROOT)/tools/current_runtime/fixed3924_basis_v1/run.py" --repository "$(HT_FIXED3924_ROOT)" --entry f64-matmul --output "$(HT_F64_MATMUL_CHECKOUT_OUTPUT)" --workers "$(HT_FIXED3924_WORKERS)"

native-f64-matmul-checkout-reproduce:
	"$(HT_FIXED3924_PYTHON)" -I -S -B "$(HT_FIXED3924_ROOT)/tools/current_runtime/fixed3924_basis_v1/run.py" --repository "$(HT_FIXED3924_ROOT)" --entry f64-matmul --output "$(HT_F64_MATMUL_CHECKOUT_OUTPUT)" --workers "$(HT_FIXED3924_WORKERS)" --reproduce
