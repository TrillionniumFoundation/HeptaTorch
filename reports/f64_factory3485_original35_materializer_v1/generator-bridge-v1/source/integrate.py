"""Add only the complete Generator source-reader call to the fixed materializer."""
import ast
import hashlib
import json
from pathlib import Path
import sys
import types

ROOT = Path(__file__).resolve().parent
PACKAGE = ROOT / "repository/tools/current_runtime/f64_factory3485_original35_materializer_v1"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(ok, message):
    if not ok:
        raise ValueError("Generator bridge integration: " + message)


def load(path, name):
    raw = path.read_bytes()
    value = types.ModuleType(name); value.__file__ = str(path); sys.modules[name] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    need(path.read_bytes() == raw, "complete loaded original source unchanged")
    return value


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def main():
    old = (ROOT / "basis/parent-derive.py").read_bytes()
    need(len(old) == 17529 and sha(old) == "12b5e9f9ed576d3987da0d7e4e30dce52a46e5f9e41f9a0833f89be2303ceb31",
         "entire published parent generator")
    bridge = (PACKAGE / "generator_bridge.py").read_bytes()
    need(len(bridge) == 9189 and sha(bridge) == "f7162f7ae98d7a5556b048233d717280c065489f9f689c3a951491e91e2fe769",
         "complete new source adapter")
    rewrite = load(PACKAGE / "basis/rewrite.py", "original_generator_rewrite")
    before = "    interface_sha = sha(interface_raw)\n"
    after = before + '    generator_sha = sha((HERE / "generator_bridge.py").read_bytes())\n'
    old_inputs = '                                              PACKAGE / "derive.py", *profile_module.source_paths()]))\n'
    new_inputs = ('                                              PACKAGE / "derive.py", PACKAGE / "generator_bridge.py",\n'
                  '                                              *profile_module.source_paths()]))\n')
    marker = "    changes = [\n"
    declarations = '''    generator_old = '    preparer.verify_derivations(originals, derived, records)\\n'
    generator_new = (
        '    generator_path = PACKAGE / "generator_bridge.py"\\n'
        '    generator_raw = inputs.bind(generator_path, ' + repr(generator_sha) + ')\\n'
        '    generator_bridge = module(generator_path, generator_raw, "final3485_original_generator_source_bridge")\\n'
        '    generator_reader_contract = generator_bridge.reader_contract(inputs.bind)\\n'
        '    generator_relative = "tests/current_runtime_generator_binding.py"\\n'
        '    changed, generator_proof = generator_bridge.derive(derived[generator_relative], rewrite)\\n'
        '    generator_proof["complete_reader_source_contract"] = generator_reader_contract\\n'
        '    controls.append_stage(derived, records, generator_relative, changed, generator_proof)\\n'
        + generator_old)
'''
    row_marker = '        ("bind/copy every new complete source helper without replacing old inputs", helper_old, helper_new),\n'
    row_new = row_marker + '''        ("explicit real-profile Generator source call before complete inverse verification",
         generator_old, generator_new),
        ("preserve the entire added Generator stage report",
         '    write(output / "coordinator-source-derivations.json", encoded(coordinator_proof))\\n',
         '    write(output / "coordinator-source-derivations.json", encoded(coordinator_proof))\\n'
         '    write(output / "generator-source-derivations.json", encoded(generator_proof))\\n'),
        ("record the whole Generator stage without changing any population",
         '        control_source_derivations_sha256=sha(encoded(control_proof)),\\n',
         '        control_source_derivations_sha256=sha(encoded(control_proof)),\\n'
         '        generator_source_derivations_sha256=sha(encoded(generator_proof)),\\n'),
'''
    proof_before = '        profile_module_relative_path=PROFILE, actual_profile_available_or_admitted=False,\n'
    proof_after = (proof_before
                   + '        generator_reader_sha256="b86a380ad2686c1b62e54abe9f22e958f7da5611129d4394dd7518d1cd4b1e24",\n'
                   + '        generator_source_bridge_sha256=generator_sha, original_generator_builder_binding_retained=True,\n')
    rows = [
        ("bind the whole new generator source adapter in the derived program", before, after),
        ("copy and bind the additional source adapter as an explicit helper", old_inputs, new_inputs),
        ("declare the source-only Generator stage at its real materializer boundary", marker, declarations + marker),
        ("add only the Generator call bridge and its complete derivation records", row_marker, row_new),
        ("record complete source adapter identities without cold qualification", proof_before, proof_after),
    ]
    changes = [dict(label=label, before=a, after=b, count=1) for label, a, b in rows]
    derived, inverse = rewrite.derive(old, changes, ["derive_prepare_execution"])
    need((PACKAGE / "derive.py").read_bytes() == old, "unchanged local parent before explicit successor")
    (PACKAGE / "derive.py").write_bytes(derived)
    actual = load(PACKAGE / "derive.py", "generator_bridge_new_deriver")
    original = (PACKAGE / "basis/prepare_execution.py").read_bytes()
    emitted, complete = actual.derive_prepare_execution(original)
    prior = (ROOT / "basis/parent-prepare_execution.py").read_bytes()
    need(len(prior) == 30615 and sha(prior) == "26cdbefe4769d357b0f1dfc74c8524f310a4fd1830a8e768cd3b314ec6bf800d",
         "entire published parent generated materializer")
    old_profile = '                                              PACKAGE / "derive.py", *profile_module.source_paths()]))\n'
    new_profile = '                                              PACKAGE / "derive.py", PACKAGE / "generator_bridge.py",\n                                              *profile_module.source_paths()]))\n'
    insertion = (
        '    generator_path = PACKAGE / "generator_bridge.py"\n'
        '    generator_raw = inputs.bind(generator_path, ' + repr(sha(bridge)) + ')\n'
        '    generator_bridge = module(generator_path, generator_raw, "final3485_original_generator_source_bridge")\n'
        '    generator_reader_contract = generator_bridge.reader_contract(inputs.bind)\n'
        '    generator_relative = "tests/current_runtime_generator_binding.py"\n'
        '    changed, generator_proof = generator_bridge.derive(derived[generator_relative], rewrite)\n'
        '    generator_proof["complete_reader_source_contract"] = generator_reader_contract\n'
        '    controls.append_stage(derived, records, generator_relative, changed, generator_proof)\n'
        '    preparer.verify_derivations(originals, derived, records)\n')
    delta_rows = [
        dict(label="the one additional physically bound helper",before=old_profile,after=new_profile,count=1),
        dict(label="the actual Generator stage at the original all-inverse boundary",
             before='    preparer.verify_derivations(originals, derived, records)\n',after=insertion,count=1),
        dict(label="retain full new source derivation",before='    write(output / "coordinator-source-derivations.json", encoded(coordinator_proof))\n',
             after='    write(output / "coordinator-source-derivations.json", encoded(coordinator_proof))\n    write(output / "generator-source-derivations.json", encoded(generator_proof))\n',count=1),
        dict(label="record its exact whole SHA256",before='        control_source_derivations_sha256=sha(encoded(control_proof)),\n',
             after='        control_source_derivations_sha256=sha(encoded(control_proof)),\n        generator_source_derivations_sha256=sha(encoded(generator_proof)),\n',count=1),
    ]
    expected, parent_inverse = rewrite.derive(prior, delta_rows, ["prepare"])
    need(emitted == expected, "complete new original derivation equals the independent parent-only edit chain")
    need(complete["whole_file_inverse_exact"] and parent_inverse["whole_file_inverse_exact"],
         "complete original0eed and previous published materializer inverse")
    need((PACKAGE / "prepare_execution.py").read_bytes() == prior, "unchanged emitted parent before edit")
    (PACKAGE / "prepare_execution.py").write_bytes(emitted)
    output = ROOT / "source-check-v1"
    output.mkdir()
    for name, value in (("deriver-parent-inverse.json", inverse),
                        ("materializer-parent-inverse.json", parent_inverse),
                        ("materializer-original-inverse.json", complete)):
        (output / name).write_bytes(encoded(value))
    report = dict(status="PASS_GENERATOR_BRIDGE_COMPLETE_SOURCE_INVERSES_ONLY",
        generated_prepare=dict(bytes=len(emitted),sha256=sha(emitted)),
        generator=dict(bytes=len(derived),sha256=sha(derived)),
        new_bridge=dict(bytes=len(bridge),sha256=sha(bridge)),
        whole_0eed_inverse=True,whole_parent_inverse=True,
        original_prepare_functions_unchanged_except=["main","prepare"],
        previous_prepare_functions_unchanged_except=["prepare"],
        previous_deriver_functions_unchanged_except=["derive_prepare_execution"],
        original206_materialized=False, original221_inputs_materialized=False,
        original33_source_gates_executed=False, original6_generator_processes_executed=False,
        actual_cold_profile_admitted=False, synthetic_profile_used_as_admission=False,
        native_executed=False,Torch_executed=False)
    (output / "report.json").write_bytes(encoded(report))
    print(json.dumps(report,sort_keys=True))


if __name__ == "__main__":
    main()
