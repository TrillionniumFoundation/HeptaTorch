"""Read the complete frozen getw32 composition archive without running native code."""
import sys,json,os,stat,pathlib,hashlib,zlib,base64,time,types,resource,signal
resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(60)
ROOT=pathlib.Path(__file__).resolve().parent;start=time.monotonic()
def need(v,m):
 if not v:raise AssertionError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def unique(rows):
 out={}
 for k,v in rows:need(k not in out,"duplicate key");out[k]=v
 return out
def parse(raw):return json.loads(raw,object_pairs_hook=unique)
def read(name,e):
 p=ROOT/name;need(not pathlib.Path(name).is_absolute()and".."not in pathlib.Path(name).parts,"relative member")
 need(not any(v.is_symlink()for v in(p,*p.parents)),"regular member path")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link member");raw=f.read();z=os.fstat(f.fileno())
 keys=("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")
 need(all(getattr(a,k)==getattr(z,k)==getattr(p.stat(),k)for k in keys),"stable member")
 need(pin(raw)==ident(e),"whole member "+name);return raw
M=parse(read("ARCHIVE_MANIFEST.json",dict(bytes=26684,sha256="563a4f4b905e36247944fb34ff9aca1ac845dd4d65de574c53c407e7835115a0")))
T=parse(read("DELIVERY_PARTS.json",dict(bytes=1109,sha256="18e30403234c5a78e1893ab2e9519e0fbfa50187abed48bdb5744b146ffb0bd8")))
need(len(T["parts"])==4 and len(M["archive"]["parts"])==66,"whole unchanged transport")
chunks=[];offset=0
for i,e in enumerate(T["parts"]):
 need(e["name"]=="archive/part-%02d.b64"%i and e["offset"]==offset,"ordered transport fragments")
 raw=read(e["name"],e);chunks.append(raw);offset+=len(raw)
transport=b"".join(chunks);need(pin(transport)==T["transport"]==M["archive"]["transport"],"whole transport identity")
def unpack(transport,compressed,decoded):
 need(transport.endswith(b"\n"),"final base64 newline");packed=base64.b64decode(transport[:-1],validate=True)
 need(base64.b64encode(packed)+b"\n"==transport and pin(packed)==compressed,"strict base64 and compressed identity")
 d=zlib.decompressobj();raw=d.decompress(packed)+d.flush()
 need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==decoded,"complete exact decompression");return raw
bundle=parse(unpack(transport,M["archive"]["compressed"],M["archive"]["decoded"]));F=bundle["files"]
need(len(F)==M["members"]==39 and set(F)==set(M["files"]),"all39 original members")
for n,e in F.items():need(pin(e["whole_utf8"].encode())==ident(e)==ident(M["files"][n]),"whole original bytes "+n)
def raw(n):return F[n]["whole_utf8"].encode()
def js(n):return parse(raw(n))
def inverse(n,left="before",right="after",whole_left=None,whole_right=None):
 x=js(n)
 before=x[whole_left]if whole_left else x[left]["whole_utf8"]
 after=x[whole_right]if whole_right else x[right]["whole_utf8"]
 need(pin(before.encode())==ident(x[left])and pin(after.encode())==ident(x[right]),"inverse endpoints "+n)
 value=before
 for e in x.get("edits",[]):
  a=e["before_utf8"];b=e["after_utf8"];need(value.count(a)==1,"unique inverse edit");value=value.replace(a,b,1)
 if"edits"in x:need(value==after,"whole forward inverse")
 value=after
 for e in reversed(x.get("edits",[])):
  a=e["before_utf8"];b=e["after_utf8"];need(value.count(b)==1,"unique inverse reverse");value=value.replace(b,a,1)
 if"edits"in x:need(value==before,"whole reverse inverse")
 return before.encode(),after.encode()
old25,new25=inverse("controls/TRANSFORM25_OPTIMIZATION_INVERSE.json",whole_left="whole_before_utf8",whole_right="whole_after_utf8")
need(new25==raw("v2/TRANSFORM25.py")and old25==raw("v1/TRANSFORM25.py"),"complete transform endpoints")
oldctl,newctl=inverse("controls/V2_OBSERVATION_INVERSE.json",whole_left="whole_before_utf8",whole_right="whole_after_utf8")
need(oldctl==raw("v1/CENSUS.py")and newctl==raw("v2/CENSUS.py"),"complete controller endpoints")
v1before,v1after=inverse("controls/V1_CENSUS_DERIVATION.json",whole_left="whole_before",whole_right="whole_after")
need(v1after==oldctl,"V1 whole predecessor retained")
def module(name,body):
 m=types.ModuleType(name);m.__file__=name+".py";exec(compile(body,m.__file__,"exec"),m.__dict__);return m
