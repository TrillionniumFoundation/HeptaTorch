# Independent entry; safe to include from the repository Makefile.
HT3811_PYTHON ?= python3
HT3811_ENTRY := $(abspath $(dir $(lastword $(MAKEFILE_LIST))))/reproduce.py

.PHONY: native3811-reproduce
native3811-reproduce:
	$(if $(strip $(HT3811_OUTPUT)),,$(error Set HT3811_OUTPUT to a directory that does not exist))
	"$(HT3811_PYTHON)" -I -S -B "$(HT3811_ENTRY)" --output "$(HT3811_OUTPUT)" $(if $(filter 1,$(HT3811_BETA27)),--beta27,) $(if $(strip $(HT3811_COMPILER)),--compiler "$(HT3811_COMPILER)",) $(if $(strip $(HT3811_LINKER)),--linker "$(HT3811_LINKER)",) $(if $(strip $(HT3811_ORACLE48)),--oracle48 "$(HT3811_ORACLE48)",) $(if $(strip $(HT3811_ORACLE8)),--oracle8 "$(HT3811_ORACLE8)",) $(if $(strip $(HT3811_ORACLE_BETA27)),--oracle-beta27 "$(HT3811_ORACLE_BETA27)",)
