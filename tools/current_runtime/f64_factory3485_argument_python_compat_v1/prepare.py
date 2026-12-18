"""Prepare an explicit Python-version-only derivative of the complete argument source package.

This program executes neither the original source gate nor its semantic controls.
Those remain mandatory separate CLI processes in the target interpreter.
"""
import argparse
import ast
import copy
import hashlib
import json
from pathlib import Path
import stat
import sys
import traceback

HERE=Path(__file__).resolve().parent
MANIFEST_SHA="268f2ba7bd47a777c7728fb3479f5d2ac3f927f3915be54d565091a4444c8e69"
OLD=b"sys.version_info[:2]==(3,12)"
NEW=b"sys.version_info[:2] in ((3,12),(3,14))"
SCHEMA="heptatorch.argument-python-compatibility.v1"
STATUS="PASS_COMPLETE_ARGUMENT_VERSION_SOURCE_DERIVATION_ONLY"
OWN={"prepare.py","original-inputs.json"}
FIELDS=("st_dev","st_ino","st_size","st_mode","st_nlink","st_mtime_ns","st_ctime_ns")

def need(value,message):
    if not value:raise AssertionError(message)

def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def encoded(value):
    return (json.dumps(value,sort_keys=True,indent=2)+"\n").encode()

def same(a,b):
    return json.dumps(a,sort_keys=True,separators=(",",":"))==json.dumps(b,sort_keys=True,separators=(",",":"))

def read(path,want=None):
    path=Path(path)
    need(path.is_absolute() and path.resolve(strict=True)==path,"canonical complete input")
    before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink==1 and stat.S_IMODE(before.st_mode)==0o644,"single regular mode644 input")
    raw=path.read_bytes();after=path.lstat()
    need(all(getattr(before,n)==getattr(after,n) for n in FIELDS),"stable complete input read")
    current=pin(raw)
    if want is not None:
        need(set(want).issubset({"bytes","sha256","mode"}) and type(want["bytes"]) is int,"exact input pin fields")
        need(current=={n:want[n] for n in ("bytes","sha256")} and want.get("mode",0o644)==0o644,"whole immutable original bytes and mode")
    return raw,dict(path=str(path),**current,mode=0o644,physical={n:getattr(after,n) for n in FIELDS})

def write(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as f:f.write(raw)
    path.chmod(0o644)
    got,row=read(path,pin(raw))
    need(got==raw,"whole create-only output readback")
    return row

def source_paths():
    return [HERE/n for n in sorted(OWN|{"inputs.json"})]

def bootstrap(expected_lock):
    raw,lockrow=read(HERE/"inputs.json")
    need(type(expected_lock) is str and len(expected_lock)==64 and pin(raw)["sha256"]==expected_lock,"complete caller-fixed compatibility lock")
    lock=json.loads(raw)
    need(set(lock)=={"schema","files"} and lock["schema"]==SCHEMA+".inputs" and set(lock["files"])==OWN,"entire compatibility producer closure")
    rows={"inputs.json":lockrow}
    for name,identity in lock["files"].items():rows[name]=read(HERE/name,identity)[1]
    raw,_=read(HERE/"original-inputs.json")
    need(pin(raw)["sha256"]==MANIFEST_SHA,"whole original thirteen-input manifest")
    basis=json.loads(raw)
    need(basis["schema"]=="heptatorch.argument-source-python-compatibility-originals.v1" and len(basis["producer"])==12,"complete twelve original producer inputs")
    need(basis["allowed_interpreters"]==[[3,12],[3,14]] and basis["source_gates_must_be_executed_separately"] is True,"explicit additional interpreter and pending actual gates")
    return basis,rows

def functions(raw):
    text=raw.decode();tree=ast.parse(text)
    result={}
    for node in tree.body:
        if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)):
            need(node.name not in result,"unique complete function name")
            result[node.name]=ast.get_source_segment(text,node).encode()
    return result

def derive(raw,want,changed_function):
    need(pin(raw)=={n:want[n] for n in ("bytes","sha256")},"entire fixed original source")
    need(raw.count(OLD)==1 and NEW not in raw,"one original version predicate")
    position=raw.index(OLD);derived=raw[:position]+NEW+raw[position+len(OLD):]
    restored=derived[:position]+OLD+derived[position+len(NEW):]
    need(restored==raw and derived.count(NEW)==1,"whole version-only source inverse")
    before,after=functions(raw),functions(derived)
    need(list(before)==list(after) and [n for n in before if before[n]!=after[n]]==[changed_function],"only the declared entry function changes")
    old_test=ast.dump(ast.parse(OLD.decode(),mode="eval").body,include_attributes=False)
    replacement=ast.parse(NEW.decode(),mode="eval").body
    class VersionOnly(ast.NodeTransformer):
        count=0
        def visit_Compare(self,node):
            if ast.dump(node,include_attributes=False)==old_test:
                self.count+=1
                return copy.deepcopy(replacement)
            return self.generic_visit(node)
    visitor=VersionOnly();tree=visitor.visit(ast.parse(raw.decode()))
    need(visitor.count==1 and ast.dump(tree,include_attributes=False)==ast.dump(ast.parse(derived.decode()),include_attributes=False),"entire AST changes only the explicit version list")
    return derived,dict(original=pin(raw),derived=pin(derived),offset=position,
        old_text=OLD.decode(),new_text=NEW.decode(),changed_function=changed_function,
        whole_forward_inverse=True,whole_AST_version_predicate_only=True,
        unchanged_complete_functions=[dict(name=n,**pin(b)) for n,b in before.items() if n!=changed_function])

