# Complete source chain, two fresh native builds, and optional finite regressions.
HT_F64_CLONE_PARENT_ROOT := $(abspath $(dir $(lastword $(MAKEFILE_LIST)))/../../..)
HT_F64_CLONE_PARENT_PYTHON ?= python3
HT_F64_CLONE_PARENT_OUTPUT ?= /tmp/heptatorch-f64-clone-parent-public
HT_F64_CLONE_PARENT_BASIS ?=
HT_F64_CLONE_PARENT_AGGREGATE ?=
HT_F64_CLONE_PARENT_WORKERS ?= 4

.PHONY: native-f64-clone-parent-build native-f64-clone-parent-reproduce
native-f64-clone-parent-build:
	@test -n "$(HT_F64_CLONE_PARENT_BASIS)" || { echo "Set HT_F64_CLONE_PARENT_BASIS to the completed 3924 native-first directory"; exit 2; }
	@test -n "$(HT_F64_CLONE_PARENT_AGGREGATE)" || { echo "Set HT_F64_CLONE_PARENT_AGGREGATE to the complete 3924 HIA aggregate"; exit 2; }
	"$(HT_F64_CLONE_PARENT_PYTHON)" -I -S -B "$(HT_F64_CLONE_PARENT_ROOT)/tools/current_runtime/f64_clone_parent_public_v1/run.py" \
		--repository "$(HT_F64_CLONE_PARENT_ROOT)" --basis "$(HT_F64_CLONE_PARENT_BASIS)" \
		--aggregate "$(HT_F64_CLONE_PARENT_AGGREGATE)" --output "$(HT_F64_CLONE_PARENT_OUTPUT)" \
		--workers "$(HT_F64_CLONE_PARENT_WORKERS)"

native-f64-clone-parent-reproduce:
	@test -n "$(HT_F64_CLONE_PARENT_BASIS)" || { echo "Set HT_F64_CLONE_PARENT_BASIS to the completed 3924 native-first directory"; exit 2; }
	@test -n "$(HT_F64_CLONE_PARENT_AGGREGATE)" || { echo "Set HT_F64_CLONE_PARENT_AGGREGATE to the complete 3924 HIA aggregate"; exit 2; }
	"$(HT_F64_CLONE_PARENT_PYTHON)" -I -S -B "$(HT_F64_CLONE_PARENT_ROOT)/tools/current_runtime/f64_clone_parent_public_v1/run.py" \
		--repository "$(HT_F64_CLONE_PARENT_ROOT)" --basis "$(HT_F64_CLONE_PARENT_BASIS)" \
		--aggregate "$(HT_F64_CLONE_PARENT_AGGREGATE)" --output "$(HT_F64_CLONE_PARENT_OUTPUT)" \
		--workers "$(HT_F64_CLONE_PARENT_WORKERS)" --reproduce
