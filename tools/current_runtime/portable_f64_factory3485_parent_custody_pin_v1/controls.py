"""Finite differential controls for explicit reuse of an immutable-byte pin."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import types

def need(value, message):
    if not value: raise AssertionError(message)

def pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}

def subject(raw, filename):
    module=types.ModuleType("finite_custody_subject")
    module.__file__=str(filename)
    exec(compile(raw,str(filename),"exec",dont_inherit=True,optimize=0),module.__dict__)
    return module

def observed(raw, filename, path, expected, mode, fault=None):
    module=subject(raw,filename)
    events,pins=[],[]
    original_need,original_identity,original_pin=module.need,module.identity,module.pin
    identities,fstats=[0],[0]
    def checked(value,message):
        events.append(["need",bool(value),message])
        return original_need(value,message)
    def identity(path):
        identities[0]+=1
        value=original_identity(path)
        events.append(["identity",identities[0]])
        if fault=="final-identity" and identities[0]==2:value=dict(value,st_ino=value["st_ino"]+1)
        return value
    def fstat(fd):
        fstats[0]+=1
        value=os.fstat(fd)
        events.append(["fstat",fstats[0]])
        if (fault=="opened-identity" and fstats[0]==2) or (fault=="opened-change" and fstats[0]==9):
            fields={name:getattr(value,name) for name in module.FIELDS}
            fields["st_ino"]+=1
            return types.SimpleNamespace(**fields)
        return value
    def one_pin(data):
        result=original_pin(data)
        pins.append(result)
        if fault=="pin-error":raise RuntimeError("finite injected pin failure")
        return result
    module.need,module.identity,module.pin=checked,identity,one_pin
    module.os=types.SimpleNamespace(fstat=fstat)
    try:
        result=module.read(path,expected,mode)
        outcome={"returned":True,"raw":pin(result[0]),"record":result[1]}
    except BaseException as error:
        outcome={"returned":False,"exception_type":type(error).__name__,"exception_message":str(error)}
    return {"outcome":outcome,"non_pin_events":events,"pin_calls":pins}

def run(args):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"Python -I -S -B")
    need(args.output.is_absolute() and not args.output.exists(),"fresh finite control root")
    args.output.mkdir(mode=0o755)
    producer_raw=args.producer.read_bytes();module=subject(producer_raw,args.producer)
    basis=args.basis.read_bytes();candidate,proof=module.derive(basis)
    restored,inverse=module.inverse(candidate,basis)
    need(restored==basis and proof==inverse,"whole forward/inverse agreement")
    fixtures=args.output/"fixtures";fixtures.mkdir(mode=0o755)
    rows=[]
    def case(label,path,expected,mode,fault=None):
        original=observed(basis,args.basis,path,expected,mode,fault)
        derived=observed(candidate,"explicit-derived-custody.py",path,expected,mode,fault)
        need(original["outcome"]==derived["outcome"],"same complete outcome: "+label)
        need(original["non_pin_events"]==derived["non_pin_events"],"same complete non-pin event order: "+label)
        successful=original["outcome"]["returned"]
        need(successful is label.startswith(("payload-","fresh-call-content-")),"intended positive or refusal outcome: "+label)
        expected_pins=original["pin_calls"]
        if successful and expected is not None:
            need(len(expected_pins)==2 and expected_pins[0]==expected_pins[1],"original duplicate immutable pin")
            expected_pins=expected_pins[:1]
        need(derived["pin_calls"]==expected_pins,"only successful duplicate pin removed: "+label)
        rows.append({"case":label,"fault":fault,"expected_repr":repr(expected),"mode_repr":repr(mode),
                     "original":original,"derived":derived,"outcome_and_all_non_pin_events_equal":True})
    for index,data in enumerate((b"",b"x",bytes(range(256)),b"source\n"*1000,
                                (json.dumps({"whole":"\u4fdd\u7559","bool":True,"number":-0.0})+"\n").encode())):
        path=fixtures/("payload-"+str(index));path.write_bytes(data);path.chmod(0o644)
        for expected_name,expected in (("none",None),("fixed",pin(data)),("extra-fields",dict(pin(data),ignored=True))):
            for mode_name,mode in (("none",None),("exact",0o644)):
                case("payload-%d-%s-%s"%(index,expected_name,mode_name),path,expected,mode)
    path=fixtures/"payload-3";data=path.read_bytes();good=pin(data)
    for name,expected in (
        ("wrong-size",dict(good,bytes=len(data)+1)),("wrong-hash",dict(good,sha256="0"*64)),
        ("uppercase-hash",dict(good,sha256=good["sha256"].upper())),("bool-size",dict(good,bytes=True)),
        ("float-size",dict(good,bytes=float(len(data)))),("missing-size",{"sha256":good["sha256"]}),
        ("missing-hash",{"bytes":len(data)}),("null-hash",dict(good,sha256=None)),
        ("nan-hash",dict(good,sha256=float("nan"))),("object-hash",dict(good,sha256=object())),("not-mapping",[])):
        case(name,path,expected,0o644)
    for name,mode in (("wrong-mode",0o600),("bool-mode",True),("float-mode",float(0o644))):
        for expected in (None,good):case(name+"-"+str(expected is not None),path,expected,mode)
    for fault in ("opened-identity","opened-change","final-identity","pin-error"):
        for expected in (None,good):case(fault+"-"+str(expected is not None),path,expected,0o644,fault)
    link=fixtures/"symlink";link.symlink_to(path)
    case("symlink",link,good,0o644)
    case("relative",Path("relative-fixture"),good,0o644)
    case("directory",fixtures,None,None)
    linked=fixtures/"hardlink";os.link(path,linked)
    case("hardlink",linked,good,0o644);linked.unlink()
    for index,value in enumerate((b"changed payload A",b"changed payload B",b"")):
        changed=fixtures/"successive-content";changed.write_bytes(value);changed.chmod(0o644)
        case("fresh-call-content-"+str(index),changed,pin(value),0o644)
    source_rejections=[]
    for label,fn in (
        ("changed-whole-basis",lambda:module.derive(basis+b"\n")),
        ("nonbytes-basis",lambda:module.derive(bytearray(basis))),
        ("changed-derived",lambda:module.inverse(candidate+b"\n",basis)),
        ("changed-derived-other-function",lambda:module.inverse(candidate.replace(b"if not value:",b"if value:",1),basis))):
        try:fn()
        except (AssertionError,TypeError) as error:
            source_rejections.append({"case":label,"rejected":True,"exception_type":type(error).__name__,"message":str(error)})
        else:raise AssertionError("source mutation accepted: "+label)
    need(args.basis.read_bytes()==basis and args.producer.read_bytes()==producer_raw,"complete fixed source inputs unchanged")
    report={"schema":"heptatorch.noalias3485.custody-read-once-finite-controls.v1",
            "status":"PASS_FINITE_EXPLICIT_CUSTODY_PIN_REUSE_CONTROLS",
            "producer":pin(producer_raw),"basis":pin(basis),"candidate":pin(candidate),"derivation":proof,
            "accepted_cases":sum(row["original"]["outcome"]["returned"] for row in rows),
            "rejected_read_cases":sum(not row["original"]["outcome"]["returned"] for row in rows),
            "source_mutations_rejected":len(source_rejections),"cases":rows,"source_rejections":source_rejections,
            "physical_fixture_reads_executed":True,"fixed_pin_and_same_original_bodies_unchanged":True,
            "instrumentation_scope":"Only finite controls wrap need/identity/fstat/pin for call order; no production module is installed or patched.",
            "full_binding_executed":False,"pair_executed":False,"compiler_executed":False,
            "native_executed":False,"Torch_executed":False,"performance_qualification":False}
    for name,raw in (("derived-custody.py",candidate),("report.json",(json.dumps(report,indent=2,sort_keys=True,allow_nan=False)+"\n").encode())):
        output=args.output/name
        with output.open("xb") as stream:stream.write(raw)
        output.chmod(0o644);need(output.read_bytes()==raw,"whole control output readback")
    print(json.dumps({key:report[key] for key in ("status","accepted_cases","rejected_read_cases","source_mutations_rejected")},sort_keys=True),flush=True)
    return 0

def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    for name in ("producer","basis","output"):parser.add_argument("--"+name,required=True,type=Path)
    return run(parser.parse_args())

if __name__=="__main__":raise SystemExit(main())
