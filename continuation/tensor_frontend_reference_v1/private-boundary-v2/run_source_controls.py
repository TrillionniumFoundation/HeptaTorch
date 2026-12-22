#!/usr/bin/env python3
"""Real-file SOURCE controls for cache boundary v2; controlled process fixtures, no Torch."""
import ast
import copy
import hashlib
import json
import os
from pathlib import Path
import sys
import traceback
import types

BASE_ENVIRONMENT={"PATH":"/bin:/usr/bin","LANG":"C.UTF-8","LC_ALL":"C.UTF-8"}
FLAGS=dict(isolated=1,no_site=0,no_user_site=1,ignore_environment=1,dont_write_bytecode=1,optimize=0)
FOUR_UPDATES={"ATEN_CPU_CAPABILITY":"avx2","OMP_NUM_THREADS":"1","MKL_NUM_THREADS":"1","OPENBLAS_NUM_THREADS":"1"}
ORIGINAL={"blob_sha":"ff5f4eb33a672b33b258a35b85bdfbe6e60b8b66","bytes":6860,"sha256":"de03220a969f9799c41465351dc82be5ef52253813f64266a8546a6b876d2f62"}

def need(value,message):
    if not value:raise AssertionError("private boundary SOURCE controls: "+message)

def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())

def saved(path,value):
    raw=(json.dumps(value,sort_keys=True,indent=2,ensure_ascii=False)+"\n").encode()
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw)
    return dict(path=str(path),**identity(raw))

def error_record(error):
    return dict(type=type(error).__name__,message=str(error),traceback="".join(traceback.format_exception(error)))

class FileInputs:
    def __init__(self):self.reads=[]
    def bind(self,path,pin=None):
        path=Path(path);raw=path.read_bytes();actual=identity(raw)
        if isinstance(pin,str):need(actual["sha256"]==pin,"fixture whole source digest")
        elif pin is not None:need(all(actual[k]==v for k,v in pin.items() if k in actual),"fixture whole source identity")
        self.reads.append(dict(path=str(path),**actual));return raw

