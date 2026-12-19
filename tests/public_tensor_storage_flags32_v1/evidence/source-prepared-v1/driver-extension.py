

def _flag_state(torch):
    state = {
        "algorithms": torch.are_deterministic_algorithms_enabled(),
        "warn_only": torch.is_deterministic_algorithms_warn_only_enabled(),
        "fill_uninitialized_memory": torch.utils.deterministic.fill_uninitialized_memory,
    }
    need(all(type(value) is bool for value in state.values()), "actual Boolean deterministic state")
    return state


def _set_flag_state(torch, state):
    need(set(state) == {"algorithms", "warn_only", "fill_uninitialized_memory"}
         and all(type(value) is bool for value in state.values()), "complete Boolean state to restore")
    torch.use_deterministic_algorithms(state["algorithms"], warn_only=state["warn_only"])
    torch.utils.deterministic.fill_uninitialized_memory = state["fill_uninitialized_memory"]


def execute(torch, spec):
    before = _flag_state(torch)
    regime = spec["determinism"]
    need(set(regime) == {"algorithms", "fill_uninitialized_memory"}
         and all(type(value) is bool for value in regime.values()), "declared two-switch configuration")
    requested = dict(regime, warn_only=before["warn_only"])
    row = dict(name=spec["name"], spec=spec, status="FAIL", node_order=[], nodes={}, snapshot_count=0, error=None)
    entered = observed = None
    try:
        _set_flag_state(torch, requested)
        entered = _flag_state(torch)
        need(entered == requested, "actual configured flags before creating any Tensor")
        row = execute_base(torch, spec)
        observed = _flag_state(torch)
        need(observed == requested, "both flags unchanged throughout the complete original observations")
    except BaseException:
        row.update(status="FAIL", error=traceback.format_exc())
    finally:
        try:
            _set_flag_state(torch, before)
            after = _flag_state(torch)
            need(after == before, "entire original deterministic state restored even after failure")
        except BaseException:
            after = None
            row.update(status="FAIL", restoration_error=traceback.format_exc())
    row.update(determinism_before=before, determinism_requested=requested,
               determinism_entered=entered, determinism_observed=observed,
               determinism_after=after, deterministic_state_restored=after == before,
               deterministic_state_stable=entered == observed == requested,
               deterministic_fill_requested=regime["algorithms"] and regime["fill_uninitialized_memory"])
    return row
