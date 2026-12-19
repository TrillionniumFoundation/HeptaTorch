"""Independent ordinary MSE Storage observations; no HIA state generates expected bytes."""
import hashlib,importlib.util,math,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
FIELDS=("dtype","element_size","shape","strides","numel","storage_bytes","storage_offset","version","requires_grad","is_leaf","is_view","retains_grad","logical_hex","storage_hex")
def need(v,m):
    if not v:raise ValueError(m)
def execute_base(torch,spec):
    path=HERE/"observer.py";raw=path.read_bytes()
    need(len(raw)==6809 and hashlib.sha256(raw).hexdigest()=="c180410d44809098c83f6cc2aabe368675092b0d355839e644a4a54f65c1bbf7","whole original fourteen-field Torch observer")
    ms=importlib.util.spec_from_file_location("tensor_leaf_original_observer",path);O=importlib.util.module_from_spec(ms);ms.loader.exec_module(O)
    row=dict(name=spec["name"],spec=spec,status="FAIL",node_order=[],nodes={},snapshot_count=0,error=None)
    def snap(name,t):
        value=O.observe(t)
        need(set(value)==set(FIELDS) and type(value["is_leaf"]) is bool and type(value["is_view"]) is bool,"all actual original Tensor fields")
        row["nodes"][name]=value;row["node_order"].append(name);row["snapshot_count"]+=1
    try:
        need(spec["dtype"]==0 and spec["requires_grad"] is False,"ordinary F32 no-grad MSE reference domain")
        def make(name):
            raw=bytearray.fromhex(spec[name])
            if not raw:return torch.empty(spec["shape"],dtype=torch.float32)
            return torch.frombuffer(raw,dtype=torch.float32).clone().reshape(spec["shape"]).clone()
        x=make("input_hex");target=make("target_hex")
        snap("input",x);snap("target",target)
        loss=torch.nn.functional.mse_loss(x,target,reduction=spec["reduction"])
        snap("loss",loss)
        need(row["node_order"]==spec["node_order"] and row["snapshot_count"]==spec["expected_snapshot_count"],"all independent declared Tensor objects")
        row.update(status="PASS_COMPLETE_REFERENCE_OBSERVATION")
    except BaseException:row["error"]=traceback.format_exc()
    return row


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
