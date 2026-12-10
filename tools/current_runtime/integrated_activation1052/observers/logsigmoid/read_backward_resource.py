#!/usr/bin/env python3
"""Replay the actual LogSigmoid backward function against its sealed reference bytes.

No tensor math is performed. Saved reference handles validate every original
fixture argument and observation in order. The original backward_resource code
object, all native commands and all fourteen numerical/transaction predicates
remain unchanged. OS limit observations are replayed from the sealed producer;
the reader forbids actual prlimit/setrlimit, /proc reads, Torch and child jobs.
"""
import argparse
import ast
import copy
import hashlib
import importlib.util
import itertools
import json
import marshal
from pathlib import Path
import re
import struct
import sys
from types import CodeType, SimpleNamespace

ADMISSION = Path(__file__).resolve().parent
INTEGRATION = ADMISSION.parents[1]
HERE = ADMISSION.parents[2] / 'logsigmoid_f32'
ROOT = HERE.parents[2]
LIBRARY="c24828eb3451787b880a7fc5ecc9808b0b42e718cc7e0e6fed0556f26cd90433"
PHYSICAL="c156000a78316d5c2ad6443e78e8c91f93b4d55d88ecb77078e99d32ab105c27"
REGISTRY={'tools/current_runtime/integrated_activation1052/observers/logsigmoid/qualify_backward_resource.py': {'operator': 'logsigmoid', 'qualifier': '0164611607223c592b831b285c2283f64a8f60f90b23b605185ef36758eb7f99', 'main': '226cfa8e6c52ca6340c1958348400da82d350b073695b4dd8262aaaae4b1c9ac'}}
REFERENCE_FILES={
 "first-root-reference.bin","first-root-reference.json","first-retained-reference.json",
 "second-root-reference.bin","second-root-reference.json","second-retained-reference.json",
 "limits-before.txt","limits-restricted.txt","limits-after.txt","status-before.txt"
}

def need(value,message):
    if not value:raise AssertionError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def load(path,name,expected,read=None):
    raw=(read(path,expected) if read else path.read_bytes())
    need(sha(raw)==expected,"complete pinned saved-reference helper")
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);sys.modules[spec.name]=module
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    return module

def forbid_os(event,args):
    if event in ("resource.prlimit","resource.setrlimit"):
        raise RuntimeError("saved-reference replay never changes or queries live limits")
    if event=="open" and args and isinstance(args[0],(str,bytes)):
        spelling=args[0].decode() if isinstance(args[0],bytes) else args[0]
        if spelling=="/proc" or spelling.startswith("/proc/"):
            raise RuntimeError("saved-reference replay never reads a live process")

def source_proof(raw,role,pins):
    need(role in REGISTRY and REGISTRY[role]==pins and sha(raw)==pins["qualifier"],
         "entire actual LogSigmoid backward resource producer frozen before execution")
    tree=ast.parse(raw)
    functions=[node for node in tree.body if isinstance(node,ast.FunctionDef)
               and node.name=="backward_resource"]
    need(len(functions)==1,"one complete actual backward function")
    backward=functions[0]
    count=sum(isinstance(node,ast.Call) and isinstance(node.func,ast.Attribute)
              and node.func.attr=="need" for node in ast.walk(backward))
    need(count==14,"all fourteen original numerical and transactional predicates")
    need(sum(isinstance(node,ast.Constant) and type(node.value) is int and node.value==65550
             for node in ast.walk(backward))==2,
         "both actual target and pressure commands use the LogSigmoid selector")
    main_values=[ast.literal_eval(node.value) for node in tree.body
        if isinstance(node,ast.Assign) and len(node.targets)==1
        and isinstance(node.targets[0],ast.Name) and node.targets[0].id=="MAIN"]
    need(main_values==[pins["main"]],"one complete main source identity in the actual producer")
    body=ast.get_source_segment(raw.decode(),backward).encode()
    return dict(actual_producer_source_frozen=True,original_backward_need_predicates=count,
        observed_backward_body_sha256=sha(body),actual_observed_qualifier_sha256=pins["qualifier"],
        source_rewritten_for_replay=False)

