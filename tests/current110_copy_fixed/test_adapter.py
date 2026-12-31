#!/usr/bin/env python3
"""Pure controls for the original full copy112/fixed208 CI adapter.

No Torch import, native launch, H call, or numerical qualification occurs here.
Synthetic comparator records are explicitly test fixtures.
"""
import ast,contextlib,copy,hashlib,inspect,io,json,os,sys,tempfile,types
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
ENTRY=ROOT/"tools/current_runtime/current110_copy_fixed.py"
M=types.ModuleType("current110_copy_fixed_controls");M.__file__=str(ENTRY)
exec(compile(ENTRY.read_bytes(),str(ENTRY),"exec",dont_inherit=True,optimize=0),M.__dict__)
CHECKS=[]
def record(name,details=None):
    CHECKS.append(dict(name=name,status="PASS",details=details))
def reject(name,call,contains=None):
    try:call()
    except (AssertionError,ValueError,KeyError,TypeError,FileNotFoundError) as error:
        if contains is not None:assert contains in str(error),(name,type(error).__name__,str(error))
        record(name,dict(error_type=type(error).__name__,message=str(error)))
    else:raise AssertionError("negative control accepted: "+name)
def raw_function(raw,name):
    node=next(n for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))and n.name==name)
    return "".join(raw.decode().splitlines(keepends=True)[node.lineno-1:node.end_lineno]).encode()
