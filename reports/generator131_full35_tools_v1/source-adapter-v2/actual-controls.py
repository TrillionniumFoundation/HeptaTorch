#!/usr/bin/env python3
"""Actual whole-source controls; no application, native tool or Torch execution."""
import copy
import hashlib
import json
from pathlib import Path
import stat
import subprocess
import sys
import traceback
import types

BASE = Path("/tmp/heptatorch-full35-generator-tool-c10d-v1")
SOURCE = Path(str(BASE) + "-source-overlay-v2.py")
INDEX = Path(str(BASE) + "-source-controls-index-v2.json")
PARENT = Path("/tmp/heptatorch-generator131-image16-c10d-v1/inputs-v1/original-source")
OUT = Path(str(BASE) + "-source-controls-v2")
INDEX_SHA = "70e2a8bd905ea072bc6a471134756122861f23ff194b1245d0a01e911d0522d8"
SOURCE_SHA = "7057ffcbe054d60c118298aa79a73171fc82e3dae9f84bd17e00aae4a10f2093"

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2) + "\n").encode()

def load(path, raw, name):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module

def save(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)

def fail_process(*args, **kwargs):
    raise AssertionError("source controls must never launch a subprocess")

def main():
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    assert not OUT.exists()
    OUT.mkdir()
    rows = []
    report = dict(schema="heptatorch.generator131.independent-tools-source-controls.v1",
        status="FAIL", native_application_executed=False, native_tool_executed=False,
        Torch_executed=False, actual2831_cold_admission_claimed=False,
        source_profile_projection_for_controls_only=True, controls=rows)
    try:
        index_raw = INDEX.read_bytes()
        source_raw = SOURCE.read_bytes()
        assert sha(index_raw) == INDEX_SHA and sha(source_raw) == SOURCE_SHA
        index = json.loads(index_raw)
        for name, row in index["sources"].items():
            raw = row["content"].encode()
            assert hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest() == row["sha"]
            save(OUT / "fixed-git-inputs" / (name + ".py"), raw)
        save(OUT / "source.py", source_raw)
        subprocess.run = subprocess.Popen = fail_process
        dependency_raw = index["sources"]["dependency"]["content"].encode()
        load(OUT / "fixed-git-inputs/dependency.py", dependency_raw, "current_runtime_fixtures")
        fixture_raw = index["sources"]["fixtures"]["content"].encode()
        original = load(OUT / "fixed-git-inputs/fixtures.py", fixture_raw, "source_control_original800")
        original_files, original_modes, original_manifest, original_proof = original.successor_qualifier(PARENT)
        assert original_manifest["schema"] == "heptatorch.generator800-original-qualification-source.v1"
        rows.append(dict(name="all_original62_and_whole_source03_04_740_inverses", status="PASS",
            files=len(original_files), original_cases_or_controls_executed=False))
        save(OUT / "original-complete-profile-inverse.json", encoded(original_proof))

        # A labelled source-only 2831/54 projection uses the same exact profile
        # edit operands as the published structural recipe. It does not admit
        # any cold image, source33 result, reference process or native result.
        projected = fixture_raw.decode()
        replacements = [
            ("sum(chunk.count('800') for chunk in profile_chunks[::2])", "sum(chunk.count('2831') for chunk in profile_chunks[::2])", 1),
            ("current.replace('740', '800')", "current.replace('740', '2831')", 1),
            ("dict(before='740', after='800', count=count)", "dict(before='740', after='2831', count=count)", 1),
            ("'current15'", "'current54'", 3),
            ('after = "need(len(self.objects)==15,\'full15 actual objects required by original entry qualification\')"',
             'after = "need(len(self.objects)==54,\'full54 actual objects required by original entry qualification\')"', 1),
            ('"receipt[\'units_planned\']==15"', '"receipt[\'units_planned\']==54"', 1),
            ('"len(receipt[\'units\'])==15"', '"len(receipt[\'units\'])==54"', 1),
            ('"struct.pack(\'<3Q\',15,4,0)"', '"struct.pack(\'<3Q\',54,4,0)"', 1),
            ('"\'core_functions\':800,\'units\':14,\'actual_cold_processes\':15"',
             '"\'core_functions\':2831,\'units\':14,\'actual_cold_processes\':15"', 1),
            ('"\'core_functions\':800,\'units\':15,\'actual_cold_processes\':16"',
             '"\'core_functions\':2831,\'units\':54,\'actual_cold_processes\':55"', 1),
            ("schema='heptatorch.generator800-original-qualification-source.v1'",
             "schema='heptatorch.generator2831-original-qualification-source.v1'", 1),
        ]
        for before, after, count in replacements:
            assert projected.count(before) == count and before != after, (before, projected.count(before))
            projected = projected.replace(before, after, count)
        inverse = projected
        for before, after, count in reversed(replacements):
            assert inverse.count(after) == count
            inverse = inverse.replace(after, before, count)
        assert inverse.encode() == fixture_raw
        projected_raw = projected.encode()
        save(OUT / "source-only-projection-fixtures.py", projected_raw)
        model = load(OUT / "source-only-projection-fixtures.py", projected_raw, "source_control_projected2831")
        files, modes, manifest, profile_inverse = model.successor_qualifier(PARENT)
        manifest["source_control_only_profile_projection"] = True
        helper = load(SOURCE, source_raw, "generator_separate_tools_source_controls")
        derived, derived_modes, derived_manifest = helper.portable(files, modes, manifest)
        restored, restored_modes, restored_manifest = helper.restore_portable(derived, derived_modes, derived_manifest)
        assert (restored, restored_modes, restored_manifest) == (files, modes, manifest)
        assert set(name for name in files if files[name] != derived[name]) == set(helper.PORTABLE_CHANGED)
        unchanged = {name: dict(bytes=len(raw), sha256=sha(raw)) for name, raw in files.items()
                     if name not in helper.PORTABLE_CHANGED}
        assert all(derived[name] == files[name] for name in unchanged)
        assert derived["run.py"] == files["run.py"]
        assert b"kwargs['timeout']==30" in derived["processes.py"]
        assert b"timeout=30" in derived["test_entry.py"]
        assert b"receipt['linker_sha256']==COLD_LINKER" in derived["admission.py"]
        assert b"inputs.bind(build/'toolchain/stack-linker-session',COLD_LINKER)" in derived["admission.py"]
        assert b"tool_reader.readback(tool,args.expected_tool_build_sha256,inputs.bind)" in derived["admission.py"]
        rows.append(dict(name="entire_original_case_sources_and_deadlines_unchanged",
                         status="PASS", unchanged_complete_files=len(unchanged)))
        rows.append(dict(name="complete_portable_overlay_and_independent_whole_inverse",
                         status="PASS", derived_files=len(derived), predecessor_files=len(files)))
        for name, raw in derived.items():
            target = OUT / "source-only-projection-package" / name
            save(target, raw)
            target.chmod(derived_modes[name])
        save(OUT / "source-only-projection-package/package-manifest.json", helper.encoded(derived_manifest))
        save(OUT / "unchanged-complete-sources.json", encoded(unchanged))
        save(OUT / "source-only-profile-inverse.json", encoded(profile_inverse))


        # Replay the exact new admission predicates against the complete
        # observed original cold receipt; no native execution is performed.
        import ast
        native_path = Path("/data/heptatorch-view2831-c10d/cold-desktop-v1/native/build.json")
        native_raw = native_path.read_bytes()
        assert len(native_raw) == 85893 and sha(native_raw) == "fbefb9783f30589003da3103ed0deba471c67141606f680be4b408f2a2eb942d"
        cold = json.loads(native_raw)
        old_builder_raw = index["original_builder"]["content"].encode()
        assert sha(old_builder_raw) == "9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d"
        assert hashlib.sha1(b"blob " + str(len(old_builder_raw)).encode() + b"\0" + old_builder_raw).hexdigest() == index["original_builder"]["sha"]
        limits_nodes = [n.value for n in ast.parse(old_builder_raw).body
            if isinstance(n, ast.Assign) and any(isinstance(t,ast.Name) and t.id=="LIMITS" for t in n.targets)]
        assert len(limits_nodes) == 1
        old_limits = ast.literal_eval(limits_nodes[0])
        assert cold["limits"] != old_limits
        assert cold["limits"] == dict(old_limits,link_bytes=33554432,image_bytes=16777216)
        save(OUT/"complete-original-cold-native-build.json",native_raw)
        save(OUT/"complete-original712-builder.py",old_builder_raw)
        statements = [n for n in ast.walk(ast.parse(derived["admission.py"]))
            if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=="need" and n.args]
        guard_nodes = [n.args[0] for n in statements
            if "receipt['limits']" in ast.unparse(n.args[0])
            or "receipt['linker_image16_derivation']" in ast.unparse(n.args[0])]
        assert len(guard_nodes) == 2
        code_objects = [compile(ast.Expression(n),"<actual-original-cold-admission-predicate>","eval")
                        for n in guard_nodes]
        namespace = dict(builder=types.SimpleNamespace(LIMITS=old_limits),json=json,
            COMPILER="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f",
            COLD_LINKER=helper.COLD_LINKER)
        def admitted(value):
            return all(eval(code,{**namespace,"receipt":value}) for code in code_objects)
        assert admitted(cold)
        rows.append(dict(name="actual_complete_original_cold_capacity_and_derivation_predicates",
            status="PASS",complete_original_receipt_bytes=len(native_raw),sha256=sha(native_raw),
            old_fixed712_guard_rejects_actual_receipt=True,actual_link_request_bytes=13600076,
            original_input_limit=33554432,original_image_limit=16777216))
        cold_mutations = [
            ("changed_original_input_limit",lambda d:d["limits"].__setitem__("link_bytes",67108864)),
            ("changed_original_image_limit",lambda d:d["limits"].__setitem__("image_bytes",33554432)),
            ("changed_original_stack_budget",lambda d:d["limits"].__setitem__("stack_bytes",16777216)),
            ("missing_original_limit",lambda d:d["limits"].pop("parameters")),
            ("extra_unadmitted_limit",lambda d:d["limits"].__setitem__("future_bypass",1)),
            ("changed_original_cold_linker",lambda d:d.__setitem__("linker_sha256",helper.ENTROPY)),
            ("changed_whole_builder_inverse",lambda d:d["linker_image16_derivation"].__setitem__("derived_sha256","0"*64)),
            ("changed_original_image_size_proof",lambda d:d["linker_image16_derivation"].__setitem__("selected_image_bytes",33554432)),
            ("missing_original_derivation",lambda d:d.pop("linker_image16_derivation")),
            ("extra_unadmitted_derivation",lambda d:d["linker_image16_derivation"].__setitem__("skip_check",True)),
        ]
        for name,mutate in cold_mutations:
            value=copy.deepcopy(cold);mutate(value)
            try:
                accepted=admitted(value)
            except KeyError:
                accepted=False
            assert accepted is False,name
            rows.append(dict(name=name,status="PASS_REJECTED"))
        assert native_path.read_bytes()==native_raw
        report["complete_original_cold_receipt_read_and_unchanged"]=True

        def rejection(name, mutate, refresh=False):
            candidate, candidate_modes, candidate_manifest = copy.deepcopy((derived, derived_modes, derived_manifest))
            mutate(candidate, candidate_modes, candidate_manifest)
            if refresh:
                candidate_manifest["files"] = {n:dict(bytes=len(b),sha256=sha(b),mode=candidate_modes[n])
                                                for n,b in sorted(candidate.items())}
            try:
                helper.restore_portable(candidate, candidate_modes, candidate_manifest)
            except (AssertionError, ValueError, KeyError, SyntaxError, TypeError) as error:
                rows.append(dict(name=name,status="PASS_REJECTED",exception=type(error).__name__,message=str(error)))
            else:
                raise AssertionError("accepted mutation: " + name)

        for name in helper.PORTABLE_CHANGED:
            rejection("changed_complete_derived_" + name,
                      lambda fs,ms,mf,n=name:fs.__setitem__(n,fs[n]+b"\n"),True)
            rejection("missing_original_basis_" + name,
                      lambda fs,ms,mf,n=name:fs.pop(helper.BASIS+n),True)
        for name in ("run.py","probe.hia","frozen/test_entry.py","controls.py"):
            rejection("changed_retained_original_" + name,
                      lambda fs,ms,mf,n=name:fs.__setitem__(n,fs[n]+b"\n"),True)
        rejection("changed_30_second_case_deadline",
            lambda fs,ms,mf:fs.__setitem__("test_entry.py",fs["test_entry.py"].replace(b"timeout=30",b"timeout=31")),True)
        rejection("changed_30_second_process_contract",
            lambda fs,ms,mf:fs.__setitem__("processes.py",fs["processes.py"].replace(b"kwargs['timeout']==30",b"kwargs['timeout']==31")),True)
        rejection("new_entropy_tool_substituted_into_original_cold_receipt",
            lambda fs,ms,mf:fs.__setitem__("admission.py",fs["admission.py"].replace(
                b"receipt['linker_sha256']==COLD_LINKER",b"receipt['linker_sha256']==LINKER")),True)
        rejection("original_actual_tool_reader_removed",
            lambda fs,ms,mf:fs.__setitem__("admission.py",fs["admission.py"].replace(
                b"tool_reader.readback(tool,args.expected_tool_build_sha256,inputs.bind)",b"{}")),True)
        rejection("changed_output_mode",
            lambda fs,ms,mf:ms.__setitem__("test_entry.py",0o777),True)
        rejection("unexpected_derived_file",
            lambda fs,ms,mf:(fs.__setitem__("unexpected.py",b"pass\n"),ms.__setitem__("unexpected.py",0o644)),True)
        rejection("missing_complete_proof",lambda fs,ms,mf:fs.pop(helper.PROOF),True)
        rejection("changed_generated_predecessor_manifest",
            lambda fs,ms,mf:fs.__setitem__(helper.BASIS+"generated-package-manifest.json",b"{}\n"),True)
        rejection("changed_tool_proof_digest",
            lambda fs,ms,mf:mf.__setitem__("separate_tools_source_inverse_sha256","0"*64))
        try:
            helper.portable(derived,derived_modes,derived_manifest)
        except ValueError:
            rows.append(dict(name="repeated_overlay_refused",status="PASS_REJECTED"))
        else:
            raise AssertionError("repeated overlay accepted")

        # Exercise the exact three-file source API separately. These are source
        # test projections only, never a replay of an executed original33 root.
        repository_sources = {
            "tests/current_runtime_generator_fixtures.py":projected_raw,
            "tests/current_runtime_generator131.py":index["sources"]["reader"]["content"].encode(),
            "tests/qualify_current_runtime.py":index["sources"]["qualification"]["content"].encode().replace(
                ('LINKER = "'+helper.OLD_ENTROPY+'"').encode(),('LINKER = "'+helper.COLD_LINKER+'"').encode(),1),
        }
        output, repository_proof = helper.repository_sources(repository_sources,SOURCE_SHA)
        for name, proof in repository_proof["files"].items():
            reverted = output[name].decode()
            for edit in reversed(proof["edits"]):
                assert reverted.count(edit["after"]) == 1
                reverted = reverted.replace(edit["after"],edit["before"],1)
            assert reverted.encode() == repository_sources[name]
            compile(output[name],name,"exec")
        rows.append(dict(name="complete_three_repository_file_inverse",status="PASS",files=3))
        for name in repository_sources:
            mutated = dict(repository_sources)
            mutated[name] = output[name]
            try:
                helper.repository_sources(mutated,SOURCE_SHA)
            except ValueError:
                rows.append(dict(name="changed_or_already_adapted_"+name,status="PASS_REJECTED"))
            else:
                raise AssertionError("source API accepted adapted file")
        save(OUT / "repository-source-inverse.json",encoded(repository_proof))
        report.update(status="PASS_COMPLETE_ORIGINAL_SOURCE_INVERSES_AND_REFUSAL_CONTROLS",
            positives=sum(row["status"]=="PASS" for row in rows),
            refusals=sum(row["status"]=="PASS_REJECTED" for row in rows),
            complete_frozen_portable_source_files=62, unchanged_original_source_files=len(unchanged),
            overlay_source_sha256=SOURCE_SHA, index_sha256=INDEX_SHA,
            original_inputs_unchanged=(INDEX.read_bytes()==index_raw and SOURCE.read_bytes()==source_raw))
        assert report["original_inputs_unchanged"]
    except BaseException:
        report["error"] = traceback.format_exc()
        raise
    finally:
        save(OUT / "report.json",encoded(report))
        print(json.dumps({key:report[key] for key in ("status","native_application_executed","Torch_executed")}))

if __name__ == "__main__":
    main()
