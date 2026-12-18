import ast,hashlib,importlib.util,json,os,pathlib,shutil,stat,sys,traceback
ROOT=pathlib.Path("/tmp/heptatorch-bf16-accum-layout2934-cold-c10d-v1")
OLD=pathlib.Path("/tmp/heptatorch-readonly2929-cold-c10d-v1")
PARENT=OLD/"build/cold2929/aggregate.hepta"
REPO=ROOT/"repository"
PRODUCER=REPO/"tools/current_runtime/bf16_accum_layout2929_v1"
def need(v,m):
    if not v:raise AssertionError(m)
def pin(p):
    p=pathlib.Path(p)
    with p.open("rb") as f:return {"bytes":p.stat().st_size,"sha256":hashlib.file_digest(f,"sha256").hexdigest()}
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+"\n")
def copy(src,dst,expected):
    src=pathlib.Path(src);dst=pathlib.Path(dst)
    need(src.is_file() and not src.is_symlink(),"regular exact source")
    need(pin(src)==expected,("fixed source",str(src)))
    before=pin(src);mode=stat.S_IMODE(src.stat().st_mode)
    dst.parent.mkdir(parents=True,exist_ok=True)
    with src.open("rb") as a,dst.open("xb") as b:shutil.copyfileobj(a,b,1<<20)
    dst.chmod(mode)
    need(pin(dst)==before==pin(src) and stat.S_IMODE(dst.stat().st_mode)==mode,"whole independent copied bytes and mode")
    need((src.stat().st_dev,src.stat().st_ino)!=(dst.stat().st_dev,dst.stat().st_ino),"independent copied inode")
    return {"source":str(src),"destination":str(dst),"identity":before,"mode":mode}
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"-I -S -B")
need(shutil.disk_usage(ROOT.parent).free>=512*1024*1024,"at least512MiB original spare disk")
ROOT.mkdir(exist_ok=False);PRODUCER.mkdir(parents=True)
request=json.load(sys.stdin);need(set(request)=={"files","custody"} and len(request["files"])==6,"six complete fixed source files")
for name,row in request["files"].items():
    need(name in {"compose.py","generate.py","kernels.hepta","basis-parent-composer.py","basis-source-checker.py","build.py"},"fixed producer filename")
    raw=row["text"].encode("ascii")
    need({"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}==row["identity"],"whole producer identity")
    if name.endswith(".py"):ast.parse(raw,filename=name)
    (PRODUCER/name).write_bytes(raw)
custody=ROOT/"source-preview-custody";custody.mkdir()
for name,raw in request["custody"].items():
    need(pathlib.PurePosixPath(name).name==name,"safe custody basename")
    (custody/name).write_text(raw)
top=json.loads((OLD/"build/cold2929/build.json").read_bytes())
old_inputs=json.loads((OLD/"build/cold2929/inputs-before.json").read_bytes())
need(old_inputs==json.loads((OLD/"build/cold2929/inputs-after.json").read_bytes()),"original complete before-after metadata identity")
rows=[]
parent=ROOT/"parent2929/aggregate.hepta"
rows.append(copy(PARENT,parent,{"bytes":9679306,"sha256":"b22d6d47de1fbf8118c0a528d2cca87d45c5653567a37aa227332754b99193e5"}))
support=[
"tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py",
"tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py",
"tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta",
"tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta",
"tools/current_runtime/linker_image16_v1/portable.py",
"tools/current_runtime/linker_image16_v1/native-lock.json",
"tools/current_runtime/linker_input32_v1/portable.py",
"tools/stack_budget/inspect_stack.py",
]
oldrepo=pathlib.Path(top["support_root"])
for rel in support:
    src=(oldrepo/rel).resolve(strict=True);need(str(src) in old_inputs,"original fixed support input")
    rows.append(copy(src,REPO/rel,old_inputs[str(src)]))
extras={"tools/current_runtime/linker_image16_v1/application_reader.py":"f91c93b10c2456c5d48a1d82a5aaa09617f0da1e92c9a3a4a0bbfd80d4c6b6a2","tests/native_extensions_v3/cold_pair.py":"4c61a53e3a53efc3733301f20a7d5a6cdbbfb10eb53d7c62c9e3e21f2d737b58"}
for rel,digest in extras.items():
    src=oldrepo/rel;identity=pin(src);need(identity["sha256"]==digest,"whole original native artifact reader")
    rows.append(copy(src,REPO/rel,identity))
toolpaths={}
for name,digest in [("compiler","b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"),("linker_image16","63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68")]:
    row=top["tools"][name];need(row["sha256"]==digest,"original tool identity")
    dst=ROOT/"toolchain"/name;rows.append(copy(row["path"],dst,{k:row[k] for k in ["bytes","sha256"]}));toolpaths[name]=dst
save(ROOT/"input-materialization.json",{"status":"PASS_COMPLETE_FIXED_INPUT_COPIES_ONLY","files":rows,"old_numeric_qualification_transferred":False})
spec=importlib.util.spec_from_file_location("actual2934_builder",PRODUCER/"build.py");module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
argv=[sys.executable,"-I","-S","-B",str(PRODUCER/"build.py"),"--parent",str(parent),"--compiler",str(toolpaths["compiler"]),"--linker-image16",str(toolpaths["linker_image16"]),"--repo-root",str(REPO),"--output",str(ROOT/"cold-v1")]
terminal=module.run(argv,ROOT/"cold-supervisor-process",3600)
result=json.loads((ROOT/"cold-v1/build.json").read_bytes())
need(result["schema"]=="heptatorch.bf16-accum-layout2934.build.v1" and result["functions"]==2934,"actual exact2934 build")
need(result["source"]["sha256"]=="3a335691e9d4cf84b42cd9817fb0564d2cd1b38e16a7882cd126f21a9fe2f80b" and result["source"]["bytes"]==9706126,"actual complete frozen source")
need(all(pin(row["source"])==row["identity"]==pin(row["destination"]) for row in rows),"all copied source inputs still unchanged")
report={"status":"PASS_ACTUAL2934_COLD_NATIVE_BUILD_ONLY","source":result["source"],"native":result["native"],"units":result["units"],"native_processes":result["native_processes"],"input_count":len(json.loads((ROOT/"cold-v1/inputs-before.json").read_bytes())),"outer_process_count":len(result["processes"]),"terminal":terminal,"original_inputs_unchanged":True,"native_qualified":False,"Torch_executed":False,"prior_numeric_qualification_transferred":False}
save(ROOT/"cold-observation.json",report);print(json.dumps(report,sort_keys=True),flush=True)
