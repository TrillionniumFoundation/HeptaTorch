# Complete source chain, two fresh native builds, and optional finite regressions.
HT_F64_CLONE_DIRTY_ROOT := $(abspath $(dir $(lastword $(MAKEFILE_LIST)))/../../..)
HT_F64_CLONE_DIRTY_PYTHON ?= python3
HT_F64_CLONE_DIRTY_OUTPUT ?= /tmp/heptatorch-f64-clone-dirty-public
HT_F64_CLONE_DIRTY_BASIS ?=
HT_F64_CLONE_DIRTY_AGGREGATE ?=
HT_F64_CLONE_DIRTY_WORKERS ?= 4

.PHONY: native-f64-clone-dirty-build native-f64-clone-dirty-reproduce
native-f64-clone-dirty-build:
	@test -n "$(HT_F64_CLONE_DIRTY_BASIS)" || { echo "Set HT_F64_CLONE_DIRTY_BASIS to the completed 3924 native-first directory"; exit 2; }
	@test -n "$(HT_F64_CLONE_DIRTY_AGGREGATE)" || { echo "Set HT_F64_CLONE_DIRTY_AGGREGATE to the complete 3924 HIA aggregate"; exit 2; }
	"$(HT_F64_CLONE_DIRTY_PYTHON)" -I -S -B "$(HT_F64_CLONE_DIRTY_ROOT)/tools/current_runtime/f64_clone_dirty_public_v1/run.py" \
		--repository "$(HT_F64_CLONE_DIRTY_ROOT)" --basis "$(HT_F64_CLONE_DIRTY_BASIS)" \
		--aggregate "$(HT_F64_CLONE_DIRTY_AGGREGATE)" --output "$(HT_F64_CLONE_DIRTY_OUTPUT)" \
		--workers "$(HT_F64_CLONE_DIRTY_WORKERS)"

native-f64-clone-dirty-reproduce:
	@test -n "$(HT_F64_CLONE_DIRTY_BASIS)" || { echo "Set HT_F64_CLONE_DIRTY_BASIS to the completed 3924 native-first directory"; exit 2; }
	@test -n "$(HT_F64_CLONE_DIRTY_AGGREGATE)" || { echo "Set HT_F64_CLONE_DIRTY_AGGREGATE to the complete 3924 HIA aggregate"; exit 2; }
	"$(HT_F64_CLONE_DIRTY_PYTHON)" -I -S -B "$(HT_F64_CLONE_DIRTY_ROOT)/tools/current_runtime/f64_clone_dirty_public_v1/run.py" \
		--repository "$(HT_F64_CLONE_DIRTY_ROOT)" --basis "$(HT_F64_CLONE_DIRTY_BASIS)" \
		--aggregate "$(HT_F64_CLONE_DIRTY_AGGREGATE)" --output "$(HT_F64_CLONE_DIRTY_OUTPUT)" \
		--workers "$(HT_F64_CLONE_DIRTY_WORKERS)" --reproduce