class Fixture:
    def __init__(self,root,source):
        self.root=root;root.mkdir()
        self.repo=root/"producer";self.repo.mkdir()
        self.output=root/"child-output";self.output.mkdir()
        self.script=self.repo/"subject.py";self.script.write_text("# complete controlled SOURCE script\n")
        self.python=self.repo/"python.bin";self.python.write_bytes(b"CONTROLLED_NON_EXECUTED_INTERPRETER\n")
        for name in ("tests/pinned_reference_custody.py","tests/pytorch_oracle.py",
                     "compatibility/pytorch-oracle-lock.json","build/pytorch-install.json",
                     "build/pytorch-reference-support-install.json"):
            p=self.repo/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text("{}\n")
        self.environment=dict(BASE_ENVIRONMENT);self.flags=dict(FLAGS)
        self.argv=[str(self.python),"-I","-B",str(self.script),"controlled-source-fixture"]
        self.pid=123456;self.extra_process={};self.oracle_mutation=None;self.receipt_mutation=None
        self.calls=[];self.reference_checks={"controlled_predicate_"+str(i):True for i in range(11)}
        common=types.ModuleType("common")
        def cneed(value,message):
            if not value:raise ValueError("controlled common: "+message)
        common.need=cneed;common.environment=lambda **kw:self.calls.append(["environment",kw])
        common.identity=lambda raw:dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
        common.decode=lambda raw:json.loads(raw);common.save=lambda path,value:saved(Path(path),value)
        common.module=lambda env,path,name:self.custody
        def check_process(env,directory,process,argv,timeout,cwd):
            cneed(process==self.process() and argv==self.argv and timeout==600 and cwd==self.repo,
                  "controlled original process arguments")
            self.calls.append(["check_process",list(argv),timeout])
        common.check_process=check_process
        self.common=common;self.inputs=FileInputs()
        self.env=dict(producer=self.repo,inputs=self.inputs,G=types.SimpleNamespace(relative=lambda p,n:p/n))
        self.custody=types.SimpleNamespace(BASE_ENVIRONMENT=BASE_ENVIRONMENT,
            CHECK_NAMES=tuple(self.reference_checks),actual_process=self.actual_process,
            source_files=lambda repo:[self.script],identity=self.physical,
            begin_torch_capture=lambda folder:self.capture(folder),
            finish_torch_capture=lambda value:self.calls.append(["finish_torch_capture"]),
            record_reference=self.record_reference,capture_wheel_entities=self.capture_wheel,
            finish_wheel_entities=self.finish_wheel,read_reference=self.read_reference,
            read_wheel_entities=self.read_wheel)
        module=types.ModuleType("private_boundary_controlled_subject")
        module.__file__=str(self.repo/"private_reference.py")
        previous=sys.modules.get("common");sys.modules["common"]=common
        try:exec(compile(source,module.__file__,"exec"),module.__dict__)
        finally:
            if previous is None:sys.modules.pop("common",None)
            else:sys.modules["common"]=previous
        module.os=types.SimpleNamespace(environ=self.environment,getuid=os.getuid)
        module.sys=types.SimpleNamespace(executable=str(self.python),argv=[str(self.script)])
        module.runpy=types.SimpleNamespace(run_path=self.run_oracle)
        self.module=module

    def physical(self,path):
        path=Path(path).resolve(strict=True);raw=path.read_bytes();info=path.stat()
        return dict(path=str(path),**identity(raw),device=info.st_dev,inode=info.st_ino,
                    mode=info.st_mode,links=info.st_nlink,mtime_ns=info.st_mtime_ns,ctime_ns=info.st_ctime_ns)
    def actual_process(self,script):
        result=dict(schema="heptatorch.pinned-reference.actual-process.v1",name="fixed_reference",
            pid=self.pid,ppid=123455,argv=list(self.argv),cwd=str(self.repo),
            python=self.physical(self.python),script=self.physical(script),flags=dict(self.flags),
            python_runtime=dict(implementation="controlled-source-fixture",version=[3,12],
                                full_version="CONTROLLED_SOURCE_NO_PROCESS"),
            platform=dict(sys_platform="linux",machine="x86_64"),environment=dict(self.environment))
        result.update(copy.deepcopy(self.extra_process));return result
    def process(self):return dict(pid=self.pid,argv=list(self.argv),controlled_source_fixture=True)
    def capture(self,folder):
        self.calls.append(["begin_torch_capture",str(folder)]);return dict(folder=str(folder))
    def run_oracle(self,path,run_name):
        self.calls.append(["controlled_oracle",str(path),run_name])
        if self.oracle_mutation is not None:self.oracle_mutation()
        torch=types.SimpleNamespace(backends=types.SimpleNamespace(cpu=types.SimpleNamespace(
            get_cpu_capability=lambda:"AVX2")),get_num_threads=lambda:1)
        return dict(torch=torch,PROVENANCE=dict(status="PASS",checks=dict(self.reference_checks)),ROWS=[])
    def record_reference(self,repo,folder,torch,prov,allow):
        receipt=dict(actual_process=self.actual_process(self.script),checks=copy.deepcopy(prov["checks"]),
                     full_installation_provenance_verified=True,controlled_source_fixture=True)
        if self.receipt_mutation is not None:self.receipt_mutation(receipt)
        saved(folder/"reference-inputs.json",receipt);self.calls.append(["record_reference"]);return receipt
    def capture_wheel(self,repo,folder,actual):
        saved(folder/"installed-before.json",dict(actual_process=actual,controlled_source_fixture=True))
        self.calls.append(["capture_wheel_entities"]);return dict(folder=folder)
    def finish_wheel(self,wheel,actual):
        saved(wheel["folder"]/"installed-after.json",dict(actual_process=actual,controlled_source_fixture=True))
        self.calls.append(["finish_wheel_entities"])
    def read_reference(self,raw,options,paths,actual):
        receipt=json.loads(raw("pytorch76/reference-inputs.json"))
        need(receipt["actual_process"]==actual,"controlled original reference actual process")
        self.calls.append(["read_reference"])
        return dict(full_installation_provenance_verified=True,complete_receipt=receipt,controlled_source_fixture=True)
    def read_wheel(self,repo,folder,bind,actual):
        before=json.loads(bind(folder/"installed-before.json"));after=json.loads(bind(folder/"installed-after.json"))
        need(before["actual_process"]==after["actual_process"]==actual,"controlled installed original identities")
        self.calls.append(["read_wheel_entities"])
        return dict(all_actual_installed_inputs_unchanged=True,controlled_source_fixture=True)
    def begin(self):return self.module.begin(self.env,self.output,self.script)
    def read(self):
        self.inputs=FileInputs();self.env["inputs"]=self.inputs
        return self.module.read(self.env,self.output,self.root,self.process(),self.argv,600)
    def binding(self):
        path=self.output/"private-reference-custody"/"binding.json"
        return path,json.loads(path.read_bytes())