def store(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb")as out:out.write(raw)
    return dict(path=str(path),**M.pin(raw))
def same_pin(raw,row):
    assert M.pin(raw)=={k:row[k]for k in ("bytes","sha256")}
    assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==row["git_blob_sha1"]

FRAW=(ROOT/"tests/current110_copy_fixed/FROZEN_INPUTS.json").read_bytes()
assert M.pin(FRAW)==M.FROZEN_IDENTITY
F=M.parse(FRAW)
ORIGINAL={n:(ROOT/r["path"]).read_bytes()for n,r in F["original"].items()}
for name,raw in ORIGINAL.items():same_pin(raw,F["original"][name])
M.K=M.original_bindings(ORIGINAL["RUN_PROBE.original.py"])
for name in ("pin","enc","read","put","tree","finish_watch","need","module","worker_argv","output_inventory"):
    assert raw_function(ORIGINAL["RUN_PROBE.original.py"],name)==raw_function(ENTRY.read_bytes(),name),name
record("eleven_complete_original_files_and_ten_entire_original_helpers")
assert M.RESOURCES==dict(worker_timeout_seconds=330,comparator_timeout_seconds=30,
    native_and_replay_timeout_seconds=10,outer_timeout_seconds=420,
    memory_max_bytes=4294967296,nice=19,cpu_quota=None)
record("original330_30_10_420_4GiB_Nice19_resource_contract")

ALL={}
for family,count in (("copy112",112),("fixed208",208)):
    plan_raw=ORIGINAL[family.upper()+"_PLAN.json"];plan=M.parse(plan_raw)
    M.watch={}
    actual,row,fact=M.validate_saved_reference(ROOT,F,family,plan,ORIGINAL["CONTROLS.original.json"])
    M.finish_watch()
    assert len(actual["cases"])==count and fact["population"]==count
    assert fact["Torch_executed_in_CI"]is False
    assert fact["historical_installation_physical_files_reread_in_CI"]is False
    assert fact["new_H_execution_record_created"]is False and fact["numerical_qualification"]is None
    for info in F["historical"][family]["files"].values():same_pin((ROOT/info["path"]).read_bytes(),info)
    ALL[family]=(plan,actual,row,fact)
    record("complete_archived_reference_"+family,dict(cases=count,original_job=fact["original_job"],all_original_case_bytes_equal_inventory=True))
    changed=copy.deepcopy(F)
    changed["historical"][family]["files"]["actual"]["sha256"]="0"*64
    M.watch={}
    reject("reference_exact_bytes_"+family,
           lambda:M.validate_saved_reference(ROOT,changed,family,plan,ORIGINAL["CONTROLS.original.json"]))
M.watch={}
shared,row=M.load_admission(ROOT,F["common_admission"])
assert list(inspect.signature(shared.ci_locks).parameters)==["observe","package","native_report","machine_report","head"]
assert list(inspect.signature(shared.api_verify_ci_endpoint).parameters)==["read","source_lock","actual_lock"]
assert len(shared.CI_FIXED_COMMON["required_functions"])==10
assert len(shared.CI_FIXED_COMMON["limits"])==14
record("same_frozen_common_all64_admission_and_exact_callable_interfaces")

with tempfile.TemporaryDirectory(prefix="current110-copy-fixed-controls-") as temporary:
    T=Path(temporary).resolve()
    for family,(plan,reference,reference_row,_)in ALL.items():
        bound,raw,relation=M.bind_plan(ORIGINAL[family.upper()+"_PLAN.json"],T/"helpers/owner_observer.py",family)
        expected=copy.deepcopy(plan);expected["owner_path"]=str(T/"helpers/owner_observer.py")
        assert bound==expected and relation["complete_cases_equal"]is True
        edit=relation["edits"][0];before=edit["before_utf8"].encode();after=edit["after_utf8"].encode();at=edit["offset"]
        original=relation["original_whole_utf8"].encode();current=relation["current_whole_utf8"].encode()
        assert original[:at]+after+original[at+len(before):]==current
        assert current[:at]+before+current[at+len(after):]==original
        assert relation["source_execution_qualification"]is None
        if family=="copy112":
            assert sum(len(c["rejected_versions"])for c in bound["cases"])==448
            assert all(type(v)is int for c in bound["cases"]for v in c["rejected_versions"])
            assert any(v>(1<<53)for c in bound["cases"]for v in c["rejected_versions"])
        record("single_complete_plan_locator_inverse_"+family,dict(cases=len(bound["cases"])))
    reject("duplicate_JSON_key",lambda:M.parse(b'{"a":1,"a":2}'),"duplicate JSON key")
    assert M.parse(b'{"x":18446744073709551615}')["x"]==18446744073709551615
    record("unsafe_integer_exact_parse")
    for name,payload in (("read",b"actual ordinary file"),):
        p=T/name;p.write_bytes(payload);M.watch={}
        assert M.read(p)==payload
        p.write_bytes(b"different physical bytes")
        reject("version_changes_refused",lambda:M.read(p))
    target=T/"target";target.write_bytes(b"target")
    link=T/"symbolic";link.symlink_to(target);M.watch={}
    reject("symlink_refused",lambda:M.read(link))
    hard=T/"hard";os.link(target,hard);M.watch={}
    reject("hardlink_refused",lambda:M.read(hard))
    M.watch={}

    def synthetic_native(family):
        plan,reference,_,_=ALL[family];native=copy.deepcopy(reference)
        native.update(backend="native",native_sessions=len(plan["cases"]),
                      native_imported_oracle_modules=[],immutable_installation=None)
        if family=="copy112":native.update(entry_policy="current",raw_refusals=448)
        for c,r in zip(plan["cases"],native["cases"]):
            r["ownership"]={"only_descriptor_pages_remain":True,"all_eight_tables_checked":True}
            r["replay"]={"all_wire_bytes_equal":True}
            if family=="copy112":
                r["public_copy_wire"]={"actual_copy_call_verified":True}
                r["raw_version_refusals"]=[]
                for version in c["rejected_versions"]:
                    owner={"sha256":"a"*64,"length":4096,"pointer":4096}
                    r["raw_version_refusals"].append(dict(version=version,status=7,
                      all_owner_bytes_and_pointer_unchanged=True,owner_before=owner,owner_after=dict(owner)))
        return native

    def comparator(family,fixture,name,expected_exit,expected_passed=None):
        here=T/("comparison-"+family+"-"+name);here.mkdir()
        plan,reference,reference_row,_=ALL[family]
        ar=store(here/"ACTUAL.fixture.json",M.enc(fixture))
        pr=store(here/"PLAN.json",ORIGINAL[family.upper()+"_PLAN.json"])
        out=here/"COMPARISON.json";old_argv=sys.argv
        sys.argv=[str(ROOT/F["original"][family.upper()+"_COMPARE.py"]["path"]),
                  "--reference",reference_row["path"],"--actual",ar["path"],
                  "--plan",pr["path"],"--output",str(out)]
        buffer=io.StringIO();exit_code=None
        try:
            with contextlib.redirect_stdout(buffer):
                try:
                    exec(compile(ORIGINAL[family.upper()+"_COMPARE.py"],sys.argv[0],"exec"),
                         {"__name__":"__main__","__file__":sys.argv[0]})
                except SystemExit as error:exit_code=error.code
        finally:sys.argv=old_argv
        assert exit_code==expected_exit,(family,name,exit_code,expected_exit)
        result=M.parse(out.read_bytes())
        assert M.validate_comparison(result,plan,reference_row,ar,pr,family)==(expected_exit==0)
        if expected_passed is not None:assert result["passed"]==expected_passed
        record("unchanged_original_comparator_"+family+"_"+name,
               dict(synthetic_fixture=True,count=result["count"],passed=result["passed"],exit_code=exit_code,
                    native_executed=False,Torch_executed=False))
        return result,ar,pr

    def flip_word(value):
        if isinstance(value,dict):
            if "words"in value and value["words"]:
                value["words"][0]^=1
                return True
            return any(flip_word(item)for item in value.values())
        if isinstance(value,list):return any(flip_word(item)for item in value)
        return False

    for family,count in (("copy112",112),("fixed208",208)):
        plan=ALL[family][0];base=synthetic_native(family)
        M.validate_native_actual(base,plan,family)
        baseline,ar,pr=comparator(family,base,"exact_reference_fixture",0,count)
        bad=copy.deepcopy(base);assert flip_word(bad["cases"][0]["outcome"])
        comparator(family,bad,"one_integer_word_despite_PASS_OBSERVATION",1,count-1)
        bad=copy.deepcopy(base);bad["cases"][0]["warnings"].append({"category":"UserWarning","message":"mutated"})
        comparator(family,bad,"warning_changed",1,count-1)
        for field in ("ownership","replay"):
            bad=copy.deepcopy(base)
            bad["cases"][0][field]["only_descriptor_pages_remain"if field=="ownership"else"all_wire_bytes_equal"]=False
            comparator(family,bad,field+"_false",1,count-1)
            reject(family+"_"+field+"_admission",lambda bad=bad:M.validate_native_actual(bad,plan,family))
        bad=copy.deepcopy(base);bad["cases"][0]["status"]="FAIL_OBSERVATION"
        comparator(family,bad,"observation_failure",1,count-1)
        bad=copy.deepcopy(base);bad["native_imported_oracle_modules"]=["torch"]
        reject(family+"_oracle_import_refused",lambda:M.validate_native_actual(bad,plan,family))
        bad=copy.deepcopy(base);bad["cases"].pop()
        reject(family+"_missing_case_refused",lambda:M.validate_native_actual(bad,plan,family))
        bad=copy.deepcopy(base);bad["cases"][:2]=reversed(bad["cases"][:2])
        reject(family+"_changed_case_order_refused",lambda:M.validate_native_actual(bad,plan,family))
        bad=copy.deepcopy(baseline);bad["passed"]-=1
        reject(family+"_forged_pass_count",lambda:M.validate_comparison(bad,plan,ALL[family][2],ar,pr,family))
        bad=copy.deepcopy(baseline);bad["exact_all_integer_words_including_NaN_signed_zero_and_infinity"]=False
        reject(family+"_weakened_compare_contract",lambda:M.validate_comparison(bad,plan,ALL[family][2],ar,pr,family))
    plan=ALL["copy112"][0];base=synthetic_native("copy112")
    for key in ("status","version","pointer","length","sha256","missing_refusal","public_copy"):
        bad=copy.deepcopy(base);case=bad["cases"][0];refusal=case["raw_version_refusals"][0]
        if key=="status":refusal["status"]=0
        elif key=="version":refusal["version"]^=1
        elif key in("pointer","length"):refusal["owner_after"][key]+=1
        elif key=="sha256":refusal["owner_after"][key]="b"*64
        elif key=="missing_refusal":case["raw_version_refusals"].pop()
        else:case["public_copy_wire"]["actual_copy_call_verified"]=False
        comparator("copy112",bad,"refusal_or_public_"+key,1,111)
        reject("copy112_refusal_or_public_"+key,lambda bad=bad:M.validate_native_actual(bad,plan,"copy112"))

    cg="/current110-controls/probe"
    properties={"MemoryMax":"4294967296","Nice":"19","RuntimeMaxUSec":"7min",
                "KillMode":"control-group","CPUQuotaPerSecUSec":"infinity","ControlGroup":cg}
    limits={"aggregate_memory_max_bytes":4294967296,"runtime_max_seconds":420,"nice":19,
            "service_CPU_quota":None,"properties":properties,"cgroup":cg,
            "cgroup_membership":"0::"+cg+"\n","systemctl_stderr":"",
            "systemctl_stdout":"".join(k+"="+v+"\n"for k,v in properties.items()),
            "ancestor_CPU_limits":[{"cgroup":"/sys/fs/cgroup"+cg,"quota":"max","period":100000,"cpu_max":"max 100000"}]}
    M.check_probe_resources(M.enc(limits),"copy112","0::"+cg+"\n",19)
    record("exact420_second_group_resource_fixture",{"synthetic_fixture":True})
    for key,value in (("aggregate_memory_max_bytes",4294967297),("runtime_max_seconds",600),
                      ("nice",0),("service_CPU_quota",100)):
        bad=copy.deepcopy(limits);bad[key]=value
        reject("group_resource_changed_"+key,
               lambda bad=bad:M.check_probe_resources(M.enc(bad),"copy112","0::"+cg+"\n",19))
    bad=copy.deepcopy(limits);bad["ancestor_CPU_limits"][0].update(quota="100000",cpu_max="100000 100000")
    reject("stage_CPU_quota_refused",lambda:M.check_probe_resources(M.enc(bad),"copy112","0::"+cg+"\n",19))
    bad=copy.deepcopy(limits);bad["properties"]["RuntimeMaxUSec"]="10min"
    bad["systemctl_stdout"]="".join(k+"="+v+"\n"for k,v in bad["properties"].items())
    reject("wall_property_widening_refused",lambda:M.check_probe_resources(M.enc(bad),"copy112","0::"+cg+"\n",19))
    reject("different_actual_cgroup_refused",lambda:M.check_probe_resources(M.enc(limits),"copy112","0::/other\n",19))
    reject("different_actual_nice_refused",lambda:M.check_probe_resources(M.enc(limits),"copy112","0::"+cg+"\n",0))
    bad=copy.deepcopy(limits);bad["systemctl_stdout"]+="MemoryMax=1\n"
    reject("raw_systemctl_record_mismatch",lambda:M.check_probe_resources(M.enc(bad),"copy112","0::"+cg+"\n",19))

    child_dir=T/"process-controls";child_dir.mkdir()
    command=[sys.executable,"-I","-S","-B","-c",
             "import sys; b=sys.stdin.buffer.read(); sys.stdout.buffer.write(b); sys.stderr.buffer.write(b'expected-error'); sys.exit(7)"]
    cp,row,out,err=M.run_child(command,{"PATH":""},b"\x00whole-child-input\xff",2,child_dir,"terminal",T)
    assert cp["exit_code"]==7 and cp["timed_out"]is False
    assert cp["stdout_EOF"]is cp["stderr_EOF"]is cp["child_reaped"]is True
    assert out==b"\x00whole-child-input\xff" and err==b"expected-error"
    assert M.pin(out)==M.ident(cp["stdout"]) and M.pin(err)==M.ident(cp["stderr"])
    record("new_process_wrapper_complete_nonzero_binary_stdio",{"native_executed":False,"Torch_executed":False,"exit_code":7})
    cp,row,out,err=M.run_child([sys.executable,"-I","-S","-B","-c","import time; time.sleep(5)"],
                              {"PATH":""},b"",0.05,child_dir,"timeout",T)
    assert cp["timed_out"]is True and cp["exit_code"]==-9
    assert cp["stdout_EOF"]is cp["stderr_EOF"]is cp["child_reaped"]is True
    record("new_process_wrapper_timeout_reaped_and_preserved",{"native_executed":False,"Torch_executed":False,"exit_code":-9})
    M.watch={}

assert not any(n=="torch"or n.startswith("torch.")or n=="numpy"or n.startswith("numpy.")for n in sys.modules)
print(json.dumps(dict(
    schema="heptatorch.current110.copy-fixed-ci.pure-controls.v1",
    status="PASS_COMPLETE_ORIGINAL_COMPARE_AND_ADAPTER_CONTROLS",
    checks=len(CHECKS),results=CHECKS,
    original_populations={"copy112":112,"fixed208":208,"raw_refusals":448},
    historical_references_fully_read=True,
    original_workers_executed=False,
    comparator_records_are_synthetic_controls=True,
    actual_CI_common_admission_executed=False,
    native_executed=False,Torch_executed=False,H_operations=0,
    numerical_qualification=None),sort_keys=True,indent=2))
