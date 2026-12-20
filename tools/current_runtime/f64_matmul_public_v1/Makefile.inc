# Complete source chain, two fresh native builds, and optional finite regressions.
HT_F64_MATMUL_ROOT := $(abspath $(dir $(lastword $(MAKEFILE_LIST)))/../../..)
HT_F64_MATMUL_PYTHON ?= python3
HT_F64_MATMUL_OUTPUT ?= /tmp/heptatorch-f64-matmul-public
HT_F64_MATMUL_BASIS ?=
HT_F64_MATMUL_AGGREGATE ?=
HT_F64_MATMUL_WORKERS ?= 4

.PHONY: native-f64-matmul-build native-f64-matmul-reproduce
native-f64-matmul-build:
	@test -n "$(HT_F64_MATMUL_BASIS)" || { echo "Set HT_F64_MATMUL_BASIS to the completed 3924 native-first directory"; exit 2; }
	@test -n "$(HT_F64_MATMUL_AGGREGATE)" || { echo "Set HT_F64_MATMUL_AGGREGATE to the complete 3924 HIA aggregate"; exit 2; }
	"$(HT_F64_MATMUL_PYTHON)" -I -S -B "$(HT_F64_MATMUL_ROOT)/tools/current_runtime/f64_matmul_public_v1/run.py" \
		--repository "$(HT_F64_MATMUL_ROOT)" --basis "$(HT_F64_MATMUL_BASIS)" \
		--aggregate "$(HT_F64_MATMUL_AGGREGATE)" --output "$(HT_F64_MATMUL_OUTPUT)" \
		--workers "$(HT_F64_MATMUL_WORKERS)"

native-f64-matmul-reproduce:
	@test -n "$(HT_F64_MATMUL_BASIS)" || { echo "Set HT_F64_MATMUL_BASIS to the completed 3924 native-first directory"; exit 2; }
	@test -n "$(HT_F64_MATMUL_AGGREGATE)" || { echo "Set HT_F64_MATMUL_AGGREGATE to the complete 3924 HIA aggregate"; exit 2; }
	"$(HT_F64_MATMUL_PYTHON)" -I -S -B "$(HT_F64_MATMUL_ROOT)/tools/current_runtime/f64_matmul_public_v1/run.py" \
		--repository "$(HT_F64_MATMUL_ROOT)" --basis "$(HT_F64_MATMUL_BASIS)" \
		--aggregate "$(HT_F64_MATMUL_AGGREGATE)" --output "$(HT_F64_MATMUL_OUTPUT)" \
		--workers "$(HT_F64_MATMUL_WORKERS)" --reproduce
