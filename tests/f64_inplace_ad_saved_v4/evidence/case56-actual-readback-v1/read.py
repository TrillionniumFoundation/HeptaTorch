#!/usr/bin/env python3
"""Pure complete case56 raw decoding. No native or Torch execution and no calculated tensor expectation."""
import ast,base64,gzip,hashlib,itertools,json,lzma,math,resource,struct,time,types
from pathlib import Path
D=Path("/tmp/HeptaTorch-f64-case56-actual-readback-v3")
PINS={"original_half_native.py":{"bytes":29406,"sha256":"9c2cd19a5bb04eaa037f5905a52bce2dcc31042101f72d07e71205745160a14f"},"original_table_model.py":{"bytes":11341,"sha256":"d79fd3fe4fea78da37b314f3176a24ae3616f355f503f7c39e8c42bbc6dd076f"},"original_model.py":{"bytes":10843,"sha256":"ca746215f57d97123967f52c61a9ebbfd1cf0e5bc147cbc48e64a0b2fc67da76"},"original_protocol.py":{"bytes":4215,"sha256":"7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9"}}
def need(ok,why):
 if not ok:raise ValueError(why)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def identity(raw):return dict(bytes=len(raw),sha256=sha(raw))
def extract(filename,names,environment):
 raw=(D/filename).read_bytes();need(identity(raw)==PINS[filename],"complete immutable original decoder source")
 tree=ast.parse(raw);found={}
 for node in tree.body:
  if isinstance(node,(ast.FunctionDef,ast.ClassDef)) and node.name in names:
   text=ast.get_source_segment(raw.decode(),node);found[node.name]=dict(source=text,**identity(text.encode()))
   exec(compile(text,str(D/filename)+":"+node.name,"exec",dont_inherit=True,optimize=0),environment)
 need(set(found)==set(names),"all complete requested original function/class bodies")
 return found
start=time.monotonic()
environment=dict(struct=struct,itertools=itertools,math=math,BASE=139264,MASK=(1<<64)-1,require=need,binding=types.SimpleNamespace(need=need))
sources={}
sources.update(extract("original_half_native.py",["Memory","split_frames"],environment))
sources.update(extract("original_table_model.py",["indexed","live_rows"],environment))
sources.update(extract("original_model.py",["geometry"],environment))
sources.update(extract("original_protocol.py",["parse"],environment))
transfers={}
for name in ("owner","request","response"):
 item=json.loads((D/(name+"-transfer.json")).read_bytes())
 raw=base64.b64decode(item["data_base64"],validate=True)
 need(item["offset"]==0 and item["eof"] is True and item["next_offset"]==item["size"]==len(raw) and sha(raw)==item["chunk_sha256"],"full original version-bound transfer")
 transfers[name]=dict(original_path=item["path"],immutable_read_version=item["version"],**identity(raw))
 (D/(name+(".xz" if name=="owner" else ".frames.bin"))).write_bytes(raw)
