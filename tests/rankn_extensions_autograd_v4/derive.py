"""Retain every original graph predicate and bind the cumulative2537 image."""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = ROOT / "tests/rankn_extensions_autograd_v3"
DERIVER_SHA = "14df12e6a41c503adbb49abe791d6e2f46f3efaa9198ad380a7c5d54ba205838"
PINS = {
    "adapter": "fa8dee59d79c5d6ee300f4f1b418fab986953957cb8d44da2e33f6043193f146",
    "run": "d84c0bffcdc51d916356f7bea8ded466edfc9b8667a4c2918563210ba15f4234",
    "replay": "aa39790578e454cbf18e6176ad70b9bd53973cb0ed0321f41e872291e38ece24",
}
UTILITY = ROOT / "tests/triangle_integrated_original35_v1/admission.py"
UTILITY_SHA = "cd89a6cc3625baddc53eea95365870910641fedfec2a8430feb84cc7bdbd573a"
spec = importlib.util.spec_from_file_location("extensions2537_graph_inverse_utilities", UTILITY)
utility = importlib.util.module_from_spec(spec)
spec.loader.exec_module(utility)
utility.read(UTILITY, UTILITY_SHA)
utility.read(OLD / "derive.py", DERIVER_SHA)
spec = importlib.util.spec_from_file_location("extensions2537_previous_graph_profile", OLD / "derive.py")
previous = importlib.util.module_from_spec(spec)
spec.loader.exec_module(previous)


def derive(name):
    wrapper = utility.read(OLD / (name + ".py"), PINS[name])
    raw, preceding = previous.derive(name)
    allowed = {"derive"} if name == "adapter" else {"main"}
    body, proof = utility.edited(raw, [
        (b"2506", b"2537", raw.count(b"2506"), "only the explicit selected image labels and final function count"),
    ], allowed_functions=allowed)
    proof.update(schema="heptatorch.extensions2537.graph-profile-inverse.v1", adapter=name,
                 preceding_complete_profile_inverse=preceding,
                 previous_executed_wrapper=utility.identity(wrapper),
                 original_case_counts_and_expectations_unchanged=True,
                 original_numerical_owner_lifetime_rollback_replay_predicates_unchanged=True,
                 original_PASS_transferred=False)
    return body, proof


def execute(name, namespace):
    body, proof = derive(name)
    inputs = [Path(__file__).resolve(), UTILITY]
    for version in (1, 2, 3):
        package = ROOT / ("tests/rankn_extensions_autograd_v" + str(version))
        inputs.extend(package / (key + ".py") for key in PINS)
        if version > 1:
            inputs.append(package / "derive.py")
    namespace.update(PROFILE_INPUTS=inputs,
                     PROFILE_PROOFS={key: derive(key)[1] for key in PINS},
                     WHOLE_PROFILE_DERIVATION=proof)
    exec(compile(body, str(HERE / (name + ".py")) + ":whole2537",
                 "exec", dont_inherit=True, optimize=0), namespace)