def check_snapshot(value,shape):
    keys={"shape","strides","numel","storage_offset","storage_bytes","version",
          "requires_grad","physical_hex","logical_hex"}
    need(type(value) is dict and set(value)==keys,"complete saved reference Tensor snapshot")
    need(value["shape"]==shape and len(value["strides"])==len(shape)
         and all(type(n) is int and n>=0 for n in value["strides"]),
         "original saved gradient shape and nonnegative strides")
    count=1
    for extent in shape:count*=extent
    need(type(value["numel"]) is int and value["numel"]==count
         and type(value["storage_offset"]) is int and value["storage_offset"]>=0
         and value["storage_offset"]%4==0
         and type(value["storage_bytes"]) is int and value["storage_bytes"]>=0
         and value["storage_bytes"]%4==0
         and type(value["version"]) is int and value["version"]>=0
         and type(value["requires_grad"]) is int and value["requires_grad"]==0,
         "complete saved first-order gradient scalar metadata")
    physical=bytes.fromhex(value["physical_hex"]);logical=bytes.fromhex(value["logical_hex"])
    need(len(physical)==value["storage_bytes"] and len(logical)==count*4,
         "entire saved physical and logical F32 byte extents")
    positions=[value["storage_offset"]+4*sum(i*s for i,s in zip(indices,value["strides"]))
               for indices in itertools.product(*(range(n) for n in shape))]
    need(all(0<=position and position+4<=len(physical) for position in positions),
         "every saved logical element lies inside the complete physical Storage")
    need(b"".join(physical[position:position+4] for position in positions)==logical,
         "complete saved logical bytes reconstructed from physical bytes and geometry")
    return logical

class Gradient:
    def __init__(self,fixture,role,epoch):
        self.fixture=fixture;self.role=role;self.epoch=epoch

class SavedTensor:
    def __init__(self,fixture,role):
        self.fixture=fixture;self.role=role
    def requires_grad_(self):
        need(self.role=="root","only the original root requires gradient")
        self.fixture.event(["requires_grad","root"])
        return self
    def retain_grad(self):
        need(self.role=="view","only the original overlapping view retains gradient")
        self.fixture.event(["retain_grad","view"])
    @property
    def grad(self):
        need(self.role in ("root","view") and self.fixture.epoch in (1,2),
             "saved gradient observed only after an original backward")
        self.fixture.event(["grad",self.role,self.fixture.epoch])
        return Gradient(self.fixture,self.role,self.fixture.epoch)
    def backward(self,seed,*,retain_graph):
        f=self.fixture
        need(self.role=="output" and seed is f.nodes.get("seed") and retain_graph is True,
             "original saved reference backward seed identity and retain_graph")
        need(f.epoch in (0,1),"exactly two original actual reference backwards")
        expected="backward-resource-create" if f.epoch==0 else "backward-resource-recovery"
        need(f.native.phase==expected,"reference backward remains at the original native phase")
        f.epoch+=1;f.event(["backward","seed",True,f.epoch])

class SavedProcPath:
    def __init__(self,fixture,kind):
        self.fixture=fixture;self.kind=kind;self.used=False
    def read_bytes(self):
        need(not self.used,"one original read from each saved process path occurrence")
        self.used=True;f=self.fixture
        if self.kind=="status":
            f.event(["proc","status-before.txt"]);name="status-before.txt"
        else:
            name={"initial":"limits-before.txt","restricted":"limits-restricted.txt",
                  "restored":"limits-after.txt"}[f.limit_state]
            f.event(["proc",name])
        f.consumed.add(name);return f.files[name]

