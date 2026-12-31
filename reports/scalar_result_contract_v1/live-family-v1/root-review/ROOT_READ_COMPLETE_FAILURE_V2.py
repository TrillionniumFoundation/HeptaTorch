"""Read every byte of the original failed Scalar live-family capture without native execution."""
from pathlib import Path
import ast,gzip,hashlib,io,json,os,resource,signal,stat,struct,time,zipfile,zlib
W=Path(__file__).resolve().parent
P=Path("/workspace/heptatorch-scalar-result-contract-v1/LIVE_FAMILY_V1_COMPLETE.zip")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def fields(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_uid,s.st_gid,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def save(p,v):
 raw=(json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
 with p.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 return pin(raw)
resource.setrlimit(resource.RLIMIT_CPU,(20,20));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));signal.alarm(30)
started=time.monotonic();cpu=time.process_time();before=P.lstat();assert stat.S_ISREG(before.st_mode)and before.st_nlink==1
census_raw=(W/"CENSUS.json").read_bytes()
assert pin(census_raw)==dict(bytes=47939,sha256="f49358df618f41dfffd48b217d8ba2505861d59ecc764c0a894758ba48d9a3eb")
census=json.loads(census_raw);raw=P.read_bytes();assert pin(raw)=={k:census["archive"][k]for k in("bytes","sha256")}
rows=[];captured={}
with zipfile.ZipFile(io.BytesIO(raw))as z:
 infos=z.infolist();assert len(infos)==135 and len({i.filename for i in infos})==135
 assert [i.filename for i in infos]==[r["path"]for r in census["members"]]
 for info,wanted in zip(infos,census["members"]):
  h=hashlib.sha256();g=hashlib.sha1(b"blob "+str(info.file_size).encode()+b"\0");crc=0;length=0
  with z.open(info)as f:
   while True:
    part=f.read(1048576)
    if not part:break
    length+=len(part);h.update(part);g.update(part);crc=zlib.crc32(part,crc)
   assert f.read()==b""
  assert length==info.file_size==wanted["bytes"]and info.compress_size==wanted["compressed_bytes"]and info.CRC==wanted["CRC32"]==(crc&0xffffffff)
  assert h.hexdigest()==wanted["sha256"]and g.hexdigest()==wanted["git_blob_sha"]
  rows.append(dict(path=info.filename,bytes=length,sha256=h.hexdigest(),git_blob_sha=g.hexdigest(),CRC32=crc&0xffffffff,whole_EOF=True))
 assert sum(r["bytes"]for r in rows)==73769129
 prefix="output/native/dtype5-rank5-family217/"
 frames=json.loads(z.read(prefix+"capture/frames.json"));transport=json.loads(z.read(prefix+"transport/transport.json"))
 assert len(frames)==20508==transport["frames"]==len(transport["rows"])and transport["exit_code"]==0 and transport["responses_before_stdin_eof"]is True
 assert transport["executable_sha256"]=="f16eca064f79e3a2cbb06361e2b08e77d5ab755cda1f448bcf1d6f31fed085ea"
 scalar_source=z.read("inputs/scalar-basis.py").decode();scalar_ast=ast.parse(scalar_source)
 new_ops=next(ast.literal_eval(n.value)for n in scalar_ast.body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=="NEW_OPS"for t in n.targets))
 assert tuple(new_ops)==(61102,61103,61104)
 parser_nodes=[n for n in scalar_ast.body if isinstance(n,ast.FunctionDef)and n.name in("need","parse")]
 assert [n.name for n in parser_nodes]==["need","parse"]
 parser_env=dict(struct=struct,NEW_OPS=new_ops);exec(compile(ast.Module(body=parser_nodes,type_ignores=[]),"<complete original Scalar response parser>","exec"),parser_env)
 transport_path="inputs/original-observer/family-basis/repository/tests/typed_view_vjp_common_v1/original/wire/owner_client.py"
 transport_source=z.read(transport_path).decode();transport_ast=ast.parse(transport_source);magics={}
 for n in transport_ast.body:
  if isinstance(n,ast.Assign):
   for t in n.targets:
    if isinstance(t,ast.Name)and t.id in("REQUEST_MAGIC","RESPONSE_MAGIC"):magics[t.id]=ast.literal_eval(n.value)
 assert magics==dict(REQUEST_MAGIC=b"HTOWNR01",RESPONSE_MAGIC=b"HTOWNS01")
 last={}
 for side,filename in (("request","requests.frames.bin"),("response","responses.frames.bin")):
  data=z.read(prefix+"transport/"+filename);offset=0
  for index,frame in enumerate(frames,1):
   assert frame["frame"]==index and offset+16<=len(data)
   magic,n=struct.unpack_from("<8sQ",data,offset);offset+=16
   assert magic==magics["REQUEST_MAGIC"if side=="request"else"RESPONSE_MAGIC"]
   assert n==frame[side]["bytes"]and offset+n<=len(data)
   body=data[offset:offset+n];offset+=n;assert pin(body)==frame[side]
   if side=="response":
    status,records=parser_env["parse"](body)
    expected_records=[dict(opcode=r["opcode"],error=r["error"],value=r["value"],payload_hex=r["payload"].hex())for r in records]
    assert status==frame["status"]and struct.unpack_from("<Q",body,16)[0]==frame["header_record_count"]and expected_records==frame["records"]
   tr=transport["rows"][index-1];assert tr["frame"]==index and tr["pid"]==transport["pid"]and tr["stdin_open"]is True and tr["response_bytes"]==frame["response"]["bytes"]
   last[side]=body
  assert offset==len(data)
 owner_cache={};endpoints=0
 for frame in frames:
  for side in("before","after"):
   owner=frame[side];archive=owner["archive"];name=prefix+"capture/"+archive["path"]
   if name not in owner_cache:
    compressed=z.read(name);assert pin(compressed)=={k:archive[k]for k in("bytes","sha256")}
    dec=zlib.decompressobj(31);body=dec.decompress(compressed,owner["raw"]["bytes"]+1)+dec.flush()
    assert dec.eof and not dec.unused_data and not dec.unconsumed_tail
    assert pin(body)==owner["raw"]
    owner_cache[name]=(pin(compressed),pin(body))
   compressed_pin,body_pin=owner_cache[name]
   assert compressed_pin=={k:archive[k]for k in("bytes","sha256")}and body_pin==owner["raw"]and owner["length"]==body_pin["bytes"]
   endpoints+=1
 assert endpoints==41016
 final=frames[-1];assert final["status"]==0 and final["header_record_count"]==1 and final["records"]==[dict(opcode=61102,error=0,value=6,payload_hex="")]
 assert len(last["request"])==96 and struct.unpack_from("<8Q",last["request"],32)==(61102,1,6,6,0,0,0,0)
 assert final["before"]["raw"]==final["after"]["raw"]and final["before"]["family"]==final["after"]["family"]==217
 original_plan=json.loads(z.read("inputs/original-observer/cases.json"))
 boundary=original_plan["protocol_boundaries"][-1]
 assert boundary==dict(id="unknown_opcode_61102",words=["61102","1","6","6","0","0","0","0"],declared_protocol=dict(status=4,records=0))
 original_report=json.loads(z.read("output/native/REPORT.json"));terminal=json.loads(z.read("output/TERMINAL.json"))
 assert original_report["status"]=="FAIL_COMPLETE_NATIVE_SCALAR_LIVE_FAMILIES"and original_report["native_executed"]is True and original_report["runtime_qualified"]is False
 assert terminal["returncode"]==1 and terminal["reaped"]is True and terminal["EOF"]==dict(stderr=True,stdout=True)
 assert original_report["families"][0]["counts"]==dict(matrix=7398,default_transitions=2304,default_mutation_rollbacks=2304,protocol_refusals=3696)
 final_boundary=dict(frame=final["frame"],complete_request_hex=last["request"].hex(),complete_response_hex=last["response"].hex(),complete_captured_frame=final,original_expected_boundary=boundary,all_original_Owner_bytes_equal=True)
