#!/usr/bin/env python3
"""Actual SOURCE controls before one exact failed Main54 and Version16 artifact readback."""
import argparse, ast, copy, hashlib, json, os, stat, sys, traceback, types
from pathlib import Path
PINS = json.loads(r'''[{"path":"continuation/permute_gradient_version_artifact_readback_v1/read_original_reports.py","blob_sha":"a254e51aa880d3d8006ed30a72f6604119e09fa4","bytes":36491,"sha256":"831ba73e61edfd084570166969d611e9c61107b65465deb1a12678230c291562"},{"path":"continuation/permute_gradient_version_artifact_readback_v1/input.json","blob_sha":"6f6c4bf342158d2ce1d09b46a3f9aff2886736eb","bytes":11234,"sha256":"803c0bbefb8df545645391a54b52ea4a11056ef91e99a77f3e4ba07ee79a7aac"},{"path":"continuation/permute_gradient_version_artifact_readback_v1/complete-reader-derivation.json","blob_sha":"5679635241fdbbd64d590d88f48707bb4f7eb302","bytes":132358,"sha256":"5449f8f941d2ecd1ad9a06a75986cd61f4259c70d9410804dacf1081b439fb42"},{"path":"continuation/actual_collector_terminal_recovery_v1/permute-version-native-failure/884ef34cae066659713c9338044205290dd07a5c/complete-artifacts-metadata.json","blob_sha":"e1b516746852204880f002b247b86d14811f9538","bytes":1894,"sha256":"61c84f373049872737a1c94373bdc0832b2377dfdbb49af9ac378db8df9a32fa"},{"path":"continuation/private_allocation_artifact_readback_v1/read_original_allocation.py","blob_sha":"745b0e55c29beaf93d78789b65ca5af34c939682","bytes":35862,"sha256":"12f141c0805c5df3508399cfc286767c54e163b5371c683c98311a53614e41a5"},{"path":"continuation/actual_collector_terminal_recovery_v1/permute-version-native-failure/884ef34cae066659713c9338044205290dd07a5c/capture.json","blob_sha":"f068fcb6b6d86f097356b24606138ac3f9c02dda","bytes":9177,"sha256":"2e3c4996b23c0a99ee26bebda1d3220c085b8f5dce70527d474d39cbf8ecd99b"},{"path":"continuation/actual_collector_terminal_recovery_v1/permute-version-native-failure/884ef34cae066659713c9338044205290dd07a5c/capture-intent.json","blob_sha":"d5097d7c988d4cf872282afde98776dba2ed9957","bytes":54715,"sha256":"0169228b53cae9e45d06bdf42e0c35430fad0aa8235679a73e934eaab45b2fa5"},{"path":"continuation/permute_gradient_version_artifact_readback_v1/originals/workflow.yml","blob_sha":"43009f5e662f46e074eadc3779caf8f4220f5d20","bytes":167737,"sha256":"521a3b68792f192f63eab83ac38788059cab5fa5dcd8c104a8346bf19c84dad7"},{"path":"continuation/permute_gradient_version_artifact_readback_v1/originals/run_retained_permute.py","blob_sha":"367cafe00e0598b35975318056ac27196136c8f7","bytes":70801,"sha256":"d8283388ed54da7257ea67104f2da0d3bbe5c9e81cfdc795c60b855b0ee6481d"},{"path":"continuation/permute_gradient_version_artifact_readback_v1/originals/fixture-input.json","blob_sha":"e106f4637fd11cd7764ea7e79382c0ab1fd2a941","bytes":55276,"sha256":"e6dc32220bfeb09ebf80cbf039e2f80fcbe59d2f052aba58ec7dccb3484f57d8"},{"path":"continuation/permute_gradient_version_artifact_readback_v1/originals/run_native_pressure.py","blob_sha":"60a7731fa7f6deca4ad47ed29ff3fb04721b39a3","bytes":32442,"sha256":"49fed4798f5bb21524079a6f909208457ece1c9ee702e68a4181a09fb05303c5"},{"path":"continuation/permute_gradient_version_artifact_readback_v1/originals/compare_actual_pressure.py","blob_sha":"ca9eff2b7c2ad99481ec4146567639580b9e4b62","bytes":68431,"sha256":"95cf55c266d9b0aedc8fb5bb08ed82e1f6a7b7ff05299bfbee06914f9c1838db"},{"path":"continuation/permute_gradient_version_artifact_readback_v1/originals/run_reference_pressure.py","blob_sha":"4c2ed8a7f1e0fb8fdbdf72dbaba62ae735716d1f","bytes":31381,"sha256":"106bcc95ffc4a2ec949b69b10251af44dee7049a71c8012b970d5fdabfb107f6"},{"path":"continuation/permute_gradient_version_artifact_readback_v1/originals/run_bounded_collector.py","blob_sha":"bbc422afffad24e03587779ebfecdeb654d9ddd3","bytes":31821,"sha256":"34f6c8a105daf881de9e3ae69e2fd815a0f36d49243a977b0f2502e4d94233de"},{"path":"continuation/permute_gradient_version_artifact_readback_v1/originals/complete-inputs.json","blob_sha":"20aae7404edf09a1d40cb76ba019f8e677eb1f85","bytes":40974,"sha256":"ecad57419a6266dcb1a21cd4762f3710540863acd3330f85288bc4594b7c50d9"},{"path":"continuation/permute_gradient_version_artifact_readback_v1/originals/current_runtime_process.py","blob_sha":"d4341ebeaea9423433f92b1ea19807445a843724","bytes":9586,"sha256":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"}]''')
EXPECTED = json.loads(r'''{"repository":"TrillionniumFoundation/HeptaTorch","original_run":51246376102,"original_job":158299689269,"original_head":"884ef34cae066659713c9338044205290dd07a5c","original_workflow":".github/workflows/hia-permute-gradient-version-native-qualification.yml","original_artifact":17631594911,"original_artifact_name":"permute-gradient-version-actual-51246376102-1","original_artifact_bytes":5602704104,"original_artifact_declared_digest":"sha256:010cc01c3c1bb3b6514f92b27bd881b273a010e31d764dec4789a514ae70ca9d"}''')
LIMITS = json.loads(r'''{"max_single_range_bytes":33554432,"max_transferred_bytes":134217728,"max_requests":256,"cache_block_bytes":1048576,"max_cache_bytes":12582912,"max_archive_members":200000,"max_member_bytes":16777216,"max_selected_bytes":67108864,"max_console_stderr_bytes":65536}''')
def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest())
def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    assert __debug__ and sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12)
    assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    assert not os.environ.get("GH_TOKEN")
    root=args.repository.resolve(strict=True)
    output=args.output.absolute()
    assert output.resolve()==output and not output.exists()
    output.mkdir(parents=True)
    report=dict(schema="heptatorch.permute-gradient-version-readback.SOURCE.v1",status="FAIL",
                actual_CPython=True,actual_HTTP=False,actual_native=False,actual_Torch=False,
                complete_source_inputs=[],controls=[],error=None)
    primary=None
    try:
        bodies={}
        for pin in PINS:
            path=root/pin["path"]
            assert path.resolve(strict=True)==path
            before=path.lstat()
            assert stat.S_ISREG(before.st_mode) and before.st_nlink==1 and before.st_size==pin["bytes"]<=1048576
            raw=path.read_bytes()
            assert identity(raw)=={k:pin[k] for k in ("bytes","sha256","blob_sha")}
            after=path.lstat()
            stable=("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")
            assert tuple(getattr(before,k) for k in stable)==tuple(getattr(after,k) for k in stable)
            if path.suffix==".py":
                compile(raw,str(path),"exec",dont_inherit=True,optimize=0)
            bodies[pin["path"]]=raw
            report["complete_source_inputs"].append(pin)
        proof=json.loads(bodies[PINS[2]["path"]])
        old=bodies[proof["before"]["pin"]["path"]].decode("utf-8")
        new=bodies[PINS[0]["path"]].decode("utf-8")
        assert old==proof["before"]["source"] and new==proof["after"]["source"]
        current=old
        for edit in proof["ordered_literal_edits"]:
            assert current.count(edit["before"])==1
            current=current.replace(edit["before"],edit["after"])
        assert current==new
        for edit in reversed(proof["ordered_literal_edits"]):
            assert current.count(edit["after"])==1
            current=current.replace(edit["after"],edit["before"])
        assert current==old
        old_ast,new_ast=ast.parse(old),ast.parse(new)
        old_defs={n.name:ast.get_source_segment(old,n) for n in old_ast.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
        new_defs={n.name:ast.get_source_segment(new,n) for n in new_ast.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
        assert old_defs.keys()==new_defs.keys()
        protected=[name for name in old_defs if name not in ("admit_original","main")]
        assert all(old_defs[name]==new_defs[name] for name in protected)
        report["unchanged_complete_functions_and_classes"]=protected
        config=json.loads(bodies[PINS[1]["path"]])
        assert config["limits"]==LIMITS
        assert config["program_identity"]==identity(new.encode())
        assert config["selectors"]==proof["selectors"] and len(config["selectors"])==25
        assert config["required_roles"]==proof["required_roles"]==[
            "comparison-status","comparison-stderr","comparison-terminal","comparison-report",
            "main54-outer","native16-outer","reference16-outer"]
        assert len({x["role"] for x in config["selectors"]})==25
        assert len({x["suffix"] for x in config["selectors"]})==25
        assert all(x["suffix"].startswith("hia-permute-gradient-version-51246376102-1/")
                   for x in config["selectors"])
        assert proof["unchanged_limits"]==LIMITS
        assert proof["target"]==EXPECTED and proof["immutable_original_head"]==EXPECTED["original_head"]
        copies=proof["original_source_copies"]
        copied={row["copy"]["path"].rsplit("/",1)[1]:row for row in copies}
        assert len(copies)==len(copied)==9
        for row in copies:
            assert row["complete_byte_equal"] is True
            assert identity(bodies[row["copy"]["path"]])=={
                key:row["original"][key] for key in ("bytes","sha256","blob_sha")}
        provenance=proof["selector_provenance"]
        assert [row["role"] for row in provenance]==[row["role"] for row in config["selectors"]]
        for selector,row in zip(config["selectors"],provenance):
            assert selector["suffix"]==config["original_scope_directory"]+"/"+row["relative_member"]
            text=bodies[row["source"]["path"]].decode()
            assert all(literal in text for literal in row["complete_source_literals"])
            if "invocation" in row:
                invocation=row["invocation"]
                text=bodies[invocation["source"]["path"]].decode()
                literals=invocation.get("complete_source_literals",[invocation.get("complete_source_literal")])
                assert all(type(literal) is str and literal in text for literal in literals)
        scope=proof["scope_derivation"]
        workflow=bodies[scope["source"]["path"]].decode()
        assert scope["complete_scope_literal"] in workflow
        assert scope["complete_upload_name_literal"] in workflow
        assert scope["complete_uploaded_scope_literal"] in workflow
        assert scope["run"]==EXPECTED["original_run"] and scope["attempt"]==1
        assert scope["derived_member_prefix"]==config["original_scope_directory"]+"/"
        pressure=json.loads(bodies[copied["complete-inputs.json"]["copy"]["path"]])
        for role,name in (("driver","run_native_pressure.py"),("main_driver","run_retained_permute.py"),
                          ("main_fixture","fixture-input.json"),("comparator","compare_actual_pressure.py"),
                          ("reference_driver","run_reference_pressure.py")):
            assert pressure["roles"][role]==copied[name]["original"]
        main_fixture=json.loads(bodies[copied["fixture-input.json"]["copy"]["path"]])
        assert copied["current_runtime_process.py"]["original"] in main_fixture["files"]
        capture=json.loads(bodies[config["original_terminal_capture"]["path"]])
        observed=json.loads(bodies[config["original_run_and_job_metadata"]["path"]])
        artifacts=json.loads(bodies[config["original_artifacts_metadata"]["path"]])
        assert capture["run"]==EXPECTED["original_run"] and capture["job"]==EXPECTED["original_job"]
        assert capture["head"]==EXPECTED["original_head"] and capture["workflow_path"]==EXPECTED["original_workflow"]
        assert capture["log_GET_count"]==capture["maximum_log_GETs"]==1
        assert capture["qualification_claimed"] is False
        assert capture["original_run_conclusion"]==capture["original_job_conclusion"]=="failure"
        assert capture["original_failure_steps"][0]["number"]==51
        assert len(capture["original_failure_steps"])==1
        assert artifacts["total_count"]==len(artifacts["artifacts"])==2
        selected=[row for row in artifacts["artifacts"] if row["id"]==EXPECTED["original_artifact"]]
        sibling=[row for row in artifacts["artifacts"] if row["id"]==17633356354]
        assert len(selected)==len(sibling)==1
        original_artifact=selected[0]
        report["complete_source_selector_provenance"]=provenance
        report["original_capture"]=config["original_terminal_capture"]
        report["original_artifacts_metadata"]=config["original_artifacts_metadata"]
        report["no_new_original_log_or_artifact_read_in_SOURCE"]=True
        module=types.ModuleType("exact_permute_version_original_reader")
        module.__file__=str(root/PINS[0]["path"])
        exec(compile(new,module.__file__,"exec",dont_inherit=True,optimize=0),module.__dict__)
        module.admit_original(config)
        report["controls"].append(dict(name="fixed-completed-run-tuple",status="PASS"))
        for key,value in EXPECTED.items():
            changed=copy.deepcopy(config)
            changed[key]=value+1 if type(value) is int else value+"-changed"
            try:
                module.admit_original(changed)
            except ValueError:
                report["controls"].append(dict(name="wrong-"+key,status="PASS_REFUSAL"))
            else:
                raise AssertionError("changed exact tuple accepted: "+key)
        for key in ("original_run","original_job","original_artifact","original_artifact_bytes"):
            changed=copy.deepcopy(config)
            changed[key]=True
            try:
                module.admit_original(changed)
            except ValueError:
                report["controls"].append(dict(name="bool-is-not-integer-"+key,status="PASS_REFUSAL"))
            else:
                raise AssertionError("bool target accepted")
        for case in (None,[],{},{"original_run":51246376102}):
            try:
                module.admit_original(case)
            except ValueError:
                report["controls"].append(dict(name="incomplete-config-"+str(len(report["controls"])),status="PASS_REFUSAL"))
            else:
                raise AssertionError("incomplete fixed tuple accepted")
        wrong_sibling=copy.deepcopy(config)
        for key,field in (("original_artifact","id"),("original_artifact_name","name"),
                          ("original_artifact_bytes","size_in_bytes"),
                          ("original_artifact_declared_digest","digest")):
            wrong_sibling[key]=sibling[0][field]
        try:
            module.admit_original(wrong_sibling)
        except ValueError:
            report["controls"].append(dict(name="same-run-unified4005-sibling-artifact-refused",status="PASS_REFUSAL"))
        else:
            raise AssertionError("unrelated same-run artifact admitted")
        main_node=next(node for node in new_ast.body if isinstance(node,ast.FunctionDef) and node.name=="main")
        def original_statement(label):
            selected=[node for node in ast.walk(main_node) if isinstance(node,ast.Expr)
                      and isinstance(node.value,ast.Call)
                      and isinstance(node.value.func,ast.Name) and node.value.func.id=="need"
                      and len(node.value.args)==2 and isinstance(node.value.args[1],ast.Constant)
                      and node.value.args[1].value==label]
            assert len(selected)==1
            return selected[0]
        def original_assignment(name):
            selected=[node for node in ast.walk(main_node) if isinstance(node,ast.Assign)
                      and len(node.targets)==1 and isinstance(node.targets[0],ast.Name)
                      and node.targets[0].id==name]
            assert len(selected)==1
            return selected[0]
        guard_specs=[
            ("run","exact completed original failed Main54 and Version16 workflow",[]),
            ("artifact","exact unexpired original artifact metadata",[]),
            ("jobs","one original Main54 and Version16 job",[]),
            ("job","exact completed original failed comparison job",["job"]),
            ("step51","exact original failed comparison step51",["job","failed"]),
        ]
        def guard_namespace():
            return dict(need=module.need,config=copy.deepcopy(config),
                        run=copy.deepcopy(observed["complete_run"]),
                        jobs=copy.deepcopy(observed["complete_jobs"]),
                        artifact=copy.deepcopy(original_artifact))
        compiled={}
        for name,label,assignments in guard_specs:
            statements=[copy.deepcopy(original_assignment(item)) for item in assignments]
            statements.append(copy.deepcopy(original_statement(label)))
            code=compile(ast.Module(body=statements,type_ignores=[]),
                         "<actual-complete-reader-metadata-guard>","exec",dont_inherit=True,optimize=0)
            compiled[name]=code
            exec(code,guard_namespace())
            report["controls"].append(dict(name="actual-source-recorded-metadata-"+name,status="PASS",
                                           actual_HTTP=False))
        cases=[]
        env=guard_namespace();env["run"]["conclusion"]="success";cases.append(("run","changed-run-conclusion",env))
        env=guard_namespace();env["artifact"]=copy.deepcopy(sibling[0]);cases.append(("artifact","same-run-sibling-metadata",env))
        env=guard_namespace();env["jobs"]["total_count"]=2;cases.append(("jobs","changed-job-population",env))
        env=guard_namespace();env["jobs"]["jobs"][0]["id"]+=1;cases.append(("job","changed-exact-job",env))
        env=guard_namespace()
        next(row for row in env["jobs"]["jobs"][0]["steps"] if row["number"]==51)["conclusion"]="success"
        cases.append(("step51","changed-original-failed-step",env))
        for kind,name,env in cases:
            try:
                exec(compiled[kind],env)
            except ValueError:
                report["controls"].append(dict(name="actual-source-"+name,status="PASS_REFUSAL",actual_HTTP=False))
            else:
                raise AssertionError("changed exact original metadata accepted: "+name)
        assert len(report["controls"])==len({row["name"] for row in report["controls"]})==29
        controls=module.selftest(config["limits"])
        assert controls["status"]=="PASS" and controls["actual_CPython"] is True and controls["actual_HTTP"] is False
        report["complete_original_range_Zip32_Zip64_CRC_and_failed_fetch_controls"]=controls
        for pin in PINS:
            assert identity((root/pin["path"]).read_bytes())=={k:pin[k] for k in ("bytes","sha256","blob_sha")}
        assert len(controls["checks"])==12
        report.update(status="PASS_EXACT_PERMUTE_VERSION_READBACK_SOURCE_ONLY",
                      exact_target_controls=19,actual_metadata_source_controls=10,
                      complete_control_count=len(report["controls"]),whole_source_input_count=len(PINS),
                      original_range_controls=len(controls["checks"]),
                      exact_selector_count=25,required_role_count=7,
                      whole_forward_inverse=True,all_source_inputs_unchanged=True,
                      original_case_counts_not_inferred=True,original_verdict_unchanged=True)
    except BaseException:
        primary=sys.exc_info()[1]
        report["error"]=traceback.format_exc()
    finally:
        raw=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
        with (output/"source-report.json").open("xb") as stream:
            assert stream.write(raw)==len(raw)
        assert (output/"source-report.json").read_bytes()==raw
        print(json.dumps(dict(status=report["status"],source_report=identity(raw),
                             target_controls=report.get("exact_target_controls"),
                             range_controls=report.get("original_range_controls")),sort_keys=True),flush=True)
    if primary is not None:
        raise primary
if __name__=="__main__":
    main()
