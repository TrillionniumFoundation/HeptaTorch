import hashlib,importlib.metadata,json,os,pathlib,sys,traceback
def pin(path):
    p=pathlib.Path(path); h=hashlib.sha256(); n=0
    with p.open("rb") as f:
        for b in iter(lambda:f.read(1048576),b""): n+=len(b); h.update(b)
    s=p.stat()
    return {"path":str(p),"bytes":n,"sha256":h.hexdigest(),"mode":oct(s.st_mode&0o777),"device":s.st_dev,"inode":s.st_ino}
def checked(row):
    r=pin(row["path"]); assert (r["bytes"],r["sha256"])==(row["bytes"],row["sha256"]),(row,r); return r
def save(path,obj):
    p=pathlib.Path(path); p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(obj,sort_keys=True,indent=2,ensure_ascii=True,allow_nan=False)+"\n")
    return pin(p)
def value(x):
    if x is None:return {"type":"NoneType","value":None,"repr":repr(x)}
    if type(x) is bool:return {"type":"bool","value":x,"repr":repr(x)}
    if type(x) is int:return {"type":"int","decimal":str(x),"repr":repr(x)}
    if type(x) is float:return {"type":"float","hex":x.hex(),"repr":repr(x)}
    if type(x) is str:return {"type":"str","value":x,"repr":repr(x)}
    if type(x) in (tuple,list):return {"type":type(x).__name__,"items":[value(y) for y in x],"repr":repr(x)}
    return {"type":type(x).__module__+"."+type(x).__qualname__,"repr":repr(x)}
def typename(x):
    return type(x).__module__+"."+type(x).__qualname__
raw=sys.stdin.buffer.read(); q=json.loads(raw); out=pathlib.Path(q["output"]); out.mkdir(parents=True,exist_ok=False)
(out/"REQUEST.raw.json").write_bytes(raw)
base={"schema":"torch-mean-metadata-research-observations-v1","qualification":False,"reference_ready":False,
      "original_reference_prefix_restored":False,"upstream_test_score":None,"heptatorch_loaded":False,
      "scope":"CPU float32 graph metadata observations only; no backward, native HeptaTorch, source, cold, compiler, or graph lifetime qualification."}