class SavedLimits:
    RLIMIT_AS=9
    def __init__(self,fixture):self.fixture=fixture
    def prlimit(self,pid,resource_id,*limits):
        f=self.fixture
        need(type(pid) is int and pid==f.native.pid and resource_id==self.RLIMIT_AS,
             "original recorded native PID and address-space limit role")
        if not limits:
            f.event(["prlimit","read"]);return f.before_limit
        need(len(limits)==1 and type(limits[0]) is tuple,
             "one complete original native limit tuple")
        if f.limit_state=="initial":
            need(limits[0]==f.restricted_limit,"exact original recorded restriction")
            f.event(["prlimit","restrict"]);f.limit_state="restricted"
        else:
            need(f.limit_state=="restricted" and limits[0]==f.before_limit,
                 "exact original recorded limit restoration")
            f.event(["prlimit","restore"]);f.limit_state="restored"
        return None

class SavedReference:
    def __init__(self,operator,files,native,physical,strict):
        need(operator=="logsigmoid" and set(files)==REFERENCE_FILES,
             "both complete saved reference epochs and all original OS observations")
        self.operator=operator;self.files=files;self.native=native;self.strict=strict
        self.nodes={};self.epoch=0;self.trace=[];self.consumed=set();self.limit_state="initial"
        self.snapshots={}
        for prefix in ("first","second"):
            root=json.loads(files[prefix+"-root-reference.json"])
            retained=json.loads(files[prefix+"-retained-reference.json"])
            root_logical=check_snapshot(root,[256]);check_snapshot(retained,[256,256])
            need(root["strides"]==[1] and root["storage_offset"]==0 and root["storage_bytes"]==1024
                 and files[prefix+"-root-reference.bin"]==root_logical,
                 "complete saved root raw file equals its actual Tensor snapshot")
            self.snapshots[(prefix,"root")]=root;self.snapshots[(prefix,"view")]=retained
        self.before_limit=physical.limits(files["limits-before.txt"])
        self.restricted_limit=physical.limits(files["limits-restricted.txt"])
        need(files["limits-before.txt"]==files["limits-after.txt"]
             and self.restricted_limit[1]==self.before_limit[1],
             "complete saved original limits restored and hard limit retained")
        status=files["status-before.txt"].decode("ascii")
        pids=re.findall(r"^Pid:\s+(\d+)\s*$",status,re.M)
        vms=re.findall(r"^VmSize:\s+(\d+)\s+kB\s*$",status,re.M)
        need(len(pids)==len(vms)==1 and int(pids[0])==native.pid,
             "saved original native PID and complete VmSize observation")
        self.vm=int(vms[0])*1024
        need(self.vm+65536==self.restricted_limit[0],"saved original native pressure threshold")
        self.expected=[
            ["tensor","root"],["requires_grad","root"],["as_strided","root",[256,256],[0,1],0],
            ["retain_grad","view"],["tensor","seed_root"],["as_strided","seed_root",[256,256],[1,256],0],
            ["operator",operator],["backward","seed",True,1],
            ["grad","root",1],["logical_raw","root",1],["grad","root",1],["snapshot","root",1],
            ["grad","view",1],["snapshot","view",1],
            ["proc","limits-before.txt"],["proc","status-before.txt"],["prlimit","read"],["vm_size"],
            ["prlimit","restrict"],["proc","limits-restricted.txt"],["prlimit","restore"],
            ["proc","limits-after.txt"],["backward","seed",True,2],
            ["grad","root",2],["logical_raw","root",2],["grad","root",2],["snapshot","root",2],
            ["grad","root",2],["logical_raw","root",2],["grad","view",2],["snapshot","view",2]]
        self.nn=SimpleNamespace(functional=SimpleNamespace(logsigmoid=self.logsigmoid))
        self.resource=SavedLimits(self)
    def event(self,event):
        index=len(self.trace)
        need(index<len(self.expected) and event==self.expected[index],
             "each original saved-reference/OS observation occurs exactly once in complete source order")
        self.trace.append(event)
    def tensor(self,torch,raw):
        need(torch is self,"only this explicit saved-reference fixture object")
        role="root" if not self.nodes else "seed_root"
        wanted=struct.pack("<f",0.0)*256 if role=="root" else struct.pack("<f",1.0)*65536
        need(role not in self.nodes and type(raw) is bytes and raw==wanted,
             "complete original zero root or all-one seed F32 fixture bytes")
        self.event(["tensor",role]);node=SavedTensor(self,role);self.nodes[role]=node;return node
    def as_strided(self,node,shape,strides,offset):
        need(isinstance(node,SavedTensor) and node.fixture is self
             and node.role in ("root","seed_root") and self.nodes.get(node.role) is node,
             "saved fixture as_strided input identity")
        wanted=(0,1) if node.role=="root" else (1,256)
        need(tuple(shape)==(256,256) and tuple(strides)==wanted and type(offset) is int and offset==0,
             "complete original overlapping input and noncontiguous seed geometry")
        self.event(["as_strided",node.role,list(shape),list(strides),offset])
        role="view" if node.role=="root" else "seed"
        need(role not in self.nodes,"one original view for each saved fixture")
        result=SavedTensor(self,role);self.nodes[role]=result;return result
    def output(self,operator,value):
        need(operator==self.operator and value is self.nodes.get("view") and "output" not in self.nodes,
             "same saved-reference operator and original retained view")
        self.event(["operator",operator]);node=SavedTensor(self,"output");self.nodes["output"]=node;return node
    def logsigmoid(self,value):
        return self.output("logsigmoid",value)
    def reference(self,value,method):
        need(isinstance(value,Gradient) and value.fixture is self and value.epoch==self.epoch
             and value.role in ("root","view"),"only the current actual saved gradient epoch")
        self.event([method,value.role,value.epoch])
        prefix="first" if value.epoch==1 else "second"
        if method=="logical_raw":
            need(value.role=="root","the original function observes logical root bytes only")
            name=prefix+"-root-reference.bin";self.consumed.add(name);return self.files[name]
        name=prefix+("-root-reference.json" if value.role=="root" else "-retained-reference.json")
        self.consumed.add(name);return copy.deepcopy(self.snapshots[(prefix,value.role)])
    def logical_raw(self,value):return self.reference(value,"logical_raw")
    def snapshot(self,value):return self.reference(value,"snapshot")
    def vm_size(self,pid):
        need(type(pid) is int and pid==self.native.pid,"saved original native VmSize PID")
        self.event(["vm_size"]);self.consumed.add("status-before.txt");return self.vm
    def path(self,spelling):
        need(type(spelling) is str and spelling in ("/proc/%d/limits"%self.native.pid,
             "/proc/%d/status"%self.native.pid),"only the two original sealed process observation paths")
        return SavedProcPath(self,"status" if spelling.endswith("/status") else "limits")
    def phase(self):
        phase=self.native.phase
        if phase in ("backward-resource-pressure","backward-resource-transaction-refusal"):
            need(self.limit_state=="restricted" and self.epoch==1,
                 "original pressure and refusal frames occur inside the captured restricted-limit interval")
        elif phase in ("backward-resource-check-rollback","backward-resource-recovery","backward-resource-release"):
            need(self.limit_state=="restored","rollback/recovery/release occur after original limit restoration")
        else:need(phase=="backward-resource-create","only original resource native phases")
    def finish(self):
        need(self.trace==self.expected and self.consumed==REFERENCE_FILES
             and self.epoch==2 and self.limit_state=="restored",
             "all and only original saved reference observations, complete files, and two epochs consumed")
        return dict(saved_reference_only=True,reference_events=len(self.trace),
                    complete_reference_files=len(self.consumed),observation_trace=self.trace,
                    no_tensor_math_performed=True,no_actual_process_limits_accessed=True)
    def __getattr__(self,name):
        if name in ("need","check_tensor","dump","release","sha"):
            return getattr(self.strict,name)
        raise AttributeError("unsupported saved-reference helper: "+name)

