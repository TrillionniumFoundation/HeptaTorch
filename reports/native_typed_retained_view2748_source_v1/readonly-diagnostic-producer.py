import hashlib,importlib.util,json,re,stat,sys
from pathlib import Path
root=Path("/data/heptatorch-native-retainedview2748-readonly-diagnostic-v1");root.mkdir(exist_ok=False)
source=Path("/data/heptatorch-native-retainedview2748-source-v1/source")
parent=Path("/data/heptatorch-root26f138-r33-native2743/new2743/paired/composed/aggregate.hepta")
raw=parent.read_bytes()
def need(v,m):
    if not v: raise ValueError(m)
need(len(raw)==9070666 and hashlib.sha256(raw).hexdigest()=="f1f3d01ae9885cd89d89bcf522117760e3a85c2935045fcc382927489145e2f6","exact whole parent")
emitter=source/"emit.py";eraw=emitter.read_bytes()
need(len(eraw)==14416 and hashlib.sha256(eraw).hexdigest()=="e8d6b1ce79f67fd0a500b6e661aa332245f19a43aaf83a0b77700bb8b84e36ba","exact emitted source")
spec=importlib.util.spec_from_file_location("fixed_emitter_diagnostic",emitter);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
before=m.functions(raw);kernels,emission=m.generate(raw);authored=m.functions(kernels);after=dict(before)
for old,suffix in m.WRAPPERS.items():
    name=m.PREFIX+suffix;alias=m.PREFIX+"previous_"+old
    after[old]=authored[name].replace(("fn "+name+"(").encode(),("fn "+old+"(").encode(),1)
    after[alias]=before[old].replace(("fn "+old+"(").encode(),("fn "+alias+"(").encode(),1)
for name,body in authored.items():
    if name not in {m.PREFIX+suffix for suffix in m.WRAPPERS.values()}:after[name]=body
forbidden={"terror","putw","put4","so_uput","memory_fill","bump_version","tensor_row_release","gradient_unbind","graph_node_release","hold_release"}
roots=["typedview2732_view_valid","typedview2732_view_structure","typedclone2696_source_valid","stridedretain60025_target_valid","cloneretain2611_nonleaf_target_valid"]
def analyze(functions):
    reports={}
    for first in roots:
        seen=set();pending=[(first,[first])];failures=[]
        while pending:
            name,path=pending.pop()
            if name in seen:continue
            seen.add(name)
            if name in forbidden:failures.append(dict(function=name,path=path));continue
            if name not in functions:continue
            body=functions[name]
            if re.search(rb"= (?:memory|store)\.[A-Za-z0-9_.]*store",body):failures.append(dict(function=name,path=path,raw_store=True))
            for call in m.CALL.finditer(body):pending.append((call[1].decode(),path+[call[1].decode()]))
        reports[first]=dict(reachable_functions=len(seen),failures=failures)
    return reports
out=dict(schema="heptatorch.typed-retained-view2748.readonly-diagnostic.v1",status="SOURCE_DIAGNOSTIC_ONLY",native_executed=False,Torch_executed=False,before=analyze(before),after=analyze(after),kernels=dict(bytes=len(kernels),sha256=hashlib.sha256(kernels).hexdigest()),whole_parent_sha256=hashlib.sha256(raw).hexdigest())
(root/"kernels.hepta").write_bytes(kernels)
(root/"report.json").write_text(json.dumps(out,sort_keys=True,indent=2)+"\n")
print(json.dumps(out,sort_keys=True))
