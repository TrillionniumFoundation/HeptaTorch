#!/usr/bin/env python3
"""Actual SOURCE controls before one exact original allocation artifact readback."""
import argparse, ast, copy, hashlib, json, os, stat, sys, traceback, types
from pathlib import Path
PINS = json.loads(r'''[{"path":"continuation/private_allocation_artifact_readback_v1/read_original_allocation.py","blob_sha":"745b0e55c29beaf93d78789b65ca5af34c939682","bytes":35862,"sha256":"12f141c0805c5df3508399cfc286767c54e163b5371c683c98311a53614e41a5"},{"path":"continuation/private_allocation_artifact_readback_v1/input.json","blob_sha":"b5e1f9b2c3f28405b61253facd8910cca6506354","bytes":7210,"sha256":"3e45b963f75d9c16bcf31f49d4cd8491b8e948d754137edbfbe30903e5cf1301"},{"path":"continuation/private_allocation_artifact_readback_v1/complete-reader-derivation.json","blob_sha":"03c98b812d1ad16b4bb87e62fa418ac6fc7df7be","bytes":80111,"sha256":"2bb996d1565dae293c1d5c0542e24a2b8fd300d52b05c72c59e9916fce86a901"},{"path":"continuation/private_allocation_artifact_readback_v1/original-artifact-metadata.json","blob_sha":"83d67aaf720f342ec6855e0db08fb712840428ea","bytes":976,"sha256":"3e1a05cfb67a5a173b3256ea08461d435c160198756cf508999bf4da17539b72"},{"path":".github/workflows/hia-nested-sub-allocation-qualification.yml","blob_sha":"8ffea0d7ff29024da003a6373ce1ca1aed2d682b","bytes":54322,"sha256":"155e49ca18287c9030bc47c651601a0f1a03bc7a440107bd456440fd825cee0b"},{"path":"continuation/f64_nested_sub_v1/allocation-followup-v1/gate_allocation.py","blob_sha":"21e34673d7c56523e8c8584b2bfd761d7dc50898","bytes":19230,"sha256":"9bd3a64ffd63e509f8d15ced5ee0e01132afd31b97f505363a6bf79056482197"},{"path":"continuation/f64_nested_sub_v1/allocation-followup-v1/run_allocation.py","blob_sha":"cdbe14ee5892e83954bc663c22c8db701cbeb3aa","bytes":31530,"sha256":"2b115c9ce93fb67a12a7b9d51f80624dcbcc369c6aa264c6c9c0f1189f52b9ca"},{"path":"continuation/f64_nested_sub_v1/allocation-followup-v1/private-output-capacity-v1/ci-v1/supervise_private.py","blob_sha":"1a8ab71a926165915c406f60c0b7847cb451ae5b","bytes":6838,"sha256":"70fe8e441e507bdad9932a6cd0aa6df6a53040024bd76f270a1e49c55c25b9cc"},{"path":"continuation/native_failure_report_recovery_v1/optimizer30-bounded-v1/read_original_failure.py","blob_sha":"d2361bce05feb1ab92b0685086ea5f17897fcb7f","bytes":35074,"sha256":"7809709eea4e70b22d353ae884cbcf0534f2b4f8919a4aff2e33d943f3110e66"},{"path":"continuation/actual_collector_terminal_recovery_v1/private-capacity-native/cb43218671edf7a2019cc080233ca19c671797cc/single-terminal-log-capture.json","blob_sha":"0076c38a71a811d1c831abb9301b45548609cf7e","bytes":1643,"sha256":"10fa41ff37633dd192d9918252ec956e60cd93748583d012da19370419f6b9c6"},{"path":"continuation/actual_collector_terminal_recovery_v1/private-capacity-native/cb43218671edf7a2019cc080233ca19c671797cc/single-terminal-log-intent.json","blob_sha":"9d287dfb2cbdcec14d3286f366f41442e23749e8","bytes":24221,"sha256":"ba396294906e74d49ff97acdf2c1f76a356481232b7331fb8fffec719f9ed8bc"},{"path":"continuation/actual_collector_terminal_recovery_v1/private-capacity-native/cb43218671edf7a2019cc080233ca19c671797cc/root-workflow-success-and-transport-stop.json","blob_sha":"3883ce320a88432847f51e851668a3029b18d365","bytes":7930,"sha256":"5ea8059cd874a860188eb9764a04b24ff8109d13e387c4171d8b34c19b9954bf"}]''')
EXPECTED = json.loads(r'''{"repository":"TrillionniumFoundation/HeptaTorch","original_run":51230088484,"original_job":158241013732,"original_head":"cb43218671edf7a2019cc080233ca19c671797cc","original_workflow":".github/workflows/hia-nested-sub-allocation-qualification.yml","original_artifact":17629489027,"original_artifact_name":"nested-sub-allocation-qualification-51230088484-1","original_artifact_bytes":6842352125,"original_artifact_declared_digest":"sha256:7740fbcd279c82f76700722417a738bb46c95bbe49947956061206336f71eb98"}''')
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
    report=dict(schema="heptatorch.private-allocation-readback.SOURCE.v1",status="FAIL",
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
        assert len(config["selectors"])==12
        assert config["required_roles"]==["two-cold-join","private-capacity-gate","allocation-a","allocation-b","allocation-a-process","allocation-b-process"]
        assert len({x["role"] for x in config["selectors"]})==12
        assert len({x["suffix"] for x in config["selectors"]})==12
        assert all(x["suffix"].startswith("unified4005-scalar-native/51230088484-1/") for x in config["selectors"])
        module=types.ModuleType("exact_private_allocation_original_reader")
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
        for case in (None,[],{},{"original_run":51230088484}):
            try:
                module.admit_original(case)
            except ValueError:
                report["controls"].append(dict(name="incomplete-config-"+str(len(report["controls"])),status="PASS_REFUSAL"))
            else:
                raise AssertionError("incomplete fixed tuple accepted")
        controls=module.selftest(config["limits"])
        assert controls["status"]=="PASS" and controls["actual_CPython"] is True and controls["actual_HTTP"] is False
        report["complete_original_range_Zip32_Zip64_CRC_and_failed_fetch_controls"]=controls
        for pin in PINS:
            assert identity((root/pin["path"]).read_bytes())=={k:pin[k] for k in ("bytes","sha256","blob_sha")}
        report.update(status="PASS_EXACT_PRIVATE_ALLOCATION_READBACK_SOURCE_ONLY",
                      exact_target_controls=len(report["controls"]),whole_source_input_count=len(PINS),
                      original_range_controls=len(controls["checks"]),
                      whole_forward_inverse=True,all_source_inputs_unchanged=True)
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
