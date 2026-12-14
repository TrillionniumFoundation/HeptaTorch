#!/usr/bin/env python3
"""Independently bind all retained old15356 bytes, frames and Owner captures; no numerical replay."""
from pathlib import Path
import base64,hashlib,json,stat,struct,zlib

ROOT=Path("/dev/shm/scope_seal15356_verify_v169")
OUT=Path("/workspace/scratch/96be4b2d4f31/root_resume_v195/old15356-root-review.json")
def need(v,m):
    if not v: raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def load(name,pin=None):
    p=ROOT/name
    need(p.is_file()and not p.is_symlink()and p.stat().st_nlink==1,"regular local retained input")
    b=p.read_bytes()
    if pin:need(sha(b)==pin,"whole original pin "+name)
    return b
idx=json.loads(load("index.json","4d9cbce950838b5b8012bb4923252d8c776391707647e13773c0012b6b9d63bf"))
seal=json.loads(load("seal-report.json","60d4f38f58a1fea56abb96369b9ffdd870db9bff21368d1eb35e287922724b74"))
need(len(idx["chunks"])==76,"all76 original transport parts")
pieces=[]
for number,row in enumerate(idx["chunks"]):
    need(row["name"]=="part-%04d.b64"%number,"complete ordered original part names")
    encoded=load("parts/"+row["name"])
    need(len(encoded)==row["base64_bytes"]and sha(encoded)==row["base64_sha256"],"entire original base64 part")
    raw=base64.b64decode(encoded,validate=True)
    need(len(raw)==row["bytes"]and sha(raw)==row["sha256"],"complete original decoded part")
    pieces.append(raw)
packed=b"".join(pieces)
need(len(packed)==idx["compressed_bytes"]==3402163 and sha(packed)==idx["compressed_sha256"]=="3a7026c0cd747c958de87e50a9d1642009427ecee1045ccc0acfcd77553a20be","whole original compressed stream")
need(idx["source_bytes"]==20821289,"exact bounded whole bundle extent")
decoder=zlib.decompressobj()
body=decoder.decompress(packed,idx["source_bytes"]+1)
need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and decoder.flush()==b"","exact single whole zlib stream")
need(len(body)==idx["source_bytes"]and sha(body)==idx["source_sha256"]=="7fcfc130ceb6de41fa48165683378363815b4b44ec7f5efe9f2e9ef244e47872"and git(body)==idx["source_git_blob_sha1"]=="00d2ce941cdcdf5122f4cae14d2569badadf3161","complete original bundle bytes")
bundle=json.loads(body)
need(bundle["original_native_job"]=="1a271915981-10ced-15356"and bundle["total_files"]==1182 and bundle["original_record_files"]==1180,"exact original job and source census")
need(len(bundle["directories"])==145,"all145 original directory records")
need(bundle["original_native_record_directory_read_only"]is True and all(bundle[k]is False for k in("SOURCE_or_cold_executed","Torch_executed","numerical_qualification_transferred","product_native_executed")),"transport only")
data={};meta={};root=ROOT/"restored/records"
for row in bundle["files"]:
    name=row["path"];rel=Path(name)
    need(not rel.is_absolute()and".."not in rel.parts and str(rel)==name and name not in data,"unique normalized original relative file")
    need(row["encoding"]=="base64"and row["source_path"]==bundle["source_root"]+"/"+name,"complete original file location")
    b=base64.b64decode(row["data_base64"],validate=True)
    need(len(b)==row["bytes"]and sha(b)==row["sha256"]and git(b)==row["git_blob_sha1"],"entire original member bytes")
    actual=root/rel
    need(actual.is_file()and not actual.is_symlink()and actual.stat().st_nlink==1 and stat.S_IMODE(actual.stat().st_mode)==row["source_mode"]and actual.read_bytes()==b,"all local retained bytes and original modes")
    identity=row["physical_identity"]
    need(len(identity)==7 and all(type(x)is int for x in identity)and identity[3]==len(b)and stat.S_IMODE(identity[2])==row["source_mode"]and stat.S_ISREG(identity[2])and identity[6]==1,"whole original file identity integers")
    data[name]=b;meta[name]=row