def stable_code_bytes(code):
    """Canonical complete immutable code semantics, independent of refcounts."""
    def constant(value):
        if value is None:return ["none"]
        if value is Ellipsis:return ["ellipsis"]
        if type(value) is bool:return ["bool",value]
        if type(value) is int:return ["int",str(value)]
        if type(value) is str:return ["str",value]
        if type(value) is bytes:return ["bytes",value.hex()]
        if type(value) is float:return ["float64-bits",struct.pack(">d",value).hex()]
        if type(value) is complex:
            return ["complex128-bits",struct.pack(">dd",value.real,value.imag).hex()]
        if type(value) is tuple:return ["tuple",[constant(item) for item in value]]
        if type(value) is frozenset:
            members=[constant(item) for item in value]
            members.sort(key=lambda item:json.dumps(item,sort_keys=True,separators=(",",":")))
            return ["frozenset",members]
        if isinstance(value,CodeType):return ["code",fields(value)]
        raise ValueError("unsupported complete code constant type: "+type(value).__name__)
    def fields(value):
        need(isinstance(value,CodeType),"immutable original Python code object")
        result={name:getattr(value,name) for name in
            ("co_argcount","co_posonlyargcount","co_kwonlyargcount","co_nlocals","co_stacksize",
             "co_flags","co_name","co_qualname","co_filename","co_firstlineno")}
        for name in ("co_names","co_varnames","co_freevars","co_cellvars"):
            result[name]=list(getattr(value,name))
        for name in ("co_code","co_exceptiontable","co_linetable"):
            result[name]=getattr(value,name).hex()
        result["co_consts"]=[constant(item) for item in value.co_consts]
        result["co_lines"]=list(value.co_lines())
        result["co_positions"]=list(value.co_positions())
        return result
    return json.dumps(fields(code),sort_keys=True,separators=(",",":"),ensure_ascii=True,
                      allow_nan=False).encode()