def original_inputs(args,basis):
    rows={};payload={}
    for name,want in sorted(basis["producer"].items()):
        need(Path(name).name==name and name not in (".",".."),"direct original package filename")
        payload["producer/"+name],rows["producer/"+name]=read(args.original_package/name,want)
    payload["tests/controls.py"],rows["tests/controls.py"]=read(args.original_controls,basis["controls"])
    need(len(payload)==13 and len({(v["physical"]["st_dev"],v["physical"]["st_ino"]) for v in rows.values()})==13,"thirteen distinct complete original physical inputs")
    return payload,rows

def expected_payload(payload,basis):
    derived=dict(payload)
    derived["producer/source.py"],source_proof=derive(payload["producer/source.py"],basis["producer"]["source.py"],"main")
    derived["tests/controls.py"],control_proof=derive(payload["tests/controls.py"],basis["controls"],"run")
    need([n for n in payload if payload[n]!=derived[n]]==["producer/source.py","tests/controls.py"],"only two explicit interpreter predicates change")
    return derived,dict(source=source_proof,controls=control_proof)

def report_body(args,own,before,after,payload,derived,proof):
    originals={n:read(args.output/"original"/n,pin(b))[1] for n,b in payload.items()}
    outputs={n:read(args.output/"derived"/n,pin(b))[1] for n,b in derived.items()}
    expected={"original/"+n for n in payload}|{"derived/"+n for n in derived}
    population={str(p.relative_to(args.output)) for p in args.output.rglob("*") if p.is_file()}
    need(population in (expected,expected|{"report.json"}),"complete immutable copy population")
    need(all(not p.is_symlink() for p in args.output.rglob("*")),"no output symlinks")
    need(same(before,after),"all original complete bytes and physical identities unchanged")
    return dict(schema=SCHEMA,status=STATUS,original_manifest_sha256=MANIFEST_SHA,
        complete_original_producer_files=12,complete_original_control_files=1,
        source_code_changes=1,control_code_changes=1,derivations=proof,
        source_inputs=own,inputs_before=before,inputs_after=after,
        complete_original_copies=originals,complete_derived_copies=outputs,
        allowed_versions=[[3,12],[3,14]],actual_prepare_interpreter=dict(path=sys.executable,version=sys.version),
        source_cli=str(args.output/"derived/producer/source.py"),
        controls_cli=str(args.output/"derived/tests/controls.py"),
        actual_source_cli_executed=False,actual_semantic_controls_executed=False,
        target_python314_complete_source_qualified=False,cold_qualified=False,
        HIA_executed=False,Torch_executed=False,all_original_inputs_unchanged=True)

def prepare(args):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"asserted isolated compatibility preparer")
    need(sys.implementation.name=="cpython" and sys.version_info[:2] in ((3,12),(3,14)),"explicit preparer interpreter")
    basis,own=bootstrap(args.expected_lock_sha256)
    payload,before=original_inputs(args,basis);derived,proof=expected_payload(payload,basis)
    need(args.output.is_absolute() and args.output.parent.resolve(strict=True)==args.output.parent,"canonical output parent")
    for parent in (HERE,args.original_package,args.original_controls.parent):
        need(not args.output.is_relative_to(parent) and not parent.is_relative_to(args.output),"output outside every original source root")
    if args.verify:
        need(args.output.is_dir(),"existing exact compatibility output")
        raw=read(args.output/"report.json")[0]
        need(type(args.expected_report_sha256) is str and len(args.expected_report_sha256)==64 and pin(raw)["sha256"]==args.expected_report_sha256,"complete caller-fixed preparation report")
        saved=json.loads(raw)
        _,after=original_inputs(args,basis);_,own_after=bootstrap(args.expected_lock_sha256)
        need(same(own,own_after),"all compatibility producer inputs unchanged")
        current=report_body(args,own,before,after,payload,derived,proof)
        # This record is the historical interpreter that prepared the copies.
        current["actual_prepare_interpreter"]=saved["actual_prepare_interpreter"]
        need(same(current,saved),"entire source derivation and current physical output readback")
        return dict(status="PASS_COMPLETE_ARGUMENT_VERSION_DERIVATION_REPLAY_ONLY",complete_result=saved)
    need(args.expected_report_sha256 is None,"no unused historical preparation identity")
    need(not args.output.exists() and not args.output.is_symlink(),"fresh independent compatibility output")
    args.output.mkdir(exist_ok=False)
    try:
        for name,raw in payload.items():write(args.output/"original"/name,raw)
        for name,raw in derived.items():write(args.output/"derived"/name,raw)
        _,after=original_inputs(args,basis);_,own_after=bootstrap(args.expected_lock_sha256)
        need(same(own,own_after),"compatibility producer inputs unchanged")
        report=report_body(args,own,before,after,payload,derived,proof)
        write(args.output/"report.json",encoded(report))
        return report
    except BaseException:
        if not (args.output/"failure.json").exists():
            write(args.output/"failure.json",encoded(dict(status="FAIL_ARGUMENT_VERSION_SOURCE_DERIVATION_ONLY",traceback=traceback.format_exc(),HIA_executed=False,Torch_executed=False)))
        raise

def arguments():
    p=argparse.ArgumentParser(allow_abbrev=False,description=__doc__)
    for n in ("original-package","original-controls","output"):p.add_argument("--"+n,type=Path,required=True)
    p.add_argument("--expected-lock-sha256",required=True)
    p.add_argument("--expected-report-sha256")
    p.add_argument("--verify",action="store_true")
    return p.parse_args()

if __name__=="__main__":
    result=prepare(arguments())
    print(result["status"],flush=True)
