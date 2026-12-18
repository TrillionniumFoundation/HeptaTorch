#!/usr/bin/env python3
"""Final six-file source admission controls, without executing a full source chain."""
import argparse,ast,hashlib,importlib.util,json,shutil,sys
from pathlib import Path
def load(p,n):
    s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def body(raw,name):
    lines=raw.splitlines(keepends=True);n=next(x for x in ast.parse(raw).body if isinstance(x,ast.FunctionDef) and x.name==name)
    return b"".join(lines[n.lineno-1:n.end_lineno])
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--root",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args();a.output.mkdir(exist_ok=False)
    root=a.root;package=root/"repository/tools/current_runtime/portable_f64_factory3485_source_v1";base=root/"fixed-a7-cold"
    C=load(package/"common.py","final_factory_common");lock=pin((package/"inputs.json").read_bytes())["sha256"]
    K,consumers=C.bootstrap(base,lock);P=K.load(package/"source.py","final_factory_source")
    original={str(f):K.read(f)[1] for f in [Path(__file__).resolve(),*(package/n for n in C.CODE_FILES|{"inputs.json"}),*(root/"fixed-e891-source"/n for n in ("common.py","source.py","support.py","inputs.json","producer-inputs.json")),*base.glob("*.py"),base/"inputs.json"]}
    positive=[];negative=[]
    def yes(name,value):
        K.need(value,name);positive.append({"name":name,"passed":True})
    def no(name,fn):
        error=None
        try:fn()
        except (AssertionError,ValueError,KeyError,TypeError,FileNotFoundError) as ex:error={"type":type(ex).__name__,"message":str(ex)}
        K.need(error is not None,"reject "+name);negative.append({"name":name,"rejected":True,"observed_error":error})
    yes("all six current and six original consumer files",len(consumers["current"])==6 and len(consumers["base_consumer"])==6)
    E,PK,S,rows,oldconsumers=C.e891(K,root/"fixed-e891-source",base)
    yes("complete original five e891 consumer files",len(rows)==5 and E.SOURCE==C.PARENT and E.PARENT==C.BASE)
    yes("all nine complete factory producer files",len(C.files(K,root/"fixed-producer","producer"))==9)
    yes("all four unchanged original writers",len(C.files(K,root/"fixed-writers","writers"))==4)
    yes("exact six current source_paths",set(P.source_paths())=={package/n for n in C.CODE_FILES|{"inputs.json"}})
    old=(root/"fixed-e891-source/common.py").read_bytes();new=(package/"common.py").read_bytes()
    names=("need","pin","parent_custody","immutable","child_limits","stage","read_stage")
    yes("seven complete original supervisor and custody functions",all(body(old,n)==body(new,n) for n in names))
    previous=body((root/"fixed-e891-source/source.py").read_bytes(),"composition");current=body((package/"source.py").read_bytes(),"base_composition")
    yes("complete original composition inverse",current.replace(b"def base_composition(",b"def composition(",1).replace(b"C.BASE",b"C.PARENT")==previous)
    args=argparse.Namespace(parent_consumer=base,parent_source_package=root/"source-placeholder",parent_prepared=root/"prepared-placeholder",e891_consumer=root/"fixed-e891-source",e891_prepared=root/"e891-placeholder",e891_module=root/"e891-producer-placeholder",successor_module=root/"fixed-producer",writer_basis=root/"fixed-writers",output=a.output/"not-executed",expected_parent_report_sha256="a"*64)
    commands=P.plan(args,sys.executable)
    yes("seven complete fixed source commands",list(commands)==["e891-source-replay","source","writer-routes","source-relations","writer-controls","dispatch-domain","partition"])
    yes("all commands isolated Python",all(x[:4]==[sys.executable,"-I","-S","-B"] for x in commands.values()))
    yes("old compiler and new source not executed",not any("compiler"==Path(x[4]).name for x in commands.values()))
    no("wrong caller lock",lambda:C.bootstrap(base,"0"*64))
    counter=0
    def changed(name,fn):
        nonlocal counter
        counter+=1;out=a.output/("changed-%02d"%counter);out.mkdir()
        for f in package.iterdir():
            if f.is_file():K.save(out/f.name,f.read_bytes())
        data=K.parse_json((out/"inputs.json").read_bytes());fn(data)
        (out/"inputs.json").write_bytes(K.json_bytes(data))
        M=K.load(out/"common.py","changed_factory_%02d"%counter)
        no(name,lambda:M.bootstrap(base,pin((out/"inputs.json").read_bytes())["sha256"]))
    changed("new source size boolean",lambda x:x["source"].update(bytes=True))
    changed("wrong e891 parent",lambda x:x["parent"].update(sha256="0"*64))
    changed("wrong a7 base",lambda x:x["base"].update(sha256="0"*64))
    changed("extra current input",lambda x:x["files"].update(extra={"bytes":0,"sha256":"0"*64}))
    changed("missing current input",lambda x:x["files"].pop("replay.py"))
    changed("wrong complete current source pin",lambda x:x["files"]["source.py"].update(sha256="0"*64))
    changed("wrong original source consumer lock",lambda x:x.update(e891_consumer_lock_sha256="0"*64))
    changed("wrong original base consumer lock",lambda x:x.update(base_consumer_lock_sha256="0"*64))
    changed("wrong profile",lambda x:x.update(profile="SOURCE_ONLY"))
    changed("wrong source schema",lambda x:x.update(schema="other"))
    no("true is not one in source counts",lambda:P.integer(K,True,1,"strict source population"))
    no("float is not integer in source counts",lambda:P.integer(K,30.0,30,"strict source population"))
    for path,row in original.items():K.need(K.same(K.read(Path(path),row,row["mode"])[1],row),"whole original source input remains unchanged")
    result={"status":"PASS_FINAL_SIX_FILE_SOURCE_ADMISSION_AND_COMPLETE_ANCESTOR_INTERFACES_ONLY","positive_count":len(positive),"rejection_count":len(negative),"positive_controls":positive,"rejection_controls":negative,"source_inputs":original,"consumer_admission":consumers,"e891_consumers":rows,"source_plan_not_executed":commands,"full_source_preparation_executed":False,"compiler_executed":False,"native_or_Torch_executed":False,"source_lock_sha256":lock,"prior_writer_controls_scope":{"report":pin((root/"controls-v1/report.json").read_bytes()),"source_bytes_at_that_execution":pin((root/"controls-v1-source.py").read_bytes()),"complete_report_and_inputs_preserved":True}}
    K.save(a.output/"report.json",result)
    print(json.dumps({k:result[k] for k in ("status","positive_count","rejection_count","source_lock_sha256","compiler_executed")},sort_keys=True),flush=True)
if __name__=="__main__":main()

