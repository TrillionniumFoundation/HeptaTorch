"""Preserve the complete original graph gates and select the exact2544 image."""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = ROOT / "tests/rankn_extensions_autograd_v4"
DERIVER_SHA = "c74d3213051e7e1d4c98988b527f131c6866e7c35bde742ee740bc87d6ced09c"
PINS = {
    "adapter": "93112c0b4a6c36907373d5054cbecb598d6346e85e722b460fd1500ac9b1bc4c",
    "run": "244e9bdde28c31d0dc5d00f75f74dfd9e151b823a5d9f2856542f927d523d8bc",
    "replay": "af04e46edb6ef95f35cfcdefafb41b53572d12b89f53d3692aa7419e3b62a9b3",
}
BODIES = {
    "adapter": "c474b0c5741dc6f6debec46def3767890938ceb2760bc9fd3af9d03cd94bd83d",
    "run": "8adbe7c7f378056231af31d68a29565a2c9592d974f58e3e6d701187eaf0045c",
    "replay": "dabb635ba9eed75437a642d61273d24c546643e8a603fc203bfa1eaa52a2802e",
}
UTILITY = ROOT / "tests/triangle_integrated_original35_v1/admission.py"
UTILITY_SHA = "cd89a6cc3625baddc53eea95365870910641fedfec2a8430feb84cc7bdbd573a"
spec = importlib.util.spec_from_file_location("extensions2544_graph_inverse_utilities", UTILITY)
utility = importlib.util.module_from_spec(spec)
spec.loader.exec_module(utility)
utility.read(UTILITY, UTILITY_SHA)
utility.read(OLD / "derive.py", DERIVER_SHA)
spec = importlib.util.spec_from_file_location("extensions2544_previous_graph_profile", OLD / "derive.py")
previous = importlib.util.module_from_spec(spec)
spec.loader.exec_module(previous)


def derive(name):
    wrapper = utility.read(OLD / (name + ".py"), PINS[name])
    raw, preceding = previous.derive(name)
    utility.need(utility.identity(raw)["sha256"] == BODIES[name]
                 and preceding["complete_original_inverse"] is True,
                 "entire original executed2537 graph body and all predecessor inverses")
    allowed = {"derive"} if name == "adapter" else {"main"}
    body, proof = utility.edited(raw, [
        (b"2537", b"2544", raw.count(b"2537"),
         "only the selected final-image labels and complete function count"),
    ], allowed_functions=allowed)
    proof.update(schema="heptatorch.extensions2544.graph-profile-inverse.v1", adapter=name,
                 preceding_complete_profile_inverse=preceding,
                 previous_executed_wrapper=utility.identity(wrapper),
                 original_case_counts_and_expectations_unchanged=True,
                 original_numerical_owner_lifetime_rollback_replay_predicates_unchanged=True,
                 original_PASS_transferred=False)
    return body, proof


def execute(name, namespace):
    body, proof = derive(name)
    inputs = [Path(__file__).resolve(), UTILITY]
    for version in (1, 2, 3, 4):
        package = ROOT / ("tests/rankn_extensions_autograd_v" + str(version))
        inputs.extend(package / (key + ".py") for key in PINS)
        if version > 1:
            inputs.append(package / "derive.py")
    namespace.update(PROFILE_INPUTS=inputs,
                     PROFILE_PROOFS={key: derive(key)[1] for key in PINS},
                     WHOLE_PROFILE_DERIVATION=proof)
    exec(compile(body, str(HERE / (name + ".py")) + ":whole2544",
                 "exec", dont_inherit=True, optimize=0), namespace)
