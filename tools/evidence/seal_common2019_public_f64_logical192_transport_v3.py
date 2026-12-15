#!/usr/bin/env python3
"""Seal all original public192 Git and HTTP transport bytes without changing numerical qualification."""
import argparse,base64,hashlib,json,stat,sys
from pathlib import Path

TASK=Path("/home/qian-qi/heptatorch-1b03-public192-evidence-v1")
RAW=TASK/"raw-publication-v2"
REMOTE=TASK/"remote-readback-v2"
OUTPUT=TASK/"transport-proof-export-v2"
PREFIX="reports/common2019_public_f64_logical192_v1/publication-and-full-remote-readback-20261215"
RAW_PREFIX="reports/common2019_public_f64_logical192_v1/desktop-complete-raw-20261215"
SOURCE_PIN="081332b8c5b172645816873eb086c9967cc1e41074de29365ca2a25bc6f1bc27"
READER_PIN="8238ce96fa983b39766c36b89118adaf9e80e3ca118ed0d98cc83177855b3c14"
def need(ok,message):
    if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def blob(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def identity(raw):return dict(bytes=len(raw),sha256=sha(raw),git_blob_sha1=blob(raw))
def read(path):
    before=path.lstat()
    need(stat.S_ISREG(before.st_mode)and before.st_nlink==1,"ordinary single-link exact transport evidence")
    raw=path.read_bytes();after=path.lstat()
    key=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
    need(key(before)==key(after)and len(raw)==before.st_size,"complete transport input stayed physically stable")
    return raw
def save(path,value):
    with path.open("x")as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--commit",required=True);a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated unoptimized complete proof")
    OUTPUT.mkdir(exist_ok=False);(OUTPUT/"parts").mkdir()
    watched={};documents=[];aliases=[];body_mappings=[];fragment_counter=0
    def fragment(raw,suffix="txt"):
        nonlocal fragment_counter
        path=OUTPUT/"parts"/("%06d.%s"%(fragment_counter,suffix));fragment_counter+=1
        with path.open("xb")as stream:stream.write(raw)
        need(read(path)==raw,"whole exact exported fragment")
        return dict(path=str(path),**identity(raw))
    def bind(path):
        raw=read(path);watched[str(path)]=identity(raw);return raw
    pub=json.loads(bind(RAW/"report.json"));remote=json.loads(bind(REMOTE/"report.json"))
    need(pub["status"]=="PASS_COMPLETE_ORIGINAL_PUBLIC192_RAW_OBJECTS_PUBLISHED"and pub["commit"]==pub["remote_readback"]==a.commit
         and pub["prefix"]==RAW_PREFIX and pub["all_archive_parts_published"]and pub["whole_final_tree_exact"],
         "complete actual native raw publication")
    need(remote["status"]=="PASS_EVERY_REMOTE_ORIGINAL_PUBLIC192_BLOB_AND_COMPLETE_ARCHIVE"and remote["commit"]==a.commit
         and remote["every_staged_blob_downloaded"]and remote["every_staged_file_requested"]
         and remote["zero_byte_files_verified_by_actual_HTTP"]and remote["complete_downloaded_archive_decoded"],
         "actual every-file HTTP readback and entire decoded archive")
    staged={x["path"]:x for x in pub["staged"]}
    need(len(staged)==len(pub["staged"])==remote["file_count"],"entire unique publication population")
    known={x["git_blob_sha1"]:x for x in pub["staged"]}
    need(sha(bind(TASK/"transport-control-v2/publish_public192_v2.py"))==SOURCE_PIN
         and sha(bind(TASK/"transport-control-v2/readback_public192_v2.py"))==READER_PIN,"unchanged executed complete transport producers")
    def document(target,path):
        raw=bind(path);text=raw.decode("utf-8");chunks=[]
        # Chunk by complete Unicode code points, preserving all original bytes.
        for offset in range(0,len(text),12000):
            piece=text[offset:offset+12000].encode("utf-8")
            chunks.append(fragment(piece))
        if not chunks:
            chunks.append(fragment(b""))
        need(b"".join(read(Path(x["path"]))for x in chunks)==raw,"whole document export exact")
        documents.append(dict(path=PREFIX+"/"+target,source=str(path),**identity(raw),fragments=chunks))
    for target,path in (
        ("archive/report.json",TASK/"archive-report-v2.json"),("archive/readback.json",TASK/"archive-readback-v2.json"),
        ("archive/preflight.json",TASK/"archive-process-v2/preflight.json"),
        ("publication/report.json",RAW/"report.json"),("publication/prepared.json",RAW/"prepared.json"),
        ("remote/report.json",REMOTE/"report.json"),("remote/input-publication.json",REMOTE/"input-publication.json"),
        ("publication/publish.py",TASK/"transport-control-v2/publish_public192_v2.py"),
        ("remote/read_remote.py",TASK/"transport-control-v2/readback_public192_v2.py"),
        ("seal_transport.py",Path(__file__).resolve())):document(target,path)
    authority_root=TASK/"transport-authority-v2"
    for phase,expected_id in (("publication",pub["commit"]),("remote",remote["commit"])):
        launch=json.loads(bind(authority_root/(phase+"-launch.sdk.json")))
        status=json.loads(bind(authority_root/(phase+"-authority.sdk.json")))
        streams=json.loads(bind(authority_root/(phase+"-complete-streams.sdk.json")))
        expected_args=["-I","-S","-B",str(TASK/"transport-control-v2"/("publish_public192_v2.py"if phase=="publication"else"readback_public192_v2.py")),
                       "--parent"if phase=="publication"else"--commit",pub["parent"]if phase=="publication"else a.commit]
        need(launch["job"]["host"]=="desktop"and launch["job"]["executable"]=="/usr/bin/python3.12"
             and launch["job"]["args"]==expected_args,"the exact actual complete transport command")
        need(launch["launch"]["ok"]and launch["job"]["id"]==status["job_id"]==streams["job_id"]
             and status["state"]=="succeeded"and status["exit_code"]==0 and not status["timed_out"]and not status["cancelled"]
             and status["output_complete"]and status["output_durable"]and status["terminal_publication_confirmed"]
             and status["log_errors"]==dict(stdout=None,stderr=None),"complete actual successful process authority")
        for kind in("stdout","stderr"):
            stream=streams[kind];raw=bytes.fromhex(stream["bytes_hex"])
            need(stream["offset"]==0 and stream["next_offset"]==stream["size"]==len(raw)
                 ==status["log_bytes"][kind]["stored"]==status["log_bytes"][kind]["seen"] and stream["eof"]
                 and not status["log_truncated"][kind]and status["log_synced"][kind],"entire authoritative transport streams")
        need(streams["stderr"]["size"]==0 and json.loads(bytes.fromhex(streams["stdout"]["bytes_hex"]))["commit"]==expected_id,
             "actual success stdout for the same exact published commit")
        for name in("launch","authority","complete-streams"):
            document(phase+"/"+name+".sdk.json",authority_root/(phase+"-"+name+".sdk.json"))
    batches=sorted(RAW.glob("batch-*.json"))
    need(len(batches)==2*len(pub["batch_commits"]),"all prepared and actual batch receipts")
    for path in batches:document("publication/"+path.name,path)
    git_paths=sorted((RAW/"git").iterdir())
    need({p.name for p in git_paths}=={("%03d"%i)+"."+kind for i in range(len(pub["operations"]))for kind in("stdout","stderr")},
         "all and only every recorded complete Git stream")
    for path in git_paths:
        raw=bind(path);oid=blob(raw);target=PREFIX+"/publication/git/"+path.name
        operation=pub["operations"][int(path.stem)]
        need({k:identity(raw)[k]for k in("bytes","sha256")}==operation[path.suffix[1:]],"whole actual Git stream matches operation")
        if oid in known:
            pin=known[oid];need(identity(raw)=={k:pin[k]for k in("bytes","sha256","git_blob_sha1")},"exact already published Git blob")
            aliases.append(dict(path=target,source=str(path),published_source=pin["path"],**identity(raw)))
        else:document("publication/git/"+path.name,path)
    observed={x["path"]:x for x in remote["files"]}
    need(set(observed)==set(staged),"complete physical remote result population")
    for name,item in observed.items():
        raw=bind(Path(item["downloaded"]))
        need(identity(raw)=={k:staged[name][k]for k in("bytes","sha256","git_blob_sha1")}
             =={k:item[k]for k in("bytes","sha256","git_blob_sha1")},"every complete downloaded blob remains exact before response reconstruction")
    request_paths=sorted((REMOTE/"requests").rglob("*.json"))
    for path in request_paths:document("remote/requests/"+str(path.relative_to(REMOTE/"requests")),path)
    for path in sorted((REMOTE/"requests").rglob("*.body")):
        raw=bind(path);receipt=json.loads(bind(path.with_suffix(".receipt.json")))
        need({k:identity(raw)[k]for k in("bytes","sha256")}==receipt["body"],"whole recorded actual HTTP response body")
        url=receipt["request"]["url"];prefix="https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/"+a.commit+"/"
        need(url.startswith(prefix)and url[len(prefix):]in staged,"actual request names one complete published raw file")
        target=url[len(prefix):];download=Path(observed[target]["downloaded"])
        request=receipt["request"]["range"]
        offset=0 if receipt.get("status_code")==200 or request is None else int(request.split("=",1)[1].split("-",1)[0])
        with download.open("rb")as f:f.seek(offset);expected=f.read(len(raw))
        item=dict(source=str(path),request_receipt=str(path.with_suffix(".receipt.json")),**identity(raw))
        if expected==raw:
            item.update(reconstruction="exact byte range of complete published raw blob",published_path=target,offset=offset)
        else:
            encoded=base64.b64encode(raw)
            literal=fragment(encoded,"base64.txt")
            need(base64.b64decode(read(Path(literal["path"])),validate=True)==raw,"all nonmatching actual failed HTTP bytes retained literally")
            item.update(reconstruction="literal base64",literal_path=literal["path"],literal_identity={k:literal[k]for k in("bytes","sha256","git_blob_sha1")})
        body_mappings.append(item)
    need(len(body_mappings)==sum(len(x["chunks"])for x in remote["files"]),"all and only every actual HTTP response body, including retries")
    for spelling,pin in watched.items():need(identity(read(Path(spelling)))==pin,"all original transport evidence remains byte-exact")
    report=dict(schema="heptatorch.original-public192.full-transport-proof-export.v1",
        status="PASS_COMPLETE_TRANSPORT_PROOF_EXPORT",commit=a.commit,prefix=PREFIX,documents=documents,
        published_blob_aliases=aliases,http_response_body_reconstruction=body_mappings,
        all_git_streams=len(git_paths),all_http_response_bodies=len(body_mappings),all_request_JSON_files=len(request_paths),
        every_original_transport_byte_preserved_directly_or_by_exact_published_range=True,
        all_original_input_files_unchanged=True,inputs=watched,native_executed=False,Torch_executed=False,
        numeric_qualification_transferred=False,full_pytorch_rewrite_complete=False)
    save(OUTPUT/"manifest.json",report)
    manifest=read(OUTPUT/"manifest.json");manifest_parts=[fragment(manifest[i:i+32000])for i in range(0,len(manifest),32000)]
    need(b"".join(read(Path(x["path"]))for x in manifest_parts)==manifest,"entire complete proof manifest exported exactly")
    save(OUTPUT/"export-index.json",dict(status=report["status"],commit=a.commit,manifest=identity(manifest),manifest_parts=manifest_parts,document_count=len(documents),published_blob_aliases=len(aliases),body_count=len(body_mappings)))
    print(json.dumps({k:report[k]for k in("status","commit","all_git_streams","all_http_response_bodies","all_request_JSON_files")},sort_keys=True))
if __name__=="__main__":main()