after=P.lstat();assert fields(before)==fields(after)
report=dict(schema="heptatorch.scalar-result.root-complete-failed-live-family-readback.v2",status="PASS_COMPLETE_READONLY_CAPTURE_AND_EXACT_BOUNDARY_MISMATCH",
 resource=dict(cpu_seconds=20,alarm_seconds=30,address_space_bytes=1073741824),archive=pin(raw),archive_stat_before=fields(before),archive_stat_after=fields(after),
 complete_member_census_pin=pin(census_raw),member_count=len(rows),decoded_bytes=sum(r["bytes"]for r in rows),all_full_member_CRC_SHA256_GitSHA_EOF=True,members=rows,
 actual_native_run_inherited_from_capture=True,new_native_executed=False,new_Torch_executed=False,complete_frames=len(frames),complete_raw_requests_and_responses_matched=True,all_complete_responses_reparsed_with_original_Scalar_parser=True,original_transport_module=dict(path=transport_path,**pin(transport_source.encode())),original_Scalar_parser_source=pin(scalar_source.encode()),complete_Owner_endpoints=endpoints,unique_complete_Owner_contents=len(owner_cache),
 exact_failed_boundary=final_boundary,original_native_exit_code=transport["exit_code"],original_observer_exit_code=terminal["returncode"],original_runtime_qualified=False,
 complete_Scalar_population=original_report["families"][0]["counts"],elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,maxrss_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
signal.alarm(0);p=save(W/"ROOT_FULL_READBACK_V2.json",report)
print(json.dumps(dict(status=report["status"],members=len(rows),frames=len(frames),Owner_endpoints=endpoints,unique_Owner_contents=len(owner_cache),elapsed_seconds=report["elapsed_seconds"],report=p)))
