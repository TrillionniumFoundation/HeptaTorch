import gzip,hashlib,importlib.util,json,os,stat,sys,zlib
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink(),"ordinary source")
 b=p.read_bytes();c=p.lstat()
 need(len(b)==a.st_size and all(getattr(a,k)==getattr(c,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable full source")
 return b,stat.S_IMODE(a.st_mode)
def load(p,n):
 sp=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
root=Path(payload["output"]);root.mkdir(mode=0o700)
parent=Path(payload["parent"]);raw,mode=read(parent);need(pin(raw)==payload["parent_pin"],"exact entire qualified3410 source")
repository=root/"repository";repository.mkdir()
files={}
for name,item in sorted(payload["files"].items()):
 need("/" not in name and name not in (".",".."),"flat original source closure")
 b=item["content"].encode();need(pin(b)==item["pin"],"supplied full source pin")
 p=repository/name
 with p.open("xb") as f:f.write(b)
 p.chmod(0o644);files[name]=pin(b)
parser=load(repository/"basis-call-checker.py","ce_original_call_checker")
checker=load(repository/"basis-source-checker.py","ce_original_source_checker")
slots=load(repository/"basis-ssa-slot-checker.py","ce_original_ssa_bound")
emit=load(repository/"emit.py","ce_prepared_kernel_generator")
old=parser.functions(raw.decode());need(len(old)==3410,"all3410 parent functions")
need(not any(n.startswith(emit.PREFIX) for n in old),"new unique helper namespace")
for opcode in (63270,63271):
 need(('{"value":'+str(opcode)+'}') not in raw.decode(),"reserved opcode absent from complete parent")
core="\n".join(emit.generate_core()).encode();new=parser.functions(core.decode())
need(len(new)==9 and not(set(new)&set(old)),"nine wholly new HIA kernels")
for name,body in new.items():checker.check_function(name,body.encode())
external=parser.check_calls(old,dict(old,**new))
bounds={name:slots.highest_slot(body.encode()) for name,body in new.items()}
need(max(bounds.values())<=2047,"entire original SSA capacity")
with (root/"prepared-core.hepta").open("xb") as f:f.write(core)
compressed=gzip.compress(raw,compresslevel=9,mtime=0)
with (root/"aggregate.hepta.gz").open("xb") as f:f.write(compressed)
d=zlib.decompressobj(31);expanded=d.decompress(compressed)+d.flush()
need(d.eof and not d.unused_data and not d.unconsumed_tail and expanded==raw,"whole source gzip CRC EOF and exact bytes")
need(read(parent)==(raw,mode),"original complete parent unchanged")
for name,item in payload["files"].items():
 need(read(repository/name)[0]==item["content"].encode(),"all complete generator inputs unchanged")
report=dict(schema="heptatorch.class-index-ce.parent-transfer-core-prepare.v1",
 status="PASS_COMPLETE_PARENT_TRANSFER_AND_CORE_SOURCE_PREPARE",
 parent=dict(path=str(parent),**pin(raw),mode=mode),parent_functions=len(old),
 compressed=dict(path=str(root/"aggregate.hepta.gz"),**pin(compressed)),
 prepared_core=dict(path=str(root/"prepared-core.hepta"),**pin(core)),
 core_functions=len(new),all_new_source_pins={n:pin(b.encode()) for n,b in new.items()},
 highest_ssa_slots=bounds,original_ssa_limit=2047,unchanged_external_dependencies=external,
 original_source_inputs=files,complete_parent_unchanged=True,complete_generator_inputs_unchanged=True,
 public_dispatch_integrated=False,native_compilation_executed=False,numerically_qualified=False,
 full_pytorch_rewrite_complete=False)
blob=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode()
with (root/"report.json").open("xb") as f:f.write(blob)
print(json.dumps(dict(status=report["status"],parent=pin(raw),compressed=pin(compressed),
 core=pin(core),report=pin(blob),native_executed=False)),flush=True)
