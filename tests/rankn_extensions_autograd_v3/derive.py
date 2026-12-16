"""Preserve both complete preceding graph profiles and select exact 2506."""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = ROOT / "tests/rankn_extensions_autograd_v2"
DERIVER_SHA = "0540ddf299a9821ca1b53d12aac1006b9ebb71cfb6abd78b702543f3129d745d"
PINS = {
    "adapter": "7ace6ed8fa2e7bf8a2a26f4052a270c0f827a644f7d44a54129f1ffb16880cf2",
    "run": "80eba3c2da9c5914ae61ac31c58297c3375aa5a07d1378f727860800450644ae",
    "replay": "1d3a4d9684b8eae3aab07cd5a8e49abe3190bd3a0c20a04aa3e6b00313c83c64",
}
UTILITY = ROOT / "tests/triangle_integrated_original35_v1/admission.py"
UTILITY_SHA = "cd89a6cc3625baddc53eea95365870910641fedfec2a8430feb84cc7bdbd573a"
spec = importlib.util.spec_from_file_location("extensions2506_graph_inverse_utilities", UTILITY)
utility = importlib.util.module_from_spec(spec)
spec.loader.exec_module(utility)
utility.read(UTILITY, UTILITY_SHA)
utility.read(OLD / "derive.py", DERIVER_SHA)
spec = importlib.util.spec_from_file_location("extensions2506_previous_graph_profile", OLD / "derive.py")
previous = importlib.util.module_from_spec(spec)
spec.loader.exec_module(previous)


def derive(name):
    wrapper = utility.read(OLD / (name + ".py"), PINS[name])
    raw, preceding = previous.derive(name)
    allowed = {"derive"} if name == "adapter" else {"main"}
    body, proof = utility.edited(raw, [
        (b"2455", b"2506", raw.count(b"2455"), "only the explicit selected profile labels"),
    ], allowed_functions=allowed)
    proof.update(schema="heptatorch.extensions2506.graph-profile-inverse.v1", adapter=name,
                 preceding_complete_profile_inverse=preceding,
                 previous_executed_wrapper=utility.identity(wrapper),
                 original_case_counts_and_expectations_unchanged=True,
                 original_numerical_owner_lifetime_rollback_replay_predicates_unchanged=True,
                 original_PASS_transferred=False)
    return body, proof


def execute(name, namespace):
    body, proof = derive(name)
    inputs = [Path(__file__).resolve(), UTILITY, OLD / "derive.py",
              *(OLD / (key + ".py") for key in PINS),
              *(previous.OLD / (key + ".py") for key in previous.PINS)]
    namespace.update(PROFILE_INPUTS=inputs,
                     PROFILE_PROOFS={key: derive(key)[1] for key in PINS},
                     WHOLE_PROFILE_DERIVATION=proof)
    exec(compile(body, str(HERE / (name + ".py")) + ":whole2506",
                 "exec", dont_inherit=True, optimize=0), namespace)
