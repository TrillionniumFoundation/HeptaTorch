# Integrated native scan/view build; the canonical default is unchanged.
HT_SCAN_VIEW_PYTHON ?= python3
HT_SCAN_VIEW_OUTPUT ?= /tmp/heptatorch-integrated-views
HT_SCAN_VIEW_BASIS ?=
HT_SCAN_VIEW_AGGREGATE ?=
HT_SCAN_VIEW_WORKERS ?= 4

.PHONY: native-scan-view-build
native-scan-view-build:
	@test -n "$(HT_SCAN_VIEW_BASIS)" || { echo "Set HT_SCAN_VIEW_BASIS to the completed 3924 native-first directory"; exit 2; }
	@test -n "$(HT_SCAN_VIEW_AGGREGATE)" || { echo "Set HT_SCAN_VIEW_AGGREGATE to the complete 3924 HIA aggregate"; exit 2; }
	$(HT_SCAN_VIEW_PYTHON) -I -S -B tools/current_runtime/scan_view_integration_v1/run.py \
		--repository "$(CURDIR)" --basis "$(HT_SCAN_VIEW_BASIS)" \
		--aggregate "$(HT_SCAN_VIEW_AGGREGATE)" --output "$(HT_SCAN_VIEW_OUTPUT)" \
		--workers "$(HT_SCAN_VIEW_WORKERS)"