def replay_original(record,library,physical,pins,proof):
    lib=record["lib"];target=record["target"];qualifier=record["qualifier"]
    process=record["processes"][0]
    source=lib.read(record["qualifier_path"],pins["qualifier"])
    process_contract=physical.source_process_contract(source)
    need(all(process[key]==value for key,value in process_contract.items()),
         "original source-bound complete native process role")
    files={name:lib.read(target/name) for name in REFERENCE_FILES}
    native=library.session(record,0)
    fixture=SavedReference(pins["operator"],files,native,physical,record["strict"])
    generated=record["output"]/"regenerated-original-observations";generated.mkdir()
    state=dict(record["state"]);state["strict"]=fixture
    original_path,original_resource=qualifier.Path,qualifier.resource
    original_exchange=native.exchange
    original_function=qualifier.backward_resource
    original_code=original_function.__code__
    code_before=stable_code_bytes(original_code)
    frames=[]
    def exchange(request):
        fixture.phase()
        response=original_exchange(request)
        status,records=record["ctx"]["wire"].parse(response)
        frames.append(dict(frame=native.frames,phase=native.phase,status=status,records=records,
                           request_sha256=sha(request)))
        return response
    try:
        qualifier.Path=fixture.path;qualifier.resource=fixture.resource;native.exchange=exchange
        result=qualifier.backward_resource(state,fixture,native,generated)
    finally:
        qualifier.Path=original_path;qualifier.resource=original_resource;native.exchange=original_exchange
    need(qualifier.backward_resource is original_function
         and original_function.__code__ is original_code
         and stable_code_bytes(original_code)==code_before,
         "same original function/code identities and every immutable semantic code field unchanged")
    references=fixture.finish()
    need(json.loads(json.dumps(result,sort_keys=True))==record["report"]["resource"],
         "all original fourteen numerical/transaction predicates yield the exact original complete result")
    need({p.name for p in generated.iterdir() if p.is_file()}==REFERENCE_FILES
         and all(p.is_file() and not p.is_symlink() for p in generated.iterdir()),
         "exact regenerated original observation file census")
    for name in sorted(REFERENCE_FILES):
        need((generated/name).read_bytes()==files[name],
             "complete regenerated original saved observation bytes: "+name)
    physical_proof=physical.inspect_trace(record["report"]["resource"],frames,process,
        files["limits-before.txt"],files["limits-restricted.txt"],files["limits-after.txt"],
        files["status-before.txt"])
    need(native.refusals==2,"both and only original resource refusal frames")
    physical_proof["resource_numerical_predicates_replayed"]=True
    physical_proof["unchanged_original_function_code_sha256"]=sha(code_before)
    physical_proof["code_identity_encoding"]="complete-tagged-immutable-fields-and-positions-v1"
    physical_proof["original_function_object_identity_preserved"]=True
    physical_proof["original_code_object_identity_preserved"]=True
    physical_proof["reference_observations"]=references
    physical_proof["actual_complete_source_binding"]=proof
    library.close_session(record,native,details=physical_proof)
    return references

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("directory","spec","outer-terminal-status","outer-stdout","outer-stderr","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    for name in ("expected-seal-sha256","expected-reader-sha256","expected-outer-run-id",
                 "expected-outer-terminal-sha256","expected-outer-stdout-sha256","expected-outer-stderr-sha256"):
        parser.add_argument("--"+name,required=True)
    args=parser.parse_args()
    need(sha(Path(__file__).read_bytes())==args.expected_reader_sha256,"complete observed resource reader")
    guard_path = INTEGRATION / "derive_components.py"
    guard_source = guard_path.read_bytes()
    need(sha(guard_source) == '95da753147fd5a6c3eb764444803d6ae26fb132e7c068aa28c320fb08b301a3e', "complete observer derivation source")
    guard_spec = importlib.util.spec_from_file_location("combined_logsigmoid_read_backward_resource_guard", guard_path)
    guard_module = importlib.util.module_from_spec(guard_spec)
    sys.modules[guard_spec.name] = guard_module
    exec(compile(guard_source, str(guard_path), "exec", dont_inherit=True, optimize=0), guard_module.__dict__)
    guard_module.verify_generated(Path(__file__).resolve(), "logsigmoid", 'read_backward_resource',
                                  '73e92e9775440b9479da80a5f5fb335ab9606c4682f7b246eca60a506d68cf9e')
    initial=json.loads(args.spec.read_bytes());role=initial["qualifier"]["path"]
    need(role in REGISTRY,"explicit supported observed resource qualifier")
    pins=REGISTRY[role]
    need(initial["qualifier"]["sha256"]==pins["qualifier"],"frozen observed qualifier source digest")
    main_roles=[row for row in initial["preload_sources"] if row["path"].endswith("/qualify_main.py")]
    need(len(main_roles)==1 and main_roles[0]["sha256"]==pins["main"],
         "one exact prebound original main observer")
    library=load(ROOT/"tools/current_runtime/activation_matrix_execution/resource_record_local.py",
                 "logsigmoid_backward_resource_envelope",LIBRARY)
    record=library.open_record(args,Path(__file__).resolve(),args.expected_reader_sha256,
                               main_roles[0],expected_library_sha256=LIBRARY)
    try:
        sys.addaudithook(forbid_os)
        need(record["spec"]["kind"]=="backward-resource" and len(record["processes"])==1,
             "one original complete observed backward resource process")
        lib=record["lib"]
        need(record["qualifier_path"]==ADMISSION/"qualify_backward_resource.py",
             "exact bounded LogSigmoid backward producer")
        proof=source_proof(lib.read(record["qualifier_path"],pins["qualifier"]),role,pins)
        physical=load(ROOT/"tools/current_runtime/activation_matrix_execution/read_backward_resource.py",
                      "logsigmoid_backward_original_physical_predicates",PHYSICAL,lib.read)
        references=replay_original(record,library,physical,pins,proof)
        library.finish_record(record,dict(saved_reference_only=True,
            all_original_numerical_predicates_replayed=True,cases=1,
            original_backward_predicates_replayed=14,
            original_observed_function_code_executed_unchanged=True,
            all_reference_observations_verified=references,
            actual_complete_source_binding=proof,original_resource_numeric_result_reclassified=False))
    except BaseException:
        library.failure(record);raise

if __name__=="__main__":main()
