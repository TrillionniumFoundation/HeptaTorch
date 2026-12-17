"""Bind all2506 source bytes and45 native units, then invert to exact layout2484."""
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = "e7add973f53e3cf93e7b51efba174c60a0bed41a6d2a50c48e24c9df27e39a14"
NATIVE = "cbb95a8f4bf109bcaf8c361e8f4c206730ef0847500a2df29bc4f7e78f1a44d1"


def load(path, name):
    raw = path.read_bytes()
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    if path.read_bytes() != raw:
        raise ValueError("complete successor admission dependency unchanged during import")
    return result


class Binding:
    SOURCE = SOURCE

    def __init__(self, source_admission, derivation, source_paths, verify_inputs):
        self.source_admission = source_admission
        self.derivation = derivation
        self.source_paths = source_paths
        self.verify_inputs = verify_inputs

    def bind(self, binary, build_report, source_sha256, native_sha256):
        self.verify_inputs()
        cold = load(ROOT / "tests/rankn_join_promotion_v1/binding.py", "layout_successor_original_cold_reader")
        cold.need(source_sha256 == SOURCE and native_sha256 == NATIVE,
                  "exact composed2506 source and native identities")
        raw = cold.read(self.source_admission)
        admission = json.loads(raw)
        cold.need(admission["schema"] == "heptatorch.rankn-clone-composed.source.v1"
                  and admission["status"] == "PASS_COMPLETE_SOURCE_INVERSE"
                  and admission["source_sha256"] == SOURCE and admission["functions"] == 2506,
                  "complete selected composed2506 source record")
        composer = load(ROOT / "tools/current_runtime/rankn_clone_composed_v1/compose.py",
                        "layout_successor_original_composed_source")

        def parent(expected):
            matches = [Path(path) for path, pin in admission["inputs"].items() if pin["sha256"] == expected]
            cold.need(len(matches) == 1, "one complete original source for each exact ancestor")
            return matches[0]

        layout = parent(composer.PARENT)
        historical = parent(composer.ORIGINAL)
        logical = parent(composer.LOGICAL)
        layout_original = parent(composer.LAYOUT_ORIGINAL)
        source, recomputed = composer.compose(layout, historical, logical, layout_original, composer.PARENT)
        cold.need(admission == recomputed and cold.sha(source) == SOURCE,
                  "entire original composed source admission freshly recomputed")
        cold.need(source == cold.read(self.source_admission.with_name("aggregate.hepta"))
                  and source == cold.read(Path(build_report).resolve().parent / "runtime.hepta"),
                  "all actual native source bytes equal the complete recomposed2506 source")
        clone = load(ROOT / "tools/current_runtime/rankn_clone_autograd_v1/compose.py",
                     "layout_successor_original_clone_inverse")
        ancestor = cold.read(layout)
        cold.need(clone.inverse(source, composer.PARENT) == ancestor,
                  "unchanged original clone inverse restores every2484 source byte")
        before, after = clone.functions(ancestor), clone.functions(source)
        layout_functions = {name:body for name, body in before.items() if name.startswith("stridedlayout60021_")}
        cold.need(len(layout_functions) == 22 and all(after[name] == body for name, body in layout_functions.items()),
                  "all22 inherited60021 functions remain completely byte-identical")
        cold.need(admission["complete_parent_inverse"] and admission["complete_parent_reconstruction"]
                  and admission["complete_original_clone_source_inverse"]
                  and admission["all_previous_bodies_retained"]
                  and admission["mathematical_kernel_edits"] is False,
                  "entire frozen clone wrappers and complete selected parent fallbacks bound")
        result = cold.bind(build_report, binary, source_sha256)
        cold.need(result["native_sha256"] == native_sha256 and result["functions"] == 2506
                  and result["objects"] == 45, "every actual45-unit cold product bound to composed2506")
        previous = load(ROOT / "tests/rankn_layout_protocol_v2/binding.py",
                        "layout_successor_unchanged2484_complete_admission")
        parent_root = layout.parent
        parent_build = previous.bind(parent_root / "native/heptatorch", parent_root / "native/build.json",
                                     previous.SOURCE, previous.NATIVE)
        cold.need(parent_build["source_sha256"] == composer.PARENT
                  and parent_build["functions"] == 2484 and parent_build["objects"] == 44,
                  "complete unchanged original2484 build admission rerun")
        cold.need(cold.read(self.source_admission) == raw
                  and cold.read(self.source_admission.with_name("aggregate.hepta")) == source,
                  "entire original successor source files remain unchanged")
        self.verify_inputs()
        result.update(successor_adapter_derivation=self.derivation,
            composed_source_admission=dict(path=str(self.source_admission), bytes=len(raw), sha256=cold.sha(raw)),
            composed_source_admission_recomputed=True, complete_parent_inverse=True,
            complete_parent_reconstruction=True, complete_original_clone_source_inverse=True,
            all_previous_bodies_retained=True, inherited60021_functions=len(layout_functions),
            inherited60021_function_identities={name:dict(bytes=len(body), sha256=cold.sha(body))
                                               for name, body in sorted(layout_functions.items())},
            all60021_function_bodies_unchanged=True, original2484_complete_build=parent_build,
            original_layout_gate_predicates_unchanged=True, mathematical_kernel_edits=False,
            opcode=60021, additional_clone_opcode=60020, parent_qualification_transferred=False)
        return result
