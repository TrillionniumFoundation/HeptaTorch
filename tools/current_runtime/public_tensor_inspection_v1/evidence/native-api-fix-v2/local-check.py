#!/usr/bin/env python3
"""Independent syntax, whole-controller inverses, focused source and CLI validation."""
import ast,hashlib,importlib.util,json,os,pathlib,stat,sys,traceback
ROOT=pathlib.Path(__file__).resolve().parent
PACKAGE=ROOT/"package"
def need(ok,msg):
    if not ok:raise ValueError(msg)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,x):
    with p.open("x") as f:f.write(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n")
def mod(path,name):
    sp=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
def main():
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,"checked isolated Python")
    os.umask(0o022);out=ROOT/"actual";out.mkdir(exist_ok=False)
    result=dict(status="FAIL_RETAINED",native_executed=False,Torch_executed=False,full_physical_preflight="PENDING_SUCCESSOR_AFTER_ACTUAL7910_FAILURE",phases=[])
    try:
        lock=json.loads((PACKAGE/"native-source-manifest.json").read_bytes())
        expected={**lock["files"],"native-source-manifest.json":pin((PACKAGE/"native-source-manifest.json").read_bytes())}
        paths=list(PACKAGE.rglob("*"))
        need(len(expected)==20 and all(not p.is_symlink() for p in paths) and
            {p.relative_to(PACKAGE).as_posix() for p in paths if p.is_file()}==set(expected),"closed20")
        inputs={};syntax=[]
        for name,wanted in expected.items():
            p=PACKAGE/name;b=p.read_bytes();need(pin(b)==wanted and stat.S_IMODE(p.stat().st_mode)==0o644,"whole frozen source")
            inputs[name]=b
            if name.endswith(".py"):compile(b,str(p),"exec");syntax.append(name)
        inverses=[]
        for target,record in (("build.py","inspection-build-derivation.json"),("resource_build.py","inspection-resource-derivation.json")):
            d=json.loads(inputs[record]);after=inputs[target];text=after.decode()
            need(pin(after)==d["derived"],"whole successor controller")
            for change in reversed(d["changes"]):
                need(text.count(change["after"])==change["count"],"whole inverse occurrence")
                text=text.replace(change["after"],change["before"])
            before=text.encode();need(pin(before)==d["original"],"full original controller SHA")
            for change in d["changes"]:
                need(text.count(change["before"])==change["count"],"whole forward occurrence")
                text=text.replace(change["before"],change["after"])
            need(text.encode()==after,"whole forward equality")
            a,z=ast.parse(before),ast.parse(after)
            for name in ("BAD","LIMITS","RESOURCE","SUPERVISOR"):
                def values(tree):
                    return [ast.dump(x.value,include_attributes=False) for x in tree.body if isinstance(x,ast.Assign)
                        and any(isinstance(t,ast.Name) and t.id==name for t in x.targets)]
                need(values(a)==values(z),"original controls "+name)
            if target=="build.py":
                def phases(tree):return [ast.dump(x,include_attributes=False) for x in ast.walk(tree) if isinstance(x,ast.FunctionDef) and x.name=="phase"]
                need(len(phases(a))==1 and phases(a)==phases(z),"whole phase AST")
                start=before.index(b"        need(successor['status']");end=before.index(b"        part=builder",start)
                need(after.count(before[start:end])==1,"whole inherited3675 gate")
            inverses.append(dict(target=target,original=d["original"],derived=d["derived"],edits=len(d["changes"]),whole_inverse=True))
        S=mod(PACKAGE/"source_admission.py","inspection_actual_corrected_source_admission")
        st=ast.parse(inputs["source_admission.py"])
        body=next(n for n in st.body if isinstance(n,ast.FunctionDef) and n.name=="admit")
        assignments=[n for n in body.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="focused" for t in n.targets)]
        need(len(assignments)==1,"exact one production focused call")
        actual_scope={"source_root":PACKAGE/"source-package","module":S.module}
        exec(compile(ast.fix_missing_locations(ast.Module(body=assignments,type_ignores=[])),"<actual production focused call>","exec"),actual_scope)
        focused_raw=(json.dumps(actual_scope["focused"],sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
        need(pin(focused_raw)=={"bytes":21482,"sha256":"29a97d7f2c63b1adfbd2478557230bbd56bed65635e21b26147122aa17349c0d"},"entire actual original focused report")
        old_call=ast.parse('focused=module(source_root/"check_source.py","metadata3700_complete_focused_check").verify(source_root)')
        try:exec(compile(old_call,"<retained old API>","exec"),{"source_root":PACKAGE/"source-package","module":S.module})
        except AttributeError as error:
            need("verify" in str(error),"retained exact old API error")
            result["old_API_negative_control"]=dict(rejected=True,error=str(error))
        else:raise ValueError("old nonexistent API unexpectedly accepted")
        result["actual_production_focused_call"]=dict(status="PASS",report=pin(focused_raw),whole_report_equal=True)
        P=mod(PACKAGE/"native-basis-process.py","inspection_local_original_process")
        for name,argv in (("focused",[sys.executable,"-I","-S","-B",str(PACKAGE/"source-package/check_source.py"),"--output",str(out/"focused-source.json")]),
            ("build-help",[sys.executable,"-I","-S","-B",str(PACKAGE/"build.py"),"--help"]),
            ("resource-help",[sys.executable,"-I","-S","-B",str(PACKAGE/"resource_build.py"),"--help"]),
            ("verify-help",[sys.executable,"-I","-S","-B",str(PACKAGE/"verify_build.py"),"--help"])):
            logs=out/name;logs.mkdir();save(logs/"request.json",dict(argv=argv,cwd=str(ROOT),timeout_seconds=30))
            t=P.execute(argv,logs,30,cwd=ROOT,mirror_stderr=True);save(logs/"terminal.json",t)
            for stream in ("stdout","stderr"):
                raw=(logs/("runner."+stream)).read_bytes()
                need(pin(raw)==dict(bytes=t[stream+"_bytes"],sha256=t[stream+"_sha256"]),"whole captured stream")
            result["phases"].append(dict(name=name,terminal=t))
            need(t["started"] and t["exit_code"]==0 and t["stdout_EOF"] and t["stderr_EOF"] and t["stderr_bytes"]==0 and
                not any(t.get(k) for k in ("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")),"whole original process predicate")
        for name,b in inputs.items():need((PACKAGE/name).read_bytes()==b and stat.S_IMODE((PACKAGE/name).stat().st_mode)==0o644,"whole final source unchanged")
        result.update(status="PASS_LOCAL20_SYNTAX_FOCUSED_AND_CLI_ONLY",source_count=20,syntax=syntax,whole_new_inverses=inverses,
            source_inputs={n:pin(b) for n,b in inputs.items()},focused=pin((out/"focused-source.json").read_bytes()),
            executable=pin(pathlib.Path(sys.executable).read_bytes()),python=sys.version,
            whole_parent_physical_verifier_executed=False,compiler_executed=False,linker_executed=False,Owner_capture_executed=False)
    except BaseException:result["error"]=traceback.format_exc()
    save(out/"report.json",result);print(json.dumps(result,sort_keys=True));return int(result["status"]!="PASS_LOCAL20_SYNTAX_FOCUSED_AND_CLI_ONLY")
if __name__=="__main__":raise SystemExit(main())