CASES=[["positive","separate-child-a"],["positive","separate-child-b"],["begin","initial-extra-environment"],["begin","initial-wrong-flags"],["begin","preexisting-cache"],["begin","symlink-cache"],["begin","unknown-after-import-environment"],["begin","wrong-after-import-cache"],["begin","missing-after-import-cache"],["begin","receipt-process-mismatch"],["begin","false-original-provenance"],["begin","extra-original-provenance"],["finish","unknown-environment"],["finish","different-cache"],["finish","changed-argv"],["read","rehashed-actual-extra-environment"],["read","rehashed-actual-wrong-cache"],["read","rehashed-actual-missing-cache"],["read","rehashed-initial-extra-environment"],["read","rehashed-update-extra-key"],["read","rehashed-update-wrong-cache"],["read","rehashed-cache-path"],["read","rehashed-cache-inode"],["read","rehashed-old-schema"],["read","rehashed-bool-version"],["read","rehashed-pid"],["read","rehashed-script"],["cache","wrong-mode"],["cache","missing-directory"],["cache","symbolic-directory"],["cache","noncanonical-output"],["cache","replaced-directory"]]

def configure_begin(f,name):
    cache=f.output/"torchinductor-cache"
    if name=="initial-extra-environment":f.environment["UNDECLARED"]="1"
    elif name=="initial-wrong-flags":f.flags["optimize"]=1
    elif name=="preexisting-cache":cache.mkdir(mode=0o700)
    elif name=="symlink-cache":
        target=f.root/"outside-cache";target.mkdir(mode=0o700);cache.symlink_to(target,target_is_directory=True)
    elif name=="unknown-after-import-environment":f.oracle_mutation=lambda:f.environment.update(UNDECLARED="1")
    elif name=="wrong-after-import-cache":f.oracle_mutation=lambda:f.environment.update(TORCHINDUCTOR_CACHE_DIR=str(f.root))
    elif name=="missing-after-import-cache":f.oracle_mutation=lambda:f.environment.pop("TORCHINDUCTOR_CACHE_DIR")
    elif name=="receipt-process-mismatch":f.receipt_mutation=lambda r:r["actual_process"].update(ppid=999)
    elif name=="false-original-provenance":f.reference_checks["controlled_predicate_0"]=False
    elif name=="extra-original-provenance":f.oracle_mutation=lambda:f.reference_checks.update(undeclared_predicate=True)
    else:raise AssertionError(name)

def mutate_binding(value,name,f):
    actual=value["actual_process"];updates=value["explicit_environment_updates"]
    if name=="rehashed-actual-extra-environment":actual["environment"]["UNDECLARED"]="1"
    elif name=="rehashed-actual-wrong-cache":actual["environment"]["TORCHINDUCTOR_CACHE_DIR"]=str(f.root)
    elif name=="rehashed-actual-missing-cache":del actual["environment"]["TORCHINDUCTOR_CACHE_DIR"]
    elif name=="rehashed-initial-extra-environment":value["initial_process"]["environment"]["UNDECLARED"]="1"
    elif name=="rehashed-update-extra-key":updates["UNDECLARED"]="1"
    elif name=="rehashed-update-wrong-cache":updates["TORCHINDUCTOR_CACHE_DIR"]=str(f.root)
    elif name=="rehashed-cache-path":value["torchinductor_cache_directory"]["path"]=str(f.root)
    elif name=="rehashed-cache-inode":value["torchinductor_cache_directory"]["inode"]+=1
    elif name=="rehashed-old-schema":value["schema"]="heptatorch.half-f64.isolated-private-reference-binding.v1"
    elif name=="rehashed-bool-version":value["derived_private_boundary_version"]=True
    elif name=="rehashed-pid":actual["pid"]+=1
    elif name=="rehashed-script":value["script"]["sha256"]="0"*64
    else:raise AssertionError(name)