try:
    e=checked(q["environment"]); env=json.loads(pathlib.Path(e["path"]).read_bytes())
    assert env["status"]=="PREPARED_INDEPENDENT_RESEARCH_ENVIRONMENT_NOT_REFERENCE_READY"
    assert env["qualification"] is False and env["reference_ready"] is False
    python=checked(env["python"]); assert pathlib.Path(sys.executable).resolve()==pathlib.Path(python["path"]).resolve()
    manifest_pin=checked(env["installed_files"]); manifest=json.loads(pathlib.Path(manifest_pin["path"]).read_bytes())
    for row in manifest["files"]: checked(row)
    assert len(manifest["files"])==manifest["count"]
    sys.path.insert(0,env["site_packages"])
    import torch
    assert torch.__version__==q["expected_torch_version"],torch.__version__
    assert torch.version.git_version==q["expected_torch_git"],torch.version.git_version
    assert torch.version.cuda is None and torch.version.hip is None
    torch.set_num_threads(1)
    assert not any(n=="heptatorch" or n.startswith("heptatorch.") for n in sys.modules)
    provenance={"python":python,"python_version":sys.version,"sys_flags":str(sys.flags),"sys_path":sys.path,
        "environment_report":e,"installed_manifest":manifest_pin,
        "torch_version":torch.__version__,"torch_git":torch.version.git_version,"torch_file":pin(torch.__file__),
        "torch_C":pin(torch._C.__file__),"cuda":torch.version.cuda,"hip":torch.version.hip,
        "threads":torch.get_num_threads(),"wheel":env["torch_wheel"],
        "distributions":[{"name":d.metadata["Name"],"version":d.version,"root":str(d.locate_file(""))}
            for d in importlib.metadata.distributions(path=[env["site_packages"]])]}
    rows=[]
    for api in q["apis"]:
        for case in q["cases"]:
            row={"id":api+"/"+case["id"],"api":api,"case":case,"input_dtype":"torch.float32","input_device":"cpu","input_requires_grad":True}
            x=torch.tensor(case["input"],dtype=torch.float32,device="cpu",requires_grad=True)
            row["input_shape"]=list(x.shape); row["input_values"]=value(x.tolist()); row["input_is_leaf"]=x.is_leaf
            kwargs={}
            if "dim" in case:
                d=case["dim"]
                if d["kind"]=="none":kwargs["dim"]=None
                elif d["kind"]=="tuple":kwargs["dim"]=tuple(d["items"])
                elif d["kind"]=="list":kwargs["dim"]=list(d["items"])
                elif d["kind"]=="int":kwargs["dim"]=d["value"]
                else:raise AssertionError(d)
            if "keepdim" in case:kwargs["keepdim"]=case["keepdim"]
            row["kwargs"]={k:value(v) for k,v in kwargs.items()}
            try:
                y=x.mean(**kwargs) if api=="Tensor.mean" else torch.mean(x,**kwargs)
            except Exception as exc:
                row["status"]="OBSERVED_API_EXCEPTION";row["exception"]={"type":typename(exc),"text":str(exc)}
            else:
                fn=y.grad_fn
                row.update({"status":"OBSERVED_RESULT","output_shape":list(y.shape),"output_values":value(y.tolist()),
                    "output_dtype":str(y.dtype),"output_requires_grad":y.requires_grad,"grad_fn_type":typename(fn),
                    "grad_fn_name":fn.name() if fn is not None else None,
                    "grad_fn_repr":repr(fn),"saved_names":sorted(n for n in dir(fn) if n.startswith("_saved_")) if fn is not None else []})
                attrs={}
                for attr in q["saved_attributes"]:
                    try:
                        observed=getattr(fn,attr)
                    except AttributeError as exc:
                        attrs[attr]={"present":False,"exception_type":typename(exc),"exception_text":str(exc)}
                    except Exception as exc:
                        attrs[attr]={"present":True,"getter_exception_type":typename(exc),"getter_exception_text":str(exc)}
                    else:attrs[attr]={"present":True,"value":value(observed)}
                row["saved_attributes"]=attrs
                edges=[]
                for i,(parent,index) in enumerate(fn.next_functions if fn is not None else ()):
                    edge={"slot":i,"input_nr":value(index),"is_none":parent is None,
                          "parent_type":typename(parent),"parent_name":parent.name() if parent is not None else None}
                    if parent is not None:
                        try:variable=parent.variable
                        except AttributeError:edge["has_variable"]=False
                        else:
                            edge.update({"has_variable":True,"variable_is_original_input":variable is x,
                                "variable_shape":list(variable.shape),"variable_dtype":str(variable.dtype),
                                "variable_is_leaf":variable.is_leaf,"variable_requires_grad":variable.requires_grad})
                    edges.append(edge)
                row["next_functions"]=edges
            rows.append(row)
            print(json.dumps({"case":row["id"],"status":row["status"],"grad_fn_name":row.get("grad_fn_name"),"output_shape":row.get("output_shape")}),flush=True)
    module_files={}
    for name,module in sorted(sys.modules.items()):
        path=getattr(module,"__file__",None)
        if path and pathlib.Path(path).is_file():
            real=str(pathlib.Path(path).resolve()); module_files.setdefault(real,[]).append(name)
    loaded_modules=[{"modules":names,"file":pin(path)} for path,names in sorted(module_files.items())]
    maps=pathlib.Path("/proc/self/maps").read_bytes();(out/"process.maps").write_bytes(maps)
    mapped_paths=sorted({line.split(None,5)[5] for line in maps.decode().splitlines() if len(line.split(None,5))==6 and line.split(None,5)[5].startswith("/")})
    mapped=[]
    for path in mapped_paths:
        try:mapped.append({"path":path,"file":pin(path)})
        except Exception as exc:mapped.append({"path":path,"error_type":typename(exc),"error":str(exc)})
    provenance["loaded_modules"]=save(out/"LOADED_MODULE_FILES.json",loaded_modules)
    provenance["mapped_files"]=save(out/"MAPPED_FILES.json",mapped);provenance["process_maps"]=pin(out/"process.maps")
    p=save(out/"ENVIRONMENT_OBSERVED.json",provenance)
    results=save(out/"OBSERVATIONS.json",dict(base,status="OBSERVED_TORCH_MEAN_METADATA_ONLY",environment=p,observations=rows))
    report=dict(base,status="OBSERVED_TORCH_MEAN_METADATA_ONLY",environment=p,observations=results,
        calls=len(rows),results=sum(r["status"]=="OBSERVED_RESULT" for r in rows),
        observed_exceptions=sum(r["status"]=="OBSERVED_API_EXCEPTION" for r in rows),request=pin(out/"REQUEST.raw.json"),
        program=pin(__file__))
    r=save(out/"REPORT.json",report);print(json.dumps({"report":r,"calls":len(rows),"qualification":False,"reference_ready":False}),flush=True)
except BaseException as exc:
    fail=dict(base,status="FAIL_RESEARCH_PROBE",error_type=typename(exc),error=str(exc),traceback=traceback.format_exc())
    save(out/"REPORT.json",fail);raise
