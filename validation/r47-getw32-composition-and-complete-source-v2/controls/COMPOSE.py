import sys,json,re,types,pathlib,hashlib,os,stat,time,resource,signal,zlib,base64
resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(60)
P=pathlib.Path;q=json.loads("".join(sys.argv[1:-1]));root=P(q["root"]);root.mkdir(exist_ok=False);t=time.monotonic();seen={}
def phase(name):print(json.dumps(dict(phase=name,elapsed_seconds=time.monotonic()-t,cpu_seconds=time.process_time()),sort_keys=True),flush=True)
phase("started")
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
put("CENSUS.py",sys.argv[-1].encode());put("INPUTS.json","".join(sys.argv[1:-1]).encode())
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
runtime=read(src/"tools/current_runtime/source/runtime.hepta",I["source82"]["tools/current_runtime/source/runtime.hepta"])
dependencies={}
for k,e in q["dependencies"].items():
 name=e["name"];pattern=rb"^fn "+name.encode()+rb"\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) entry\([^\n]*\)\n.*?^end\n"
 ms=list(re.finditer(pattern,runtime,re.M|re.S));assert len(ms)==1
 whole=ms[0].group(0);assert whole==e["whole_utf8"].encode()and pin(whole)==e["pin"];dependencies[name]=e
assert set(dependencies)=={"object_address","so_data_base","so_uget"}
def import_fixed(name,e):
 body=e["whole_utf8"].encode();assert pin(body)==ident(e);put(name+".py",body);m=types.ModuleType(name);m.__file__=str(root/(name+".py"));exec(compile(body,m.__file__,"exec"),m.__dict__);return m
T25=import_fixed("TRANSFORM25",q["transform25"]);T7=import_fixed("TRANSFORM7",q["transform7"])
s25=q["spec25"]["whole_utf8"].encode();assert pin(s25)==ident(q["spec25"]);put("SPEC25.json",s25);S25=T25.validate_spec(s25)
s7=read(q["spec7"]["path"],q["spec7"]);put("SPEC7.json",s7);S7=T7.validate_spec(s7)
assert set(S25["functions"]).isdisjoint(S7["functions"])and set(S25["owners"]).isdisjoint(e["owner"]for e in S7["functions"].values())
assert {e["name"]for e in S25["kept_aliases"]}==set(S7["functions"])
phase("complete_original_inputs_and_specs")
runtime25,forward25=T25.apply_bodies(runtime,S25);assert pin(runtime25)==ident(q["actual25_runtime"])
phase("forward25")
runtime32,forward7=T7.apply_runtime(runtime25,S7)
phase("forward32")
runtime7,alternate7=T7.apply_runtime(runtime,S7);alternate32,alternate25=T25.apply_bodies(runtime7,S25);assert alternate32==runtime32
phase("alternate_order_exact")
restored25,reverse7=T7.apply_runtime(runtime32,S7,reverse=True);assert restored25==runtime25
restored0,reverse25=T25.apply_bodies(restored25,S25,reverse=True);assert restored0==runtime
projected,projection=T7.model_projection(runtime32,S7);assert projected==runtime25
phase("all_complete_inverse_and_projection")
p0=M.parse_source(runtime);p32=M.parse_source(runtime32);selected=set(S25["functions"])|set(S7["functions"])
assert len(selected)==32 and p0["signatures"]==p32["signatures"]and set(p0["definitions"])==set(p32["definitions"])
assert (p32["functions"],p32["blocks"],p32["instructions"])==(4459,44228,210797)
for name,whole in p0["definitions"].items():
 expected=S25["functions"][name]["after_utf8"].encode()if name in S25["functions"]else S7["functions"][name]["after"]["whole_utf8"].encode()if name in S7["functions"]else whole
 assert p32["definitions"][name]==expected
