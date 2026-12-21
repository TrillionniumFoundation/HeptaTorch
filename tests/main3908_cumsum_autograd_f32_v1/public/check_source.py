#!/usr/bin/env python3
"""Fresh isolated compilation and finite real-interface NON_NATIVE controls."""
import argparse
import ast
import copy
from pathlib import Path
import struct
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import common as C

def methods(raw):
    tree=ast.parse(raw);rows={}
    for cls in tree.body:
        if not isinstance(cls,ast.ClassDef):continue
        counts={}
        for node in cls.body:
            if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)):
                count=counts.get(node.name,0);counts[node.name]=count+1
                rows[cls.name+"."+node.name+"#"+str(count)]=ast.get_source_segment(raw,node)
    return tree,rows

def controls(env,result):
    import population
    import transcript
    rows=[];result["controls"]=rows
    def accept(name,fn):
        detail=fn();rows.append(dict(name=name,accepted=True,kind="EXPLICIT_NON_NATIVE",complete_detail=detail))
    def reject(name,fn,expected=(AssertionError,ValueError)):
        row=dict(name=name,accepted=False,kind="EXPLICIT_NON_NATIVE_REFUSAL");rows.append(row)
        try:fn()
        except BaseException as e:
            row["exception"]=C.error(e)
            C.need(type(e) in expected,"exact intended refusal type "+name)
            row["accepted"]=True;return
        raise AssertionError("missing actual interface refusal: "+name)
    cases=population.cases()
    accept("complete-fixed-population",lambda:population.validate(cases))
    def changed(field,value):
        x=copy.deepcopy(cases);x[0][field]=value;return population.validate(x)
    reject("population-bool-axis",lambda:changed("dim",True))
    reject("population-outside-axis",lambda:changed("dim",1))
    reject("population-missing-seed",lambda:changed("seed_words",[]))
    reject("population-extra-field",lambda:changed("unapproved",1))
    original=env["inputs"].bind(HERE/"basis/original-tensors.py").decode("utf-8")
    package=env["producer"]/env["config"]["candidate_package_namespace"]/"heptatorch/cumsum_autograd.py"
    candidate=env["inputs"].bind(package,env["config"]["installed_candidate_files"]["heptatorch/cumsum_autograd.py"]).decode("utf-8")
    tree,old=methods(original);newtree,new=methods(candidate)
    allowed={"Tensor.__init__#0","Tensor.retain_grad#0","Runtime.__init__#0",
             "Runtime._load#0","Runtime._save#0","Runtime._retain_grad#0"}
    def old_methods():
        C.need(len(old)==83 and len(new)==85 and set(old)<=set(new)
               and set(new)-set(old)=={"Tensor.cumsum#0","Runtime._cumsum#0"}
               and {key for key in old if old[key]!=new[key]}==allowed,
               "all77 other complete original methods unchanged; no inherited qualification")
        return dict(original=83,candidate=85,unchanged=77,changed=sorted(allowed),
                    new=["Tensor.cumsum#0","Runtime._cumsum#0"])
    accept("complete-public-method-boundary",old_methods)
    runtime=next(n for n in newtree.body if isinstance(n,ast.ClassDef) and n.name=="Runtime")
    method=next(n for n in runtime.body if isinstance(n,ast.FunctionDef) and n.name=="_cumsum")
    namespace={}
    exec(compile(ast.fix_missing_locations(ast.Module(body=[method],type_ignores=[])),
         str(package),"exec",dont_inherit=True,optimize=0),namespace)
    class NoNativeAccess:
        def __getattribute__(self,name):raise AssertionError("unexpected native/interface access "+name)
    for name,value,kind in (("public-axis-bool",True,TypeError),("public-axis-string","0",TypeError),
                            ("public-axis-positive-overflow",1<<63,OverflowError),
                            ("public-axis-negative-overflow",-(1<<63)-1,OverflowError)):
        reject(name,lambda value=value:namespace["_cumsum"](NoNativeAccess(),None,value),(kind,))
    body=struct.pack("<8s3Q",b"HTORCH03",0,32,0)
    outer=struct.pack("<8sQ",b"HTOWNR01",len(body))+body
    accept("original-empty-Owner-handshake",lambda:
        dict(bodies=[x.hex() for x in transcript.outer(outer,b"HTOWNR01")],
             commands=transcript.commands(body),response=transcript.responses(struct.pack("<8s3Q",b"HTORSP03",3,0,0))))
    reject("truncated-Owner-header",lambda:transcript.outer(outer[:15],b"HTOWNR01"))
    reject("truncated-Owner-body",lambda:transcript.outer(outer[:-1],b"HTOWNR01"))
    reject("trailing-Owner-byte",lambda:transcript.outer(outer+b"x",b"HTOWNR01"))
    reject("wrong-request-size",lambda:transcript.commands(struct.pack("<8s3Q",b"HTORCH03",0,33,0)))
    reject("wrong-response-tail",lambda:transcript.responses(struct.pack("<8s3Q",b"HTORSP03",3,0,0)+b"x"))
    words=[1,2,0,2,0,0,0,1,0,0,0,(1<<32)|(2<<24)|1,(1<<32)|(3<<24)|1,0,0,8]
    meta=struct.pack("<16Q",*words);typed=struct.pack("<4Q",0,4,1,1);data=bytes.fromhex("0000000000000080")
    frames=[dict(commands=[(13,7,0,0,0,0,0,0)],records=[dict(opcode=13,value=7,payload=meta)]),
            dict(commands=[(96,7,0,0,0,0,0,0)],records=[dict(opcode=96,value=0,payload=typed)]),
            dict(commands=[(39,7,0,2,0,0,0,0)],records=[dict(opcode=39,value=2,payload=data)])]
    row=dict(first_frame=0,last_frame=3,handle=7,metadata=transcript.metadata(meta),
        typed_metadata=typed.hex(),value=dict(dtype=0,element_size=4,shape=[2],strides=[1],numel=2,
        storage_offset=0,storage_bytes=8,version=0,requires_grad=False,is_leaf=True,logical_hex=data.hex()))
    accept("complete-signed-zero-raw-snapshot",lambda:transcript.snapshot(row,frames))
    def wrong_row(field,value):
        r=copy.deepcopy(row);r["value"][field]=value;return transcript.snapshot(r,frames)
    reject("snapshot-zero-sign-mismatch",lambda:wrong_row("logical_hex","0000000000000000"))
    reject("snapshot-bool-versus-integer",lambda:wrong_row("requires_grad",0))
    def wrong_offset():
        f=copy.deepcopy(frames);f[2]["commands"][0]=(39,7,1,2,0,0,0,0);return transcript.snapshot(row,f)
    reject("snapshot-nonzero-initial-offset",wrong_offset)
    def wrong_typed():
        f=copy.deepcopy(frames);f[1]["records"][0]["payload"]=struct.pack("<4Q",0,8,1,1)
        r=copy.deepcopy(row);r["typed_metadata"]=f[1]["records"][0]["payload"].hex()
        return transcript.snapshot(r,f)
    reject("snapshot-wrong-original-width",wrong_typed)
    def wrong_count():
        w=list(words);w[1]=3;return transcript.metadata(struct.pack("<16Q",*w))
    reject("metadata-whole-shape-count",wrong_count)
    C.need([r["name"] for r in rows]==env["config"]["source_control_names"],
           "exact finite control names")
    return rows

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    for name in ("repository","attempt-root","output"):p.add_argument("--"+name,type=Path,required=True)
    p.add_argument("--contract-sha256",required=True);a=p.parse_args()
    forbidden=[]
    def audit(event,args):
        bad=(event in ("subprocess.Popen","os.system","os.posix_spawn","os.fork","ctypes.dlopen","ctypes.dlsym")
             or event.startswith("socket.")
             or event=="import" and args and (args[0]=="torch" or args[0].startswith("torch.")))
        if bad:
            forbidden.append(dict(event=event,arguments=repr(args)))
            raise RuntimeError("SOURCE-only process refused "+event)
    sys.addaudithook(audit);env=None
    out=a.output.absolute();C.need(out.resolve()==out and not out.exists(),"fresh SOURCE output")
    out.mkdir(parents=True)
    result=dict(schema="heptatorch.cumsum-ad-f32.public-source-check.v1",status="FAIL",
        native_executed=False,Torch_executed=False,processes_started=0,FFI_calls=0,network_connections=0,
        forbidden_attempts=forbidden)
    try:
        env=C.load(a.repository,a.contract_sha256)
        import gates
        invocation,invocation_pin=gates.invocation(env,a.attempt_root.absolute())
        compiled=[]
        for name in env["config"]["python_compile_population"]:
            path=env["G"].relative(env["producer"],name)
            raw=env["inputs"].bind(path)
            compile(raw,str(path),"exec",dont_inherit=True,optimize=0)
            compiled.append(name)
        result.update(source=C.SOURCE,contract=env["contract"],invocation=invocation_pin,
            context=invocation["context"],compiled=compiled,local_sources=env["config"]["local_inputs"],
            original_sources=env["config"]["original_inputs"],candidate_package=env["config"]["installed_candidate_files"],
            controls=controls(env,result))
        env["inputs"].finish();C.need(not forbidden,"all SOURCE execution exclusions")
        result["status"]="PASS_COMPLETE_CUMSUM_AD_PUBLIC_SOURCE_AND_NON_NATIVE_INTERFACES"
    except BaseException as e:result["failure"]=C.error(e)
    if env is not None:
        result["complete_inputs"]=dict(env["inputs"].rows)
        C.bounded_save(env,out/"report.json",result)
    else:C.save(out/"report.json",result)
    print(result["status"],flush=True)
    return 0 if result["status"]=="PASS_COMPLETE_CUMSUM_AD_PUBLIC_SOURCE_AND_NON_NATIVE_INTERFACES" else 1

if __name__=="__main__":raise SystemExit(main())
