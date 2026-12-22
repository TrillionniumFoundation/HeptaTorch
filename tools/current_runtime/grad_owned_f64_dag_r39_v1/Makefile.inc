# Explicit owned-gradient F64/DAG candidate. Every output must be fresh.
GRAD_OWNED_F64_DAG_PYTHON ?= python3
GRAD_OWNED_F64_DAG_OUTPUT ?= $(abspath ../heptatorch-grad-owned-r39-build)
GRAD_OWNED_F64_DAG_ARCHIVE ?=
GRAD_OWNED_F64_DAG_CHECK_OUTPUT ?= $(abspath ../heptatorch-grad-owned-r39-check)
GRAD_OWNED_F64_DAG_PACKET ?= $(CURDIR)/tools/current_runtime/abs_softplus_logsigmoid_joint_v1
GRAD_OWNED_F64_DAG_TIMEOUT ?= 600
GRAD_OWNED_F64_DAG_TRANSPORT = $(if $(strip $(GRAD_OWNED_F64_DAG_ARCHIVE)),--archive "$(GRAD_OWNED_F64_DAG_ARCHIVE)",--packet "$(GRAD_OWNED_F64_DAG_PACKET)")

.PHONY: grad-owned-f64-dag-runtime-r39 grad-owned-f64-dag-source-r39
grad-owned-f64-dag-runtime-r39:
	$(GRAD_OWNED_F64_DAG_PYTHON) -I -S -B tools/current_runtime/grad_owned_f64_dag_r39_v1/build.py \
	  --output "$(GRAD_OWNED_F64_DAG_OUTPUT)" \
	  $(GRAD_OWNED_F64_DAG_TRANSPORT) --timeout "$(GRAD_OWNED_F64_DAG_TIMEOUT)"

grad-owned-f64-dag-source-r39:
	$(GRAD_OWNED_F64_DAG_PYTHON) -I -S -B tools/current_runtime/grad_owned_f64_dag_r39_v1/build.py \
	  --output "$(GRAD_OWNED_F64_DAG_OUTPUT)" \
	  $(GRAD_OWNED_F64_DAG_TRANSPORT) --timeout "$(GRAD_OWNED_F64_DAG_TIMEOUT)" --source-only

.PHONY: grad-owned-f64-dag-check-r39
grad-owned-f64-dag-check-r39:
	$(GRAD_OWNED_F64_DAG_PYTHON) -I -S -B tools/current_runtime/grad_owned_f64_dag_r39_v1/check.py \
	  --output "$(GRAD_OWNED_F64_DAG_CHECK_OUTPUT)" \
	  $(GRAD_OWNED_F64_DAG_TRANSPORT) --timeout "$(GRAD_OWNED_F64_DAG_TIMEOUT)"