phase("both_complete_runtime_parses")
runtime32_entry=put("runtime32.hepta",runtime32)
composition=put("COMPLETE_COMPOSITION_PROOF.json",dict(schema="r47.getw32.aggregate-composition.v1",original_runtime=pin(runtime),actual25_index=q["actual25_index"],actual25_runtime=pin(runtime25),runtime32=runtime32_entry,forward25=forward25,forward7=forward7,alternate7=alternate7,alternate25=alternate25,reverse7=reverse7,reverse25=reverse25,model_projection=projection,all_other4427_function_bodies_unchanged=True,component_owners_disjoint=True,full110_candidate_executed=False,original64_SOURCE_executed=False,compiler_executed=False,native_executed=False))
rows=[];changes={};owners={}
for row in q["rows"]:
 phase("unit/"+row["owner"])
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
 removed="object_address"if callers==[name]else("rankn_minmax_command"if owner=="scan3920v1_23"else None)
 if removed is not None:
  body=("fn "+name+"(v0:mutbuf,v1:u64) -> (u64) effects(read,write,trap) entry(b0)\nblock b0(v0:mutbuf,v1:u64)\n  v2:u64 = call(v0,v1) {\"function\":\"getw\"}\n  ret(v2)\nend\n").encode()
  old_import=declaration(raw,removed);assert raw.count(old)==raw.count(old_import)==1
  middle=raw.replace(old,body,1);assert no_other_token(middle.replace(old_import,b"",1),removed)
  after=middle.replace(old_import,new_import,1);expected_imports=(set(p["imports"])-{removed})|{"getw"};callset={"getw"};delta=-13
 else:
  assert "so_uget"in p["imports"]and p["imports"]["so_uget"]==p["imports"]["object_address"]
  body=("fn "+name+"(v0:mutbuf,v1:u64) -> (u64) effects(read,write,trap) entry(b0)\nblock b0(v0:mutbuf,v1:u64)\n  v2:u64 = call(v0,v1) {\"function\":\"object_address\"}\n  v3:u64 = const() {\"value\":139264}\n  v4:u64 = int.sub.wrap(v2,v3)\n  v5:u64 = call(v0,v4) {\"function\":\"so_uget\"}\n  ret(v5)\nend\n").encode()
  assert raw.count(old)==1;old_import=None;after=raw.replace(old,body,1);expected_imports=set(p["imports"]);callset={"object_address","so_uget"};delta=-10
 assert T7.apply_unit(raw,owner,S7)==after and T7.apply_unit(after,owner,S7,reverse=True)==raw
 a=M.parse_source(after,unit=True)
 assert len(a["signatures"])==256 and set(a["imports"])==expected_imports
 assert set(a["signatures"])==(set(p["signatures"])-({removed}if removed else set()))|({"getw"}if removed else set())
 assert a["exports"]==p["exports"]and set(a["definitions"])==set(p["definitions"])
 for n in a["imports"]:assert a["imports"][n]==(pd["signatures"]["getw"]if n=="getw"else p["imports"][n])
 for n in p["definitions"]:
  assert a["definitions"][n]==(body if n==name else p["definitions"][n])
  assert a["calls"][n]==(callset if n==name else p["calls"][n])
 assert a["blocks"]==p["blocks"]-3 and a["instructions"]==p["instructions"]+delta
 assert after.count(body)==1;restored=after
 if removed:
  assert after.count(new_import)==1;restored=restored.replace(new_import,old_import,1)
 assert restored.replace(body,old,1)==raw
 changes[name]=dict(owner=owner,kind="canonical_getw_forwarder"if removed else"existing_owner_reader_offset_forwarder",before=dict(**pin(old),whole_utf8=old.decode()),after=dict(**pin(body),whole_utf8=body.decode()),removed_import=None if old_import is None else dict(**pin(old_import),whole_utf8=old_import.decode()),added_import=None if removed is None else dict(**pin(new_import),whole_utf8=new_import.decode()),before_owner=pin(raw),after_owner=pin(after),all_other_owner_bytes_unchanged=True,removed_import_has_no_remaining_lexical_occurrence=removed is not None,signatures_before=256,signatures_after=256,instructions_delta=delta,blocks_delta=-3,functions_delta=0,additional_external_call_instructions=0 if removed else 1)
 owners[owner]=dict(member=member,before=dict(**pin(raw),whole_utf8=raw.decode()),after=dict(**pin(after),whole_utf8=after.decode()))
 entry["candidate_structural_inverse_verified"]=True;entry["removed_import"]=removed;entry["candidate_kind"]=changes[name]["kind"]
 rows.append(entry)