need(len(data)==1182 and sum(map(len,data.values()))==14971590==seal["exported_bytes"]==seal["restored_bytes"],"all exported complete bytes")
need({p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==set(data),"no omitted or additional retained files")
census=json.loads(data["records.json"])["files"]
need(len(census)==1180 and set(census)==set(data)-{"records.json","report.json"}and sum(len(data[n])for n in census)==14514756,"all1180 original recorded members")
need(sha(data["records.json"])==bundle["original_records_sha256"]==seal["original_records_sha256"]=="e97f06234e384260302b4106367c72581f61b3f63a74ac1e00044605ad98c897","whole original native record census")
for name,row in census.items():
    b=data[name];m=meta[name];i=m["physical_identity"]
    need(row["bytes"]==len(b)and row["sha256"]==sha(b)and row["mode"]==m["source_mode"]and row["physical_metadata"]==[i[0],i[1],i[3],i[2],i[4],i[5],i[6]],"every original native census row and exact integers")
need(sha(data["report.json"])==bundle["original_report_sha256"]==seal["original_report_sha256"]=="63defd5d4e4eecd08a6e47ac0d26e50840583143bada0967a8f0e341319d1649","whole original native report")
report=json.loads(data["report.json"])
need(report["source_sha256"]=="69caa8db34ff3719730d3cc7a748e6dc9aa1964a4820b0ca764d6b3b4c64d93c"and report["native_sha256"]=="144944237dbf54b72f8787ba42a1e3030c5c4a9dd20a157765aee24bffded03d","old exact candidate only")
need(report["records_sha256"]==sha(data["records.json"])and report["actual_sha256"]==sha(data["actual.jsonl"])and report["record_files"]==1180,"whole original report evidence binding")
def frames(raw,magic):
    off=0;out=[]
    while off<len(raw):
        need(off+16<=len(raw),"complete frame header")
        marker,size=struct.unpack_from("<8sQ",raw,off);off+=16
        need(marker==magic and size<=1048576 and off+size<=len(raw),"bounded original frame")
        out.append(raw[off:off+size]);off+=size
    need(off==len(raw),"whole original framed byte stream")
    return out
transport_names=sorted(n for n in census if n.endswith("/transport/transport.json"))
need(len(transport_names)==48,"all48 original child transports")
frame_count=owner_count=owner_observations=readonly=rollback=0
children=[];raw_owner_total=0
for name in transport_names:
    prefix=name[:-len("transport/transport.json")]
    transport=json.loads(data[name]);obs=json.loads(data[prefix+"observations.json"]);owners=json.loads(data[prefix+"owner-objects.json"])
    requests=frames(data[prefix+"transport/requests.frames.bin"],b"HTOWNR01")
    responses=frames(data[prefix+"transport/responses.frames.bin"],b"HTOWNS01")
    need(len(requests)==len(responses)==transport["frames"]==len(transport["rows"])==len(obs["frames"]),"entire same frame denominator")
    need(transport["exit_code"]==0 and transport["responses_before_stdin_eof"]is True and transport["executable_sha256"]==report["native_sha256"],"actual child normal exit and original executable")
    for j,(request,response,row,seen)in enumerate(zip(requests,responses,transport["rows"],obs["frames"]),1):
        need(row["frame"]==seen["frame"]==j and row["pid"]==transport["pid"]and row["stdin_open"]is True and row["response_bytes"]==len(response),"all exact child response records")
        need(sha(request)==seen["request_sha256"]and sha(response)==seen["response_sha256"]and seen["observed_status"]==seen["expected_status"],"all original raw frames bound to recorded observations")
    for digest,row in owners.items():
        need(digest==row["sha256"]and row["file"]=="owners/"+digest+".bin.gz","original Owner content names")
        b=data[prefix+row["file"]]
        need(len(b)==row["compressed_bytes"]and sha(b)==row["compressed_sha256"]and 0<=row["bytes"]<=67108864,"whole bounded original Owner compressed bytes")
        dec=zlib.decompressobj(16+zlib.MAX_WBITS);raw=dec.decompress(b,row["bytes"]+1)
        need(dec.eof and not dec.unused_data and not dec.unconsumed_tail and dec.flush()==b""and len(raw)==row["bytes"]and sha(raw)==digest,"entire original Owner memory capture")
        raw_owner_total+=len(raw)
    for observation in obs["owners"]:
        need(observation["sha256"]in owners and observation["file"]==owners[observation["sha256"]]["file"]and observation["length"]==owners[observation["sha256"]]["bytes"],"every Owner observation has whole original raw capture")
    frame_count+=len(requests);owner_count+=len(owners);owner_observations+=len(obs["owners"]);readonly+=obs["readonly_bytes"];rollback+=obs["rollback_bytes"]
    children.append(dict(directory=prefix,pid=transport["pid"],frames=len(requests),owner_objects=len(owners),owner_observations=len(obs["owners"])))
need(frame_count==report["frames"]==1516 and owner_count==report["owner_objects"]==883 and owner_observations==report["owner_observations"]==4309 and readonly==report["readonly_bytes"]==417317328 and rollback==report["rollback_bytes"]==58718016,"all48 complete child totals equal original report")
actual=[json.loads(line)for line in data["actual.jsonl"].splitlines()]
need(len(actual)==48 and report["native_processes"]==48,"all48 original outcome rows")
need(report["counts"]["success"]==45 and report["counts"]["rejected"]==2 and report["counts"]["protocol_refusals"]==82 and report["counts"]["protocol_acceptances"]==1 and report["counts"]["complete_snapshot_comparisons"]==1953,"exact finite original gate outcome")
result=dict(schema="heptatorch.root.original15356.complete-byte-frame-owner-review.v1",status="PASS_ALL1182_ORIGINAL_BYTES_AND_ALL48_RAW_CHILD_RECORDS",original_job=bundle["original_native_job"],source_sha256=report["source_sha256"],native_sha256=report["native_sha256"],transport_parts=76,bundle_bytes=len(body),bundle_sha256=sha(body),files=1182,bytes=14971590,census_files=1180,census_bytes=14514756,exact_file_identity_integers=1182*7,original_directory_records=145,children=children,frames=frame_count,owner_objects=owner_count,owner_observations=owner_observations,full_owner_raw_bytes=raw_owner_total,readonly_bytes=readonly,rollback_bytes=rollback,original_numerical_snapshots=1953,raw_stream_hashes_all_bound=True,original_reference_numerical_expectations_not_recomputed=True,no_SOURCE_cold_native_or_Torch_executed=True,no_new1524_qualification_transferred=True,original_native_report_sha256=sha(data["report.json"]),original_native_census_sha256=sha(data["records.json"]))
OUT.parent.mkdir(parents=True,exist_ok=True)
with OUT.open("xb")as output:output.write((json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
print(json.dumps({k:v for k,v in result.items()if k!="children"},sort_keys=True))