def refuse(action,row,expected_type,fragment):
    try:action()
    except BaseException as error:
        need(type(error).__name__==expected_type and fragment in str(error),
             "specific boundary rejection, not an incidental failure: "+repr(error))
        row["complete_expected_refusal"]=error_record(error)
        frames=[];cursor=error.__traceback__
        while cursor is not None:
            frame=cursor.tb_frame
            if frame.f_code.co_name in ("begin","read","finish"):
                values={}
                for key in ("initial","actual","binding","updates","receipt"):
                    if key in frame.f_locals and isinstance(frame.f_locals[key],dict):
                        values[key]=copy.deepcopy(frame.f_locals[key])
                if isinstance(frame.f_locals.get("state"),dict) and "binding" in frame.f_locals["state"]:
                    values["state_binding"]=copy.deepcopy(frame.f_locals["state"]["binding"])
                frames.append(dict(function=frame.f_code.co_name,filename=frame.f_code.co_filename,
                                   line=cursor.tb_lineno,complete_original_records=values))
            cursor=cursor.tb_next
        row["complete_boundary_rejection_frames"]=frames
        return
    raise AssertionError("expected boundary rejection did not occur")

def run_controls(helper_raw,component,output_root):
    output=Path(output_root)
    need(output.is_absolute() and output.resolve(strict=True)==output and output.is_dir()
         and list(output.iterdir())==[],"fresh existing canonical controls output")
    need(type(helper_raw) is bytes and helper_raw==component["complete_after"].encode(),"whole candidate bytes")
    need(identity(component["complete_before"].encode())==ORIGINAL,"complete original helper identity")
    need(identity(helper_raw)=={k:component["after"][k] for k in ORIGINAL},"complete v2 helper identity")
    inverse=helper_raw
    for edit in reversed(component["literal_edits"]):
        at=edit["source_byte_offset"];new=edit["after"].encode();old=edit["before"].encode()
        need(inverse[at:at+len(new)]==new,"whole literal inverse at exact offset")
        inverse=inverse[:at]+old+inverse[at+len(new):]
    need(inverse==component["complete_before"].encode(),"entire original helper restored")
    before=ast.parse(inverse);after=ast.parse(helper_raw)
    def finish(tree):return next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=="finish")
    need(ast.dump(finish(before),include_attributes=False)==ast.dump(finish(after),include_attributes=False),
         "whole original finish AST unchanged")
    report=dict(schema="heptatorch.private-reference.explicit-cache.source-controls.v2",status="ENTERED",
        actual_CPython=True,actual_Torch=False,actual_native=False,actual_process_started=False,
        controlled_process_fixtures=True,real_file_IO=True,numeric_qualification=False,
        original_helper_identity=ORIGINAL,candidate_helper_identity=identity(helper_raw),
        whole_original_inverse=True,whole_original_finish_unchanged=True,cases=[],case_files=[],retention_errors=[])
    failures=[];success_caches=[]
    try:
        for ordinal,(phase,name) in enumerate(CASES):
            row=dict(ordinal=ordinal,phase=phase,name=name,passed=False,actual_Torch=False,
                     actual_native=False,controlled_process_fixture=True,real_file_IO=True)
            report["cases"].append(row);f=None
            try:
                f=Fixture(output/("%02d-%s"%(ordinal,name)),helper_raw)
                if phase=="begin":
                    configure_begin(f,name)
                    if name in ("preexisting-cache","symlink-cache"):
                        expected_type,fragment="FileExistsError","torchinductor-cache"
                    elif name.startswith("initial-"):
                        expected_type,fragment="ValueError","exact original isolated child environment and flags"
                    elif name in ("false-original-provenance","extra-original-provenance"):
                        expected_type,fragment="ValueError","all original fixed eleven Torch predicates"
                    else:expected_type,fragment="ValueError","complete process identity and only explicit environment updates"
                    refuse(f.begin,row,expected_type,fragment)
                else:
                    state=f.begin()
                    need(state["binding"]["initial_process"]["environment"]==BASE_ENVIRONMENT,"unchanged three initial keys")
                    updates=dict(FOUR_UPDATES,TORCHINDUCTOR_CACHE_DIR=str(f.output/"torchinductor-cache"))
                    need(f.environment==dict(BASE_ENVIRONMENT,**updates),"complete five explicit updates")
                    need(state["binding"]["explicit_environment_updates"]==updates,"whole updates bound")
                    f.module.finish(state);baseline=f.read()
                    need(baseline["status"]=="PASS" and baseline["derived_private_boundary_version"]==2
                         and baseline["explicit_environment_updates"]==updates,"complete baseline begin/finish/read")
                    row["complete_baseline_binding"]=copy.deepcopy(state["binding"])
                    row["complete_baseline_readback"]=baseline
                    if phase=="positive":
                        success_caches.append(updates["TORCHINDUCTOR_CACHE_DIR"])
                        row["classification"]="CONTROLLED_PROCESS_REAL_FILE_IO_SUCCESS"
                    elif phase=="finish":
                        if name=="unknown-environment":f.environment["UNDECLARED"]="1"
                        elif name=="different-cache":f.environment["TORCHINDUCTOR_CACHE_DIR"]=str(f.root)
                        elif name=="changed-argv":f.argv.append("undeclared")
                        else:raise AssertionError(name)
                        refuse(lambda:f.module.finish(state),row,"ValueError",
                               "complete private child state unchanged through numerical work")
                    elif phase=="read":
                        path,value=f.binding();row["whole_binding_before"]=dict(identity=identity(path.read_bytes()),value=copy.deepcopy(value))
                        mutate_binding(value,name,f);new=saved(path,value)
                        need(json.loads(path.read_bytes())==value,"complete freshly encoded mutated binding")
                        row["whole_rehashed_binding_after"]=dict(identity=identity(path.read_bytes()),value=value)
                        need(row["whole_binding_before"]["identity"]!=row["whole_rehashed_binding_after"]["identity"],
                             "different complete hash after semantic mutation")
                        fragment=("same complete interpreter/script/custody bytes and physical identities"
                                  if name=="rehashed-script" else "whole independently supervised isolated private process")
                        refuse(f.read,row,"ValueError",fragment)
                    elif phase=="cache":
                        cache=f.output/"torchinductor-cache";action=f.read
                        if name=="wrong-mode":
                            cache.chmod(0o755);expected_type,fragment="ValueError","same canonical owned0700 private Torch cache directory"
                        elif name=="missing-directory":
                            cache.rmdir();expected_type,fragment="FileNotFoundError","torchinductor-cache"
                        elif name=="symbolic-directory":
                            cache.rmdir();target=f.root/"outside-cache";target.mkdir(mode=0o700)
                            cache.symlink_to(target,target_is_directory=True)
                            expected_type,fragment="ValueError","same canonical owned0700 private Torch cache directory"
                        elif name=="noncanonical-output":
                            other=f.output/".."/f.output.name
                            action=lambda:f.module.read(f.env,other,f.root,f.process(),f.argv,600)
                            expected_type,fragment="ValueError","canonical existing private output for explicit Torch cache"
                        elif name=="replaced-directory":
                            cache.rename(f.root/"original-cache-retained");cache.mkdir(mode=0o700)
                            expected_type,fragment="ValueError","whole independently supervised isolated private process"
                        else:raise AssertionError(name)
                        refuse(action,row,expected_type,fragment)
                    else:raise AssertionError(phase)
                if phase!="positive":row["classification"]="CONTROLLED_PROCESS_REAL_FILE_IO_REFUSAL"
                row["passed"]=True
            except BaseException as error:
                row["complete_unexpected_error"]=error_record(error);failures.append(error)
            finally:
                if f is not None:
                    row["complete_controlled_environment_after"]=dict(f.environment)
                    row["complete_controlled_calls"]=copy.deepcopy(f.calls)
                    row["complete_actual_file_reads"]=copy.deepcopy(f.inputs.reads)
                case_path=output/("%02d-%s"%(ordinal,name))/"complete-case-result.json"
                try:report["case_files"].append(saved(case_path,row))
                except BaseException as error:
                    report["retention_errors"].append(error_record(error));failures.append(error)
        need(len(report["cases"])==32 and len(success_caches)==len(set(success_caches))==2,
             "exact32 population and two distinct canonical private caches")
        for row,pin in zip(report["cases"],report["case_files"],strict=True):
            raw=Path(pin["path"]).read_bytes()
            need(identity(raw)=={k:pin[k] for k in ORIGINAL} and json.loads(raw)==row,
                 "whole per-case raw result and physical saved return")
        report["successful_cases"]=sum(row["passed"] is True for row in report["cases"])
        report["expected_refusals"]=sum("complete_expected_refusal" in row for row in report["cases"])
        report["case_count"]=32;report["positive_cases"]=2;report["complete_success_cache_paths"]=success_caches
        if failures:raise failures[0]
        need(report["successful_cases"]==32 and report["expected_refusals"]==30,"all32 actual SOURCE results")
        report["status"]="PASS32_CONTROLLED_PROCESS_REAL_FILE_IO_SOURCE_ONLY"
    except BaseException as error:
        report["status"]="FAIL_PRIVATE_BOUNDARY_SOURCE_CONTROLS";report["complete_primary"]=error_record(error)
        raise
    finally:
        saved(output/"report.json",report)
    return report