A=module("getw25_single_pass",raw("v2/TRANSFORM25.py"));B=module("getw7_frozen",raw("v2/TRANSFORM7.py"))
s25=A.validate_spec(raw("v2/SPEC25.json"));s7=B.validate_spec(raw("v2/SPEC7.json"));need(raw("v2/SPEC.json")==raw("v2/SPEC7.json"),"unchanged7 spec")
q=js("v2/INPUTS.json");runtime32=raw("v2/runtime32.hepta");need(pin(runtime32)==dict(bytes=15627348,sha256="9a7ad540cbfd7c338be8249ae9663ccb3968e232568f787d0c5b594eee05e54a"),"full aggregate")
runtime25,_=B.apply_runtime(runtime32,s7,reverse=True);need(pin(runtime25)==ident(q["actual25_runtime"]),"actual25 complete predecessor")
parent,_=A.apply_bodies(runtime25,s25,reverse=True);need(pin(parent)==dict(bytes=15647368,sha256="bf6be1bf0acfd26708fc56c932653fb370f060433830b2c1747cdf60d8c639ff"),"full original ef9b runtime")
p25,_=A.apply_bodies(parent,s25);p32,_=B.apply_runtime(p25,s7);need(p25==runtime25 and p32==runtime32,"whole forward roundtrip")
p7,_=B.apply_runtime(parent,s7);p32b,_=A.apply_bodies(p7,s25);need(p32b==runtime32,"whole alternate order")
pr=M["whole_seven_owner_inverse"];proof=parse(unpack(read("COMPLETE_OWNER_INVERSE.json.zlib.b64",pr["file"]),pr["compressed"],pr["decoded"]))
need(len(proof["owners"])==7,"all seven complete owners")
for owner,e in proof["owners"].items():
 before=e["before"]["whole_utf8"].encode();after=e["after"]["whole_utf8"].encode()
 need(pin(before)==ident(e["before"])and pin(after)==ident(e["after"]),"complete owner pins")
 need(B.apply_unit(before,owner,s7)==after and B.apply_unit(after,owner,s7,reverse=True)==before,"complete owner forward/reverse")
actual=js("v2-actual/ACTUAL.json");report=js("v2/REPORT.json");request=js("v2-actual/REQUEST.json")
need(actual["exit_code"]==0 and actual["output_complete"]and not actual["timed_out"],"original completed process")
need(actual["original_child_limits"]==dict(cpu_seconds=15,address_space_bytes=536870912,wall_seconds=60),"original composition budget")
need(request["code_utf8"].encode()==raw("v2/CENSUS.py")and"".join(request["input_chunks"]).encode()==raw("v2/INPUTS.json"),"actual controller and input")
for name in("stdout.log","stderr.log"):need(pin(raw("v2-actual/"+name))==ident(actual["streams"][name]),"whole original streams")
need(report["status"]=="PASS_GETW32_AGGREGATE_COMPOSITION_AND_SEVEN_UNIT_TRANSFORM"and report["all32_aggregate_edits_commute_and_invert"],"original scope")
need(js("v1-inventory/REPORT.json")["original_exit_code"]==-9,"original incomplete V1 retained")
result=dict(schema="r47.getw32.default-offline-reader-actual.v1",status="PASS_COMPLETE_ARCHIVE_AND_WHOLE_SOURCE_INVERSES_ONLY",archive_members=39,transport_fragments=4,original_transport_fragments=66,whole_aggregate_bytes=pin(runtime32),whole_parent_bytes=pin(parent),all32_forward_inverse_and_alternate_order=True,all7_whole_owner_inverses=True,original_execution_rerun=False,full110_candidate_executed=False,full_SOURCE_admission=None,compiler_executed=False,native_executed=False,elapsed_seconds=time.monotonic()-start,pid=os.getpid(),limits=dict(cpu_seconds=15,address_space_bytes=536870912,alarm_seconds=60),original_v1_remains_incomplete=True)
out=(json.dumps(result,sort_keys=True,indent=2)+"\n").encode()
with(ROOT/"DEFAULT_READER_ACTUAL.json").open("xb")as f:f.write(out);f.flush();os.fsync(f.fileno())
need((ROOT/"DEFAULT_READER_ACTUAL.json").read_bytes()==out,"reader report")
print(json.dumps(dict(report=pin(out),**result),sort_keys=True),flush=True)
