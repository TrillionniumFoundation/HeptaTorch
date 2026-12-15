#!/usr/bin/env python3
"""Read the immutable2073 archive and replay its original complete artifact checker."""
import hashlib,json,sys,tarfile,zipfile
from pathlib import Path,PurePosixPath
R=Path(__file__).resolve().parent
E=R/"readback" if (R/"readback").is_dir() else R
B="runner-temp/typed-chain2073-source-cold-ci"
def need(x,m):
    if not x: raise ValueError(m)
def pin(b):
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def bind(b,p,m):
    q=pin(b)
    for k in ("bytes","sha256","git_blob_sha1"):
        if k in p: need(q[k]==p[k],m+":"+k)
    return q
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"isolated receiver")
    zb=(R/"artifact.zip").read_bytes()
    bind(zb,dict(bytes=37019683,sha256="1098e8d8e07b80c5dd4d09ccbd055f2913dc1f8f5578cfb2876ea2acc6a70184"),"original ZIP")
    with zipfile.ZipFile(R/"artifact.zip") as z:
        need(z.namelist()==["manifest.json","SHA256SUMS","native-evidence.tar"],"complete ZIP population")
        zs={n:z.read(n) for n in z.namelist()}
    sums={}
    for l in zs["SHA256SUMS"].decode().splitlines():
        h,n=l.split(None,1);need(n not in sums,"unique checksum");sums[n]=h
    need(set(sums)=={"manifest.json","native-evidence.tar"},"complete checksums")
    for n,h in sums.items():need(pin(zs[n])["sha256"]==h,"full outer member")
    m=json.loads(zs["manifest.json"])
    need(m["missing_inputs"]==[] and m["archive"]==dict(path="native-evidence.tar",size=178688000,sha256=sums["native-evidence.tar"]),"full tar identity")
    need((R/"native-evidence.tar").read_bytes()==zs["native-evidence.tar"],"local tar transfer")
    rows={x["path"]:x for x in m["members"]}
    need(len(rows)==len(m["members"])==578,"all578 unique original members")
    raw={};links=[];dirs=0
    with tarfile.open(R/"native-evidence.tar") as t:
        ms=t.getmembers();need([x.name for x in ms]==[x["path"] for x in m["members"]],"entire ordered tar names")
        for x in ms:
            p=PurePosixPath(x.name);v=rows[x.name]
            need(not p.is_absolute() and all(a not in ("",".","..") for a in p.parts),"relative local destination")
            need(x.mode==int(v["mode"],8) and x.uid==v["uid"] and x.gid==v["gid"],"original mode and owner")
            if x.isdir():need(v["kind"]=="directory","directory kind");dirs+=1
            elif x.isfile():
                need(v["kind"]=="file" and x.size==v["size"],"regular member size")
                b=t.extractfile(x).read();need(pin(b)["sha256"]==v["sha256"],"complete member "+x.name);raw[x.name]=b
            else:
                need(x.issym() and v["kind"]=="symlink" and x.linkname==v["target"],"declared symlink metadata")
                links.append(dict(path=x.name,target=x.linkname,materialized=False))
    need(len(raw)+len(links)+dirs==578,"complete member kind census")
    out=R/"extracted";out.mkdir(exist_ok=True)
    for name,b in raw.items():
        p=out/name;p.parent.mkdir(parents=True,exist_ok=True);need(not p.is_symlink(),"ordinary local copy")
        if p.exists():need(p.read_bytes()==b,"prior copy equal")
        else:p.write_bytes(b)
        p.chmod(int(rows[name]["mode"],8))
    frozen=json.loads((E/"frozen-receiver-inputs.json").read_bytes())
    received=json.loads((E/"receiver-result.json").read_bytes())
    pair=json.loads(raw[B+"/pair.json"])
    stdout=json.loads((E/"original-pair-stdout.json").read_bytes())
    excluded={"actual_native_artifact_records","complete_rechecked_records"}
    need(set(pair)-set(stdout)==excluded and set(stdout)-set(pair)==set(),"exact original stdout projection")
    need({k:v for k,v in pair.items() if k not in excluded}==stdout,"all printed original fields equal")
    def member(path):
        a=[(p,k) for k,p in m["source_roots"].items() if path.startswith(p+"/")]
        need(len(a)==1,"exact original source root:"+path)
        p,k=a[0];n=k+path[len(p):];need(n in raw,"complete input present:"+n);return n
    reports=[];pair_records=[]
    need(len(pair["complete_rechecked_records"])==426 and len(pair["actual_native_artifact_records"])==2,"full unprinted inventory populations")
    inventories_to_check=[pair["complete_rechecked_records"],*pair["actual_native_artifact_records"]]
    for index,inventory in enumerate(inventories_to_check):
        if index:need(len(inventory)==120,"both complete native populations")
        for _,v in inventory.items():
            n=member(v["path"]);q=bind(raw[n],v,"unprinted complete physical input")
            need(v["mode"]==int(rows[n]["mode"],8) and v["physical"][2]==len(raw[n]),"original physical metadata size/mode")
            pair_records.append(dict(inventory=index,path=n,**q))
    for r in received["actual_original_report_identities_lossless"]:
        n=member(r["path"]);reports.append(dict(path=n,**bind(raw[n],r,"full original report")))
    original=frozen["original_reader"]["text"];d=pair["original_reader_inverse"]
    bind(original.encode(),d["original"],"full original reader")
    derived=original
    for e in d["edits"]:
        need(derived.count(e["before"])==e["count"],"exact adaptation count");derived=derived.replace(e["before"],e["after"])
    bind(derived.encode(),d["derived"],"full derived reader")
    back=derived
    for e in reversed(d["edits"]):
        need(back.count(e["after"])==e["count"],"exact inverse count");back=back.replace(e["after"],e["before"])
    need(back==original,"entire original reader inverse")
    ns=dict(__name__="transported_original_reader",__file__=str(R/"original-derived-reader.py"))
    exec(compile(derived,ns["__file__"],"exec"),ns)
    actual=ns["check"](out/B/"first/native",out/B/"second/native",2073,"typed_chain2073_v1")
    relocated=json.loads(json.dumps(actual));saved=pair["original_complete_pair_result"]
    for side in ("first","second"):relocated[side]["directory"]=saved[side]["directory"]
    need(relocated==saved and actual["compared_files"]==120,"whole original result; only two directories transported")
    inventories=[];stages=0
    for phase in ("source","first","second"):
        r=json.loads(raw[B+"/"+phase+"/report.json"])
        need(r["phase"]=="complete" and r["functions"]==2073 and r["units"]==38 and r["runtime_qualified"] is False and r["result_executable_executed"] is False,"original limited claim")
        keys=["bound_input_inventory","generated_input_inventory","complete_output_inventory" if phase=="source" else "partition_precompile_inventory"]
        for key in keys:
            for path,v in r[key].items():
                p=v.get("path",path)
                if not p.startswith("/"):p=r["output"]+"/"+p
                n=member(p);inventories.append(dict(phase=phase,inventory=key,path=n,**bind(raw[n],v,"whole inventory")))
        if phase!="source":
            build=json.loads(raw[B+"/"+phase+"/native/build.json"])
            need(len(build["processes"])==39 and len(build["inputs"])==44,"all tool processes and builder inputs")
            for path,v in build["inputs"].items():
                n=member(path);inventories.append(dict(phase=phase,inventory="builder_inputs",path=n,**bind(raw[n],v,"whole builder input")))
        for st in r["stages"]:
            a=st["actual"];rb=raw[member(a["receipt"]["path"])];bind(rb,a["receipt"],"stage receipt");q=json.loads(rb)
            need(q==a["original"] and q["argv"]==st["command"],"entire stage receipt")
            need(q["started"] is True and q["exit_code"]==0 and q["stdout_EOF"] is True and q["stderr_EOF"] is True and not q.get("timed_out",False) and not q.get("execution_error") and q["cleanup_errors"]==[] and q["running_descendants_after_cleanup"]==[],"complete original supervised stage")
            for stream,v in a["streams"].items():
                b=raw[member(v["path"])];bind(b,v,"complete stage stream")
                need(len(b)==q[stream+"_bytes"] and pin(b)["sha256"]==q[stream+"_sha256"],"stream bound to process")
            stages+=1
    need(stages==5,"one source and four cold stages")
    result=dict(schema="heptatorch.typed-chain2073.full-artifact-transport-replay.v1",status="PASS_COMPLETE_ARCHIVE_AND_ORIGINAL120_ARTIFACT_REPLAY",run_id=49444718663,job_id=152202778669,head="0c6f082dd24806ed340b8b5716f997bc52aa2f04",zip=pin(zb),manifest=pin(zs["manifest.json"]),tar=pin(zs["native-evidence.tar"]),tar_members=578,ordinary_files=len(raw),all_regular_member_bytes_verified=True,symlinks_read_as_metadata_not_materialized=links,full_original_report_bodies=reports,whole_reader_original_and_inverse_verified=True,original_reader_result=actual,original_tool_process_receipts_rebound_to_whole_streams=78,supervised_stage_receipts_and_whole_streams_rebound=stages,complete_inventory_rows=inventories,native_executed=False,Torch_executed=False,runtime_qualified=False,boundary="Original bytes and historical receipts transported and checked. Original reader ran on distinct local copies. Original CI inode/time metadata remains historical and is not relabelled as current host filesystem identities.")
    result["complete_unprinted_pair_records"]=pair_records
    result["original_stdout_projection_fields"]=sorted(excluded)
    (R/"full-transport-result.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
    print(json.dumps(dict(status=result["status"],members=578,files=len(raw),inventory_rows=len(inventories),compared_artifacts=actual["compared_files"],tool_receipts=78,native=str(out/B/"first/native/heptatorch"),result=str(R/"full-transport-result.json")),sort_keys=True))
if __name__=="__main__":main()