assert set(changes)=={r["name"]for r in q["rows"]}and len(changes)==7
direct=[n for n,e in changes.items()if e["kind"]=="canonical_getw_forwarder"];offset=[n for n,e in changes.items()if e["kind"]=="existing_owner_reader_offset_forwarder"]
assert len(direct)==3 and len(offset)==4 and sum(e["instructions_delta"]for e in changes.values())==-79
spec=dict(schema="r47.getw7.signature-preserving-forwarders.v2",parent_source_index=q["index"],canonical=q["canonical"],functions=changes,dependencies=dependencies,original_limits=I["limits"],imports_removed=3,imports_added=3,functions_delta=0,instructions_delta=-79,blocks_delta=-21,additional_external_call_instructions=4,all32_alias_census_retained=True,full64_SOURCE_executed=False,semantic_models_executed=False,compiler_executed=False,native_executed=False,new_image_measurement=None)
spe=put("SPEC.json",spec);assert ident(spe)==ident(q["spec7"]);raw=(json.dumps(dict(schema="r47.getw7.complete-owner-source-inverse.v2",owners=owners),sort_keys=True,indent=2)+"\n").encode();packed=zlib.compress(raw,6);dd=zlib.decompressobj();assert dd.decompress(packed)+dd.flush()==raw and dd.eof and not dd.unused_data and not dd.unconsumed_tail
proof=put("COMPLETE_OWNER_INVERSE.json.zlib.b64",base64.b64encode(packed)+b"\n")
for p,e in list(seen.items()):read(p,e)
R=dict(schema="r47.getw7.signature-capacity-census.v2",status="PASS_GETW32_AGGREGATE_COMPOSITION_AND_SEVEN_UNIT_TRANSFORM",rows=rows,spec=spe,proof=dict(transport=proof,compressed=pin(packed),decoded=pin(raw)),provider=pin(provider),all_inputs=seen,source_index=q["index"],candidate_units_structurally_checked=7,all_original_seven_units_read=True,functions_delta=0,instructions_delta=-79,blocks_delta=-21,additional_external_call_instructions=4,original_limits=I["limits"],elapsed_seconds=time.monotonic()-t,full64_SOURCE_executed=False,models_executed=False,compiler_executed=False,native_executed=False,new_image_bytes=None,new_stack_bytes=None)
R.update(schema="r47.getw32.aggregate-composition-report.v1",runtime32=runtime32_entry,composition=composition,actual25_index=q["actual25_index"],actual25_runtime=q["actual25_runtime"],runtime32_counts=dict(functions=4459,blocks=44228,instructions=210797),all_other4427_function_bodies_unchanged=True,all32_aggregate_edits_commute_and_invert=True,all7_unit_transform_complete_inverses=True,full110_candidate_executed=False)
R["transform25_complete_inverse"]=put("TRANSFORM25_COMPLETE_INVERSE.json",q["transform25_inverse"]["whole_utf8"].encode());assert ident(R["transform25_complete_inverse"])==ident(q["transform25_inverse"])
R["controller_version"]="v2_single_pass_header_and_span_assembly"
phase("complete_all_checks")
report=put("REPORT.json",R);print(json.dumps(dict(status=R["status"],report=report,spec=spe,proof=R["proof"]),sort_keys=True),flush=True)
