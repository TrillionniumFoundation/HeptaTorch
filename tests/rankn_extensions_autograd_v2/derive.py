"""Keep the complete 2431 graph adapters while selecting only the exact 2455 image."""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = ROOT / "tests/rankn_extensions_autograd_v1"
UTILITY = ROOT / "tests/triangle_integrated_original35_v1/admission.py"
UTILITY_SHA = "cd89a6cc3625baddc53eea95365870910641fedfec2a8430feb84cc7bdbd573a"
PINS = {
    "adapter": "940861f98eba77fa1ca3d808d5db8b1c4325033f890803354bbc48a96de2185a",
    "run": "4aadc4fcf5eb54122b71a588c2c51f4e10c0e0f363040a86ad647e027e085369",
    "replay": "5a947e18df7cfa40992b3f7a4bd314c3c4e76c6b38d117b7d8c71917de74484e",
}
spec = importlib.util.spec_from_file_location("extensions2455_graph_inverse_utilities", UTILITY)
utility = importlib.util.module_from_spec(spec)
spec.loader.exec_module(utility)
utility.read(UTILITY, UTILITY_SHA)


def derive(name):
    raw = utility.read(OLD / (name + ".py"), PINS[name])
    edits = [(b"2431", b"2455", raw.count(b"2431"),
              "only explicit candidate function census and profile labels")]
    if name == "adapter":
        edits += [
            (b"    paths.update(admission.source_paths())",
             b"    paths.update(admission.source_paths())\n    paths.update(PROFILE_INPUTS)", 1,
             "bind every whole preceding adapter and the current inverse producer"),
            (b"    return module, proofs",
             b"    proofs[\"profile_adapters\"] = PROFILE_PROOFS\n    return module, proofs", 1,
             "retain the complete reversible profile derivations in native and replay reports"),
        ]
        allowed = {"derive", "producer_paths", "select"}
    else:
        allowed = {"main"}
    body, proof = utility.edited(raw, edits, allowed_functions=allowed)
    proof.update(schema="heptatorch.extensions2455.graph-profile-inverse.v1", adapter=name,
                 original_case_counts_and_expectations_unchanged=True,
                 original_numerical_owner_lifetime_rollback_replay_predicates_unchanged=True,
                 original_PASS_transferred=False)
    return body, proof


def execute(name, namespace):
    body, proof = derive(name)
    namespace.update(PROFILE_INPUTS=[Path(__file__).resolve(), UTILITY,
                                    *(OLD / (key + ".py") for key in PINS)],
                     PROFILE_PROOFS={key: derive(key)[1] for key in PINS},
                     WHOLE_PROFILE_DERIVATION=proof)
    exec(compile(body, str(HERE / (name + ".py")) + ":whole2455",
                 "exec", dont_inherit=True, optimize=0), namespace)