decoder=lzma.LZMADecompressor()
owner=decoder.decompress((D/"owner.xz").read_bytes(),max_length=(1<<20)+1)
ledger=json.loads((D/"owners.json").read_bytes())
need(decoder.eof and not decoder.unused_data and len(owner)==699024 and sha(owner)=="e4dc36c8dd5ab4db0b69ecdb814869e048a6648a6f3fb470ae01ebf31dbfc1ad","all complete actual Owner bytes and XZ CRC/EOF")
need(len(ledger)==169 and ledger[-1]["frame"]==55 and ledger[-1]["length"]==len(owner) and ledger[-1]["sha256"]==sha(owner),"last original full Owner ledger entry")
requests=environment["split_frames"]((D/"request.frames.bin").read_bytes(),b"HTOWNR01")
responses=environment["split_frames"]((D/"response.frames.bin").read_bytes(),b"HTOWNS01")
need(len(requests)==len(responses)==55,"every complete original physical frame")
header=struct.unpack_from("<8s3Q",requests[-1]);command=struct.unpack_from("<8Q",requests[-1],32)
need(header==(b"HTORCH03",1,len(requests[-1]),0) and command[0]==57,"last complete successful backward request")
status,records=environment["parse"](responses[-1])
need(status==0 and len(records)==1 and records[0]["opcode"]==57,"real backward response succeeded")
memory=environment["Memory"](owner);indexed=environment["indexed"];geometry=environment["geometry"]
target=memory.node(command[1]);need(target[5]==3 and target[72]==4,"the actual target is F64 mul")
leaf=indexed(memory,target[6]);constant=indexed(memory,target[7])
need(leaf[5]==0 and leaf[4]==1 and leaf[72]==4 and constant[5]==0 and constant[4]==0,"real graph parent roles")
selected={"leaf":leaf,"target":target,"constant":constant}
for name,node in (("leaf",leaf),("target",target)):
 need(node[45]==1 and node[48]>0,"actual first backward gradient is bound")
 selected[name+"_gradient"]=indexed(memory,node[48])
reference=Path("/workspace/scratch/d5c0a953b5f8/f64-saved105-reference-local-analysis-v1/restored/actual105/reference/observations.jsonl.gz")
reference_raw=reference.read_bytes();need(sha(reference_raw)=="615acf6ace6c5d3ecf64bc4d4bbdf74e3e7961c2d211db06572fd72d331fa85e","all complete original actual105 reference bytes")
rows=[json.loads(line) for line in gzip.decompress(reference_raw).splitlines()]
need(len(rows)==105 and rows[56]["id"]=="core/rank4_offset/mul/none","the exact original case56")
actual=rows[56];event=actual["results"][0]
need(event["action"]=="backward0" and event["status"]=="success","the actual first reference backward")
native={name:dict(descriptor84=list(node),snapshot=geometry(memory,node),tensor_row8=list(memory.row(1,node[24])),storage_row8=list(memory.row(2,node[27])),version_row8=list(memory.row(3,node[28]))) for name,node in selected.items()}
comparisons={}
for name in ("leaf","target","leaf_gradient","target_gradient"):
 expected=event["after"][name]["snapshot"]
 observed=native[name]["snapshot"]
 comparisons[name]=dict(equal=observed==expected,differences={key:dict(native=observed[key],actual_reference=expected[key]) for key in expected if observed[key]!=expected[key]},entire_actual_reference=expected,complete_native_snapshot=observed)
allrows={str(kind):{str(token):list(words) for token,words in environment["live_rows"](memory,kind).items()} for kind in range(1,9)}
report=dict(schema="heptatorch.f64-saved105.case56-complete-raw-readback.v1",status="PASS_COMPLETE_ACTUAL_RAW_DECODE_WITH_DIFFERENCES",transfers=transfers,original_complete_sources=PINS,complete_original_functions=sources,reference=identity(reference_raw),case_id=actual["id"],case_index=56,last_frame=55,all_frames=55,owner_reads=169,owner=identity(owner),last_request=list(command),last_response_status=status,last_response_records=[dict(opcode=r["opcode"],value=r["value"],payload_hex=r["payload"].hex()) for r in records],selected_actual_objects=native,all_eight_live_tables=allrows,comparisons=comparisons,actual_reference_first_event=event,original_native_status="FAIL_73_PASS_32_FAIL",native_executed=False,Torch_executed=False,full_numerical_qualification_claimed=False,elapsed_seconds=time.monotonic()-start,peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024)
raw=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode();(D/"report.json").write_bytes(raw)
print(json.dumps(dict(status=report["status"],report=dict(path=str(D/"report.json"),**identity(raw)),differences={k:v["differences"] for k,v in comparisons.items()},elapsed_seconds=report["elapsed_seconds"],peak_rss_bytes=report["peak_rss_bytes"])))
