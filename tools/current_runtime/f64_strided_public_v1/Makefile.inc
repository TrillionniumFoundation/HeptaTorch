# Complete source chain, two fresh native builds, and optional finite regressions.
HT_F64_STRIDED_ROOT := $(abspath $(dir $(lastword $(MAKEFILE_LIST)))/../../..)
HT_F64_STRIDED_PYTHON ?= python3
HT_F64_STRIDED_OUTPUT ?= /tmp/heptatorch-f64-strided-public
HT_F64_STRIDED_BASIS ?=
HT_F64_STRIDED_AGGREGATE ?=
HT_F64_STRIDED_WORKERS ?= 4

.PHONY: native-f64-strided-build native-f64-strided-reproduce
native-f64-strided-build:
	@test -n "$(HT_F64_STRIDED_BASIS)" || { echo "Set HT_F64_STRIDED_BASIS to the completed 3924 native-first directory"; exit 2; }
	@test -n "$(HT_F64_STRIDED_AGGREGATE)" || { echo "Set HT_F64_STRIDED_AGGREGATE to the complete 3924 HIA aggregate"; exit 2; }
	"$(HT_F64_STRIDED_PYTHON)" -I -S -B "$(HT_F64_STRIDED_ROOT)/tools/current_runtime/f64_strided_public_v1/run.py" \
		--repository "$(HT_F64_STRIDED_ROOT)" --basis "$(HT_F64_STRIDED_BASIS)" \
		--aggregate "$(HT_F64_STRIDED_AGGREGATE)" --output "$(HT_F64_STRIDED_OUTPUT)" \
		--workers "$(HT_F64_STRIDED_WORKERS)"

native-f64-strided-reproduce:
	@test -n "$(HT_F64_STRIDED_BASIS)" || { echo "Set HT_F64_STRIDED_BASIS to the completed 3924 native-first directory"; exit 2; }
	@test -n "$(HT_F64_STRIDED_AGGREGATE)" || { echo "Set HT_F64_STRIDED_AGGREGATE to the complete 3924 HIA aggregate"; exit 2; }
	"$(HT_F64_STRIDED_PYTHON)" -I -S -B "$(HT_F64_STRIDED_ROOT)/tools/current_runtime/f64_strided_public_v1/run.py" \
		--repository "$(HT_F64_STRIDED_ROOT)" --basis "$(HT_F64_STRIDED_BASIS)" \
		--aggregate "$(HT_F64_STRIDED_AGGREGATE)" --output "$(HT_F64_STRIDED_OUTPUT)" \
		--workers "$(HT_F64_STRIDED_WORKERS)" --reproduce
