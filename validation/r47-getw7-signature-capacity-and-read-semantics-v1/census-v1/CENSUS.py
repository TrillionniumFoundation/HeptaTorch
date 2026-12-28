import sys,json,re,types,pathlib,hashlib,os,stat,time,resource,signal,zlib,base64
resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(60)
P=pathlib.Path;q=json.loads(sys.argv[1]);root=P(q["root"]);root.mkdir(exist_ok=False);t=time.monotonic();seen={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(x):return {k:x[k]for k in("bytes","sha256")}
def read(p,e):
 p=P(p);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  s=os.fstat(f.fileno());assert stat.S_ISREG(s.st_mode)and s.st_nlink==1;b=f.read();z=os.fstat(f.fileno())
 fields=("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns");assert all(getattr(s,k)==getattr(z,k)==getattr(p.stat(),k)for k in fields)
 assert pin(b)==ident(e);seen[str(p)]={**pin(b),"physical":{k:getattr(z,k)for k in fields}}
 return b
def put(n,b):
 if not isinstance(b,bytes):b=(json.dumps(b,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 p=root/n
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
put("CENSUS.py",sys.argv[2].encode());put("INPUTS.json",sys.argv[1].encode())
base=P(q["basis"]);iraw=read(base/"STATIC_SOURCE_INDEX.original.json",q["index"]);I=json.loads(iraw);src=base/"candidate"/"source82"
builder=read(src/"tools/current_runtime/build.py",q["builder"]);M=types.ModuleType("_original_getter_capacity_builder");M.__file__=str(src/"tools/current_runtime/build.py");exec(compile(builder,M.__file__,"exec"),M.__dict__)
assert M.LIMITS==I["limits"]and M.LIMITS["functions"]==256
provider_name="tools/current_runtime/source/units/scan3920v1_00.hepta";provider=read(src/provider_name,I["source82"][provider_name]);pd=M.parse_source(provider,unit=True)
can=q["canonical"]["whole_utf8"].encode();assert pd["definitions"]["getw"]==can and set(("getw","object_address"))<=set(pd["exports"])
new_import=can.split(b"\n",1)[0].replace(b"entry(b0)",b"external()")+b"\n"
def declaration(raw,name):
 headers=[m for m in M.HEADER.finditer(raw)if m[1].decode()==name and m[5]==b"external()"]
 assert len(headers)==1;return headers[0].group(0)
def no_other_token(raw,name):
 return re.search(rb"(?<![A-Za-z_0-9])"+name.encode()+rb"(?![A-Za-z_0-9])",raw)is None
rows=[];changes={};owners={}
for row in q["rows"]:
 name=row["name"];owner=row["owner"];member="tools/current_runtime/source/units/"+owner+".hepta";raw=read(src/member,I["source82"][member]);assert pin(raw)==row["owner_source"]
 p=M.parse_source(raw,unit=True);old=row["whole_body"]["whole_utf8"].encode();assert p["definitions"][name]==old and pin(old)==row["whole_body"]["pin"]
 assert old.replace(("fn "+name+"(").encode(),b"fn getw(",1)==can
 assert len(p["signatures"])==256 and "getw"not in p["signatures"]and "object_address"in p["imports"]
 callers=sorted(n for n,calls in p["calls"].items()if "object_address"in calls);assert callers==sorted(row["old_object_address_callers"])
 unused=[]
 for n in p["imports"]:
  d=declaration(raw,n)
  if no_other_token(raw.replace(d,b"",1),n):unused.append(n)
 entry=dict(name=name,owner=owner,source=pin(raw),original_signatures=256,original_getw_absent=True,object_address_callers=callers,so_uget_existing_import="so_uget"in p["imports"],unused_original_imports=sorted(unused))
 if callers==[name]:
  body=("fn "+name+"(v0:mutbuf,v1:u64) -> (u64) effects(read,write,trap) entry(b0)\nblock b0(v0:mutbuf,v1:u64)\n  v2:u64 = call(v0,v1) {\"function\":\"getw\"}\n  ret(v2)\nend\n").encode()
  old_import=declaration(raw,"object_address");assert raw.count(old)==raw.count(old_import)==1
  middle=raw.replace(old,body,1);assert no_other_token(middle.replace(old_import,b"",1),"object_address")
  after=middle.replace(old_import,new_import,1);a=M.parse_source(after,unit=True)
  assert len(a["signatures"])==256 and set(a["signatures"])==(set(p["signatures"])-{"object_address"})|{"getw"}
  assert a["exports"]==p["exports"]and set(a["definitions"])==set(p["definitions"])and a["imports"]["getw"]==pd["signatures"]["getw"]
  for n in p["definitions"]:
   assert a["definitions"][n]==(body if n==name else p["definitions"][n])
   assert a["calls"][n]==({"getw"}if n==name else p["calls"][n])
  assert a["blocks"]==p["blocks"]-3 and a["instructions"]==p["instructions"]-13
  assert after.count(new_import)==after.count(body)==1
  assert after.replace(new_import,old_import,1).replace(body,old,1)==raw
  changes[name]=dict(owner=owner,before=dict(**pin(old),whole_utf8=old.decode()),after=dict(**pin(body),whole_utf8=body.decode()),removed_import=dict(**pin(old_import),whole_utf8=old_import.decode()),added_import=dict(**pin(new_import),whole_utf8=new_import.decode()),before_owner=pin(raw),after_owner=pin(after),all_other_owner_bytes_unchanged=True,original_import_has_no_remaining_lexical_occurrence=True,global_provider_before="scan3920v1_00",global_provider_after="scan3920v1_00",signatures_before=256,signatures_after=256)
  owners[owner]=dict(member=member,before=dict(**pin(raw),whole_utf8=raw.decode()),after=dict(**pin(after),whole_utf8=after.decode()))
  entry["forwarding_with_import_replacement_verified"]=True
 rows.append(entry)
assert set(changes)=={"r43_local_getw_scan3920v1_08","r43_local_getw_scan3920v1_21"}
spec=dict(schema="r47.getw2.signature-preserving-forwarders.v1",parent_source_index=q["index"],canonical=q["canonical"],functions=changes,original_limits=I["limits"],imports_removed=2,imports_added=2,functions_delta=0,instructions_delta=-26,blocks_delta=-6,all32_alias_census_retained=True,full64_SOURCE_executed=False,compiler_executed=False,native_executed=False,new_image_measurement=None)
spe=put("SPEC.json",spec);raw=(json.dumps(dict(schema="r47.getw2.complete-owner-source-inverse.v1",owners=owners),sort_keys=True,indent=2)+"\n").encode();packed=zlib.compress(raw,6);dd=zlib.decompressobj();assert dd.decompress(packed)+dd.flush()==raw and dd.eof and not dd.unused_data and not dd.unconsumed_tail
proof=put("COMPLETE_OWNER_INVERSE.json.zlib.b64",base64.b64encode(packed)+b"\n")
for p,e in list(seen.items()):read(p,e)
R=dict(schema="r47.getw7.signature-capacity-census.v1",status="PASS_TWO_SIGNATURE_PRESERVING_FORWARDER_CANDIDATES",rows=rows,spec=spe,proof=dict(transport=proof,compressed=pin(packed),decoded=pin(raw)),provider=pin(provider),all_inputs=seen,source_index=q["index"],candidate_units_structurally_checked=2,all_original_seven_units_read=True,functions_delta=0,instructions_delta=-26,blocks_delta=-6,original_limits=I["limits"],elapsed_seconds=time.monotonic()-t,full64_SOURCE_executed=False,models_executed=False,compiler_executed=False,native_executed=False,new_image_bytes=None,new_stack_bytes=None)
report=put("REPORT.json",R);print(json.dumps(dict(status=R["status"],report=report,spec=spe,proof=R["proof"]),sort_keys=True),flush=True)
