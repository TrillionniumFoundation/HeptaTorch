#!/usr/bin/env python3
"""Check the exact fixed858 preparation SOURCE without reading archive parts or running native code."""
import argparse
import ast
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback
HERE=Path(__file__).resolve().parent

def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--manifest-sha256",required=True)
    args=parser.parse_args()
    repository,out=args.repository.absolute(),args.output.absolute()
    if out.exists():raise ValueError("fresh SOURCE output required")
    out.mkdir(parents=True)
    result=dict(schema="heptatorch.main3908.fixed858.preparation-source-controls.v1",
        status="FAIL",checks=[],NON_NATIVE_controls=[],archive_parts_read=False,
        archive_decoded=False,native_executed=False,Torch_executed=False,
        original_recover_invoked=False,original_composition_invoked=False,
        native_or_numerical_qualification=False)
    attempted=[]
    def audit(event,values):
        if event in {"subprocess.Popen","os.system","os.exec","os.posix_spawn","os.posix_spawnp","os.fork","os.forkpty"} \
           or event.startswith(("socket.","ctypes.")) \
           or (event=="import" and values and (values[0]=="torch" or values[0].startswith("torch."))) \
           or (event=="open" and values and isinstance(values[0],str)
               and "/evidence.tar.xz.part" in values[0]):
            attempted.append(dict(event=event))
            raise RuntimeError("SOURCE-only prohibited operation: "+event)
    sys.addaudithook(audit)
    def check(ok,label):
        if not ok:raise ValueError(label)
        result["checks"].append(dict(label=label,status="PASS"))
    def reject(label,call):
        try:call()
        except (ValueError,KeyError,TypeError,FileNotFoundError) as error:
            result["NON_NATIVE_controls"].append(dict(label=label,status="EXPECTED_REFUSAL",
                complete_exception=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())))
        else:raise ValueError("invalid NON_NATIVE input accepted: "+label)
    V=None;rows={}
    try:
        manifest_raw=(HERE/"inputs.json").read_bytes()
        check(identity(manifest_raw)["sha256"]==args.manifest_sha256,"entire manifest pinned by workflow")
        initial=json.loads(manifest_raw)
        helper_raw=(HERE/"prepare.py").read_bytes()
        check(identity(helper_raw)==initial["local_inputs"]["prepare.py"],"whole actual helper source")
        spec=importlib.util.spec_from_file_location("complete_fixed858_preparation",HERE/"prepare.py")
        V=importlib.util.module_from_spec(spec)
        exec(compile(helper_raw,str(HERE/"prepare.py"),"exec",dont_inherit=True,optimize=0),V.__dict__)
        V.environment()
        check(repository.resolve(strict=True)==repository and HERE==repository/V.NAMESPACE,"exact SOURCE namespace")
        manifest=V.validate_manifest(V.decode(manifest_raw))
        rows=V.bind_sources(repository,manifest)
        rows[str(HERE/"inputs.json")]=V.read(HERE/"inputs.json")[1]
        compiled=[]
        for path,pin in manifest["source_inputs"].items():
            raw=V.read(repository/path,pin)[0]
            if path.endswith(".py"):
                ast.parse(raw,filename=path);compile(raw,path,"exec",dont_inherit=True,optimize=0)
                compiled.append(dict(path=path,identity=identity(raw)))
        for leaf,pin in manifest["local_inputs"].items():
            raw=V.read(HERE/leaf,pin)[0]
            if leaf.endswith(".py"):compile(raw,str(HERE/leaf),"exec",dont_inherit=True,optimize=0)
        index=V.decode(V.read(repository/V.INDEX_PATH,manifest["source_inputs"][V.INDEX_PATH])[0])
        check(V.validate_archive_index(index,manifest) is index,"real complete original archive metadata accepted")
        members=V.decode(V.read(repository/V.MEMBERS_PATH,manifest["source_inputs"][V.MEMBERS_PATH])[0])
        check(len(members)==258 and len({r["path"] for r in members})==258,"all original member inventory rows")
        for name,pin in manifest["recovered_inputs"].items():
            original=next(r for r in members if r["path"]==name)
            check({k:original[k] for k in ("bytes","sha256")}=={k:pin[k] for k in ("bytes","sha256")},
                  "exact original retained member "+name)
        original_raw=V.read(repository/"tools/current_runtime/unified_autograd/prepare.py",
            manifest["source_inputs"]["tools/current_runtime/unified_autograd/prepare.py"])[0]
        tree=ast.parse(original_raw);defs={n.name:n for n in tree.body if isinstance(n,ast.FunctionDef)}
        assignments={n.targets[0].id:ast.literal_eval(n.value) for n in tree.body
                     if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name)
                     and n.targets[0].id in ("INPUTS","ARCHIVE_INDEX","ARCHIVE_DIRECTORY")}
        expected={name:dict(path=row[0],bytes=row[1],sha256=row[2],mode=row[3])
                  for name,row in assignments["INPUTS"].items()}
        check(expected==manifest["recovered_inputs"] and assignments["ARCHIVE_INDEX"]==V.INDEX_SHA,
              "actual original recover constants and all destination modes")
        check([n.arg for n in defs["recover"].args.args]==["repository","output"],
              "complete original recover callable interface")
        fixed_raw=V.read(repository/"tools/current_runtime/unified_autograd/fixed.py",
            manifest["source_inputs"]["tools/current_runtime/unified_autograd/fixed.py"])[0]
        fixed=ast.parse(fixed_raw);compose=next(n for n in fixed.body if isinstance(n,ast.FunctionDef) and n.name=="compose")
        check([n.arg for n in compose.args.args]==["parent848"],"actual original compose callable interface")
        helper=ast.parse(helper_raw);main_fn=next(n for n in helper.body if isinstance(n,ast.FunctionDef) and n.name=="main")
        calls=[n for n in ast.walk(main_fn) if isinstance(n,ast.Call)]
        check(sum(isinstance(n.func,ast.Attribute) and isinstance(n.func.value,ast.Name)
                  and n.func.value.id=="original" and n.func.attr=="recover" for n in calls)==1,
              "one unchanged original recovery invocation")
        check(sum(isinstance(n.func,ast.Attribute) and isinstance(n.func.value,ast.Name)
                  and n.func.value.id=="fixed" and n.func.attr=="compose" for n in calls)==1,
              "one unchanged exact fixed858 composer invocation")
        check(not any(isinstance(n.func,ast.Attribute) and n.func.attr in ("run","Popen","main","write_source")
                      for n in calls),"new helper invokes no native process or original six-build main")
        synthetic=dict(schema="heptatorch.unified-autograd-retained-inputs.v1",
            inputs=copy.deepcopy(manifest["recovered_inputs"]),archive_index_sha256=V.INDEX_SHA,
            archive_sha256=index["sha256"],toolchain_bootstrap_performed=False,
            native_tools_recovered_at_their_fixed_identities=True,runtime_qualified=False)
        check(V.validate_recovery(synthetic,manifest) is synthetic,
              "NON_NATIVE exact complete recovery metadata fixture")
        def bad(label,change):
            value=copy.deepcopy(synthetic);change(value)
            reject("NON_NATIVE "+label,lambda:V.validate_recovery(value,manifest))
        bad("missing recovered tool",lambda v:v["inputs"].pop("build1/native/toolchain/stack-linker-session"))
        bad("changed original compiler identity",lambda v:v["inputs"]["build1/native/toolchain/stack-module-compiler"].update(sha256="0"*64))
        bad("changed recovered mode",lambda v:v["inputs"]["parent-reference/aggregate.hepta"].update(mode=0o700))
        bad("moved recovered output",lambda v:v["inputs"]["parent-reference/aggregate.hepta"].update(path="../parent848.hepta"))
        bad("additional recovered member",lambda v:v["inputs"].update(extra=dict(path="extra",bytes=0,sha256="0"*64,mode=0o600)))
        bad("changed original archive",lambda v:v.update(archive_sha256="0"*64))
        bad("false runtime promotion",lambda v:v.update(runtime_qualified=True))
        bad("numeric false substitute",lambda v:v.update(runtime_qualified=0))
        bad("numeric true substitute",lambda v:v.update(native_tools_recovered_at_their_fixed_identities=1))
        bad("incomplete original receipt",lambda v:v.pop("toolchain_bootstrap_performed"))
        changed=copy.deepcopy(index);changed["parts"].reverse()
        reject("NON_NATIVE reordered original archive parts",lambda:V.validate_archive_index(changed,manifest))
        changed2=copy.deepcopy(index);changed2["parts"][0]["bytes"]-=1
        reject("NON_NATIVE changed original archive length",lambda:V.validate_archive_index(changed2,manifest))
        reject("NON_NATIVE unrelated composition bytes",lambda:V.validate_composition(b"NON_NATIVE synthetic source",{}))
        reject("NON_NATIVE duplicate JSON field",lambda:V.decode('{"x":1,"x":2}'))
        reject("NON_NATIVE nonfinite JSON number",lambda:V.decode('{"x":NaN}'))
        check(V.decode('{"physical":9007199254740993}')["physical"]==9007199254740993,
              "NON_NATIVE original physical integer remains exact")
        probe=out/"explicit-NON_NATIVE-input.bin"
        V.write(probe,b"complete NON_NATIVE source fixture")
        _,before=V.read(probe)
        check(V.recheck({str(probe):before})[str(probe)]==before,"NON_NATIVE complete stable-file custody")
        probe.write_bytes(b"changed NON_NATIVE source fixture")
        reject("NON_NATIVE changed complete byte custody",lambda:V.recheck({str(probe):before}))
        link=out/"explicit-NON_NATIVE-link";link.symlink_to(probe)
        reject("NON_NATIVE input symlink",lambda:V.read(link))
        V.recheck(rows)
        check(not attempted and "torch" not in sys.modules,"SOURCE has no native/Torch/archive/network/FFI operation")
        result.update(status="PASS_FIXED858_PREPARATION_SOURCE_ONLY",
                      complete_source_inputs=rows,compiled_original_sources=compiled,
                      actual_composition_or_archive_recovery_qualified=False)
        code=0
    except BaseException as error:
        result["complete_failure"]=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
        result["complete_source_inputs"]=rows
        code=1
    result["prohibited_attempts"]=attempted
    raw=(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    with (out/"report.json").open("xb") as stream:stream.write(raw)
    print(json.dumps({k:result.get(k) for k in ("schema","status","complete_failure")},sort_keys=True),flush=True)
    return code

if __name__=="__main__":raise SystemExit(main())
