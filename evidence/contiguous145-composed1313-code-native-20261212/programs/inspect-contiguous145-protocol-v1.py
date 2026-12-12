from pathlib import Path
import hashlib,importlib.util,json,re,sys
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";T=R/"tools/current_runtime";O=B/"tensor-contiguous-memory-format-draft-v1/protocol-inspection-v1";O.mkdir(exist_ok=False)
raw=(B/"tensor-contiguous-memory-format-draft-v1/source-v1/aggregate.hepta").read_bytes();assert hashlib.sha256(raw).hexdigest()=="3e89578bee678e8558d4cf57bbc2ab732ddded3953047dc5f37eebc54a984625"
bodies={m[1].decode():m[0]for m in re.finditer(rb"^fn (\w+)\(.*?^end\n",raw,re.M|re.S)}
names={n for n,b in bodies.items()if b'{"value":95}'in b and("command"in n or"fill"in n)}|{n for n in bodies if "fill"in n or n in("typed_object_command","scalar_previous_object_command","gradient_binding","backward_command","native_softmin_protocol_public_acquire","shape_command_finish","retained_publish_original")}
names|={n for n in bodies if any(x in n for x in("fill_command","fill_tensor","fill_word"))}
for n in list(names):
 names|={x.decode()for x in re.findall(rb'{"function":"(\w+)"}',bodies[n])if b"fill"in x}
records=[]
for n in sorted(names):
 p=O/(n+".hepta");p.write_bytes(bodies[n]);records.append(dict(name=n,path=str(p),bytes=len(bodies[n]),sha256=hashlib.sha256(bodies[n]).hexdigest()))
p=T/"empty_saved_view_lifetime/qualify.py";sp=importlib.util.spec_from_file_location("contiguous_helpers_inspect",p);q=importlib.util.module_from_spec(sp);sys.modules[sp.name]=q;sp.loader.exec_module(q);ctx=q.helpers()
report=dict(source_sha256=hashlib.sha256(raw).hexdigest(),bodies=records,helpers={n:str(getattr(m,"__file__",""))for n,m in ctx.items()if hasattr(m,"__file__")},module_inputs={str(m.__file__):hashlib.sha256(Path(m.__file__).read_bytes()).hexdigest()for m in ctx["modules"]})
(O/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps(report,sort_keys=True))
