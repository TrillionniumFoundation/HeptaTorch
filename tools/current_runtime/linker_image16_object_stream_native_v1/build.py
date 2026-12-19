"""Cold-compile the exact streamed HIA candidate through the fixed image16 bootstrap."""
import argparse
from pathlib import Path
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as C


def derive(image16, cfg):
    parent, parent_proof = image16.derive()
    C.need(C.identity(parent) == cfg["original_image16_derived_bootstrap"],
           "whole original eleven-edit image16 bootstrap")
    edits = [
        ("isolated build profile", '"heptatorch.linker-image16.build.v1"',
         '"heptatorch.linker-image16.object-streamed-build.v1"'),
        ("bind all new whole inputs", '        bind(Path(__file__))\n',
         '        bind(Path(__file__))\n'
         '        for stream_path, stream_sha in sorted(_STREAM_FIXED_INPUTS.items()):\n'
         '            bind(Path(stream_path), stream_sha)\n'),
        ("separate output tool", 'out / "generator-session-linker-image16"',
         'out / "generator-session-linker-object-stream"'),
        ("explicit f0 f4 change scope", 'all_other_entropy_instructions_unchanged=True',
         'all_other_entropy_instructions_unchanged=False,\n'
         '                      all_other_42_image16_functions_unchanged=True,\n'
         '                      new_object_streaming_profile=True'),
    ]
    current, ledger = parent, []
    for purpose, before, after in edits:
        a, b = before.encode(), after.encode()
        C.need(current.count(a) == 1, "one complete parent edit: " + purpose)
        at = current.index(a)
        derived = current[:at] + b + current[at + len(a):]
        C.need(derived.count(b) == 1 and derived.replace(b, a, 1) == current
               and derived[:at] + a + derived[at + len(b):] == current,
               "whole global and coordinate inverse: " + purpose)
        ledger.append(dict(purpose=purpose, position=at, before=before, after=after,
                           original=C.identity(current), candidate=C.identity(derived)))
        current = derived
    inverse = current
    for row in reversed(ledger):
        a, b, at = row["before"].encode(), row["after"].encode(), row["position"]
        C.need(inverse[at:at + len(b)] == b, "whole current edit interval")
        inverse = inverse[:at] + a + inverse[at + len(b):]
    C.need(inverse == parent, "complete fixed image16 bootstrap recovered")
    C.need(C.identity(current) == cfg["streamed_derived_bootstrap"],
           "entire separately reviewed four-edit native bootstrap")
    return current, dict(schema="heptatorch.streamed-linker.native-bootstrap-derivation.v1",
                         complete_image16_derivation=parent_proof,
                         complete_image16_parent=C.identity(parent),
                         derived=C.identity(current), complete_edit_ledger=ledger,
                         complete_global_and_coordinate_inverse=True,
                         original_processes_timeouts_EOF_and_input_checks_unchanged=True,
                         candidate_source=cfg["candidate_source"],
                         candidate_native_identity_predeclared=False)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("baseline", "upstream", "stack-build", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    C.environment()
    cfg = C.config()
    C.verify(a.baseline, a.upstream)
    base = a.baseline.resolve(strict=True)
    original_path = base / "tools/current_runtime/linker_image16_v1/build.py"
    image16 = C.load(original_path, cfg["baseline_inputs"]["tools/current_runtime/linker_image16_v1/build.py"],
                     "streamed_fixed_complete_image16_builder")
    helper = image16.source_helper()
    compose_path = C.SOURCE / "compose.py"
    composer = C.load(compose_path, cfg["current_inputs"][str(compose_path.relative_to(C.ROOT))],
                      "streamed_fixed_complete_HIA_composer")
    literal, _ = C.fixed(C.SOURCE / "candidate.hepta", cfg["candidate_source"])
    source_contract, _ = C.fixed(C.SOURCE / "contract.json",
                                 cfg["current_inputs"][str((C.SOURCE / "contract.json").relative_to(C.ROOT))])

    def transform(entropy):
        parent, image_proof = helper.transform(entropy)
        candidate, stream_proof = composer.compose_bytes(parent, literal)
        C.need(C.identity(candidate) == cfg["candidate_source"], "complete executed candidate HIA")
        report = dict(schema="heptatorch.streamed-linker.complete-bootstrap-source-admission.v1",
                      complete_fixed_image16_source_admission=image_proof,
                      complete_streamed_source_composition=stream_proof,
                      fixed_streamed_source_contract=C.identity(source_contract),
                      source_sha256=C.identity(candidate)["sha256"],
                      changes=[*image_proof["changes"], *stream_proof["complete_function_edits"]],
                      all_42_other_image16_bodies_unchanged=True,
                      native_executed=False, application_executed=False, Torch_executed=False)
        return candidate, report

    derived, proof = derive(image16, cfg)
    new_inputs = {str(C.ROOT / path): pin["sha256"] for path, pin in cfg["current_inputs"].items()}
    new_inputs[str(C.CONFIG)] = C.identity(C.read(C.CONFIG)[0])["sha256"]
    module = types.ModuleType("object_stream_complete_fixed_native_bootstrap")
    module.__file__ = str(image16.ORIGINAL)
    module.__dict__.update(
        _IMAGE16_SOURCE=types.SimpleNamespace(transform=transform),
        _IMAGE16_SOURCE_PATH=image16.SOURCE_PATH,
        _IMAGE16_SOURCE_SHA=image16.SOURCE_HELPER_SHA,
        _IMAGE16_DERIVATION_PATH=original_path,
        _IMAGE16_DERIVATION_SHA=cfg["baseline_inputs"]["tools/current_runtime/linker_image16_v1/build.py"]["sha256"],
        _IMAGE16_LOCK_PATH=None, _IMAGE16_LOCK_SHA=None, _IMAGE16_LOCK_RECORD=None,
        _IMAGE16_EXPECTED_SHA=None, _IMAGE16_EXPECTED_BYTES=None,
        _IMAGE16_SUCCESS_STATUS="PASS_UNPINNED_OBJECT_STREAMED_IMAGE16_BUILD",
        _IMAGE16_PROOF=proof, _STREAM_FIXED_INPUTS=new_inputs)
    exec(compile(derived, str(image16.ORIGINAL) + ":object-stream-exact-derivation", "exec",
                 dont_inherit=True, optimize=0), module.__dict__)
    previous = sys.argv
    sys.argv = [str(Path(__file__).resolve()), "--upstream", str(a.upstream),
                "--stack-build", str(a.stack_build), "--output", str(a.output)]
    completed, error = False, None
    try:
        module.main()
        image16.snapshot_inputs(a.output.resolve(strict=True))
        C.verify(a.baseline, a.upstream)
        completed = True
    except BaseException:
        error = traceback.format_exc()
        raise
    finally:
        sys.argv = previous
        if a.output.is_dir():
            with (a.output / "derived-build.py").open("xb") as stream:
                stream.write(derived)
            C.save(a.output / "stream-build-derivation.json", proof)
            C.save(a.output / "driver-result.json",
                   dict(status="PASS_COLD_CANDIDATE_BUILD" if completed else "FAIL_COLD_CANDIDATE_BUILD",
                        complete_four_native_processes_required=True,
                        candidate_source=cfg["candidate_source"], error=error,
                        new_native_pin_predeclared=False, application_executed=False,
                        Torch_executed=False, qualification="BUILD_ONLY"))


if __name__ == "__main__":
    main()
