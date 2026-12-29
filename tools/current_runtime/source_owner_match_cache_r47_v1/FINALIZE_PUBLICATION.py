"""Finalize exact cache controls and failed original-budget SOURCE v5 records."""
from pathlib import Path
import gzip, hashlib, json, os, tarfile, zlib
BASE=Path("/home/qian-qi/HeptaTorch-work")
PUB=BASE/"r47-source-cache-39d4e389-publication-v5"
TOOLS=PUB/"tools/current_runtime/source_owner_match_cache_r47_v1"
VALID=PUB/"validation/r47-source-owner-match-cache-39d4e389-v5"
JOBS=Path("/home/qian-qi/.local/state/hepta-runtime-mac-worker/jobs")
SOURCE=BASE/"r47-source-owner-match-cache-39d4e389-v5"
IDS={"owner-v1":"1a2bfb712b9-49c7-10310","owner-v2":"1a2bfbbcbc9-49c7-10403",
     "owner-v3":"1a2bfbf9e8e-49c7-104da","preparation-v5":"1a2bfc01085-49c7-104f9",
     "source-v5":"1a2bfc162d6-49c7-1053b","collection-v5":"1a2bfc91ae7-49c7-1070f"}
def pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def enc(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists():
        assert path.read_bytes()==raw
        return
    with path.open("xb") as stream:
        stream.write(raw);stream.flush();os.fsync(stream.fileno())
    assert path.read_bytes()==raw
def main():
    collection=json.loads((PUB/"COLLECTION_RESULT.json").read_bytes())
    assert collection["selected_members"]==152 and collection["included_members"]==141
    assert len(collection["omitted_large_members"])==11
    artifact=json.loads((VALID/"collection/ARTIFACT_MANIFEST.json").read_bytes())
    for name,row in artifact.items():
        raw=(SOURCE/name).read_bytes()
        assert pin(raw)==row,(name,row,pin(raw))
        path=VALID/name
        if path.exists():assert path.read_bytes()==raw
        else:assert name in collection["omitted_large_members"]
    controls=TOOLS/"controls"
    manifest=json.loads((controls/"CONTROL_MANIFEST.json").read_bytes())
    assert pin((controls/"CONTROL_MANIFEST.json").read_bytes())=={
        "bytes":14058,"sha256":"a404371bb917d547f1f17c334e7cd13891dee4077e986c605e7350dec9644558"}
    for name,row in manifest["files"].items():assert pin((controls/name).read_bytes())==row
    reports={}
    for attempt in ("owner-v1","owner-v2","owner-v3"):
        report=json.loads((TOOLS/"records"/attempt/"REPORT.json").read_bytes())
        compressed=(TOOLS/"records"/attempt/"RESULT.json.zlib").read_bytes()
        assert pin(compressed)==report["complete_result"]["compressed"]
        assert pin(zlib.decompress(compressed))==report["complete_result"]["decoded"]
        assert report["entire_result_byte_equal_to_original_standalone"] is True
        assert report["full_SOURCE_admission"] is None
        reports[attempt]={key:report[key] for key in (
            "status","owner_wall_seconds","owner_cpu_seconds","peak_rss_kib",
            "observed_rlimit_as","owner_wall_deadline_seconds","complete_result")}
    transport={}
    members=("request.json","runner.py","launch.json","owner-intent.json",
             "started.json","child.json","exit.json","exit.witness.json","stdout.log","stderr.log")
    for label,job in IDS.items():
        target=(TOOLS/"records"/label/"transport") if label.startswith("owner-") else VALID/"transport"/label
        transport[label]={"job_id":job,"files":{}}
        for name in members:
            source=JOBS/job/name
            assert source.is_file() and not source.is_symlink()
            raw=source.read_bytes();put(target/name,raw)
            transport[label]["files"][name]=pin(raw)
    receipt=json.loads((VALID/"actual/receipts/source-owner-match-cache-39d4e389-v5/RECEIPT.json").read_bytes())
    assert receipt["exit_code"]==1 and receipt["observation_check"] is True
    assert receipt["timeout_seconds"]==180 and receipt["memory_max_bytes"]==2147483648
    assert receipt["elapsed_seconds"]==180.92539773500175
    phases=[]
    for line in (VALID/"actual/receipts/source-owner-match-cache-39d4e389-v5/stdout.log").read_text().splitlines():
        row=json.loads(line)
        if "structure_phase" in row:phases.append(row["structure_phase"])
    assert phases[-1]["name"]=="all_original_query_models_and_complete_child_collected"
    assert phases[-1]["elapsed_ns"]==172427329196
    publication={
        "schema":"r47.source-owner-match-cache.publication.v1",
        "status":"PASSED_EXACT_OWNER_CACHE_CONTROLS_FULL_SOURCE_TIMEOUT",
        "full_SOURCE_admission":None,"historical_qualification_transferred":False,
        "current110_source_qualification":None,
        "cache_program":pin((TOOLS/"MATCH_CACHE.py").read_bytes()),
        "standalone_owner":reports,
        "source_actual":{"exit_code":1,"elapsed_seconds":receipt["elapsed_seconds"],
                        "timeout_seconds":180,"memory_max_bytes":2147483648,
                        "observed_cgroup":receipt["observed_cgroup"],
                        "original_assertions_before":367,"assertions_after":369,
                        "all_original_semantic_and_query_groups_completed":True,
                        "final_proof_and_readback_complete":False,"phases":phases},
        "collection":collection,"transport":transport}
    assert (TOOLS/"README.md").is_file() and (VALID/"README.md").is_file()
    put(TOOLS/"PUBLICATION.json",enc(publication));put(VALID/"PUBLICATION.json",enc(publication))
    put(TOOLS/"FINALIZE_PUBLICATION.py",Path(__file__).read_bytes())
    root_rows={}
    for root in (TOOLS,VALID):
        paths=sorted(p for p in root.rglob("*") if p.is_file() and p!=root/"MANIFEST.json")
        assert all(not p.is_symlink() for p in paths)
        rows={p.relative_to(root).as_posix():pin(p.read_bytes()) for p in paths}
        out={"schema":"r47.source-owner-match-cache.publication-manifest.v1",
             "scope":"all regular files recursively; excludes only this root MANIFEST.json",
             "file_count":len(rows),"full_SOURCE_admission":None,"files":rows}
        put(root/"MANIFEST.json",enc(out))
        root_rows[root.relative_to(PUB).as_posix()]={
            "manifest":pin((root/"MANIFEST.json").read_bytes()),"files":len(rows)+1}
    archive=BASE/"r47-source-cache-39d4e389-publication-v5.tar.gz"
    with archive.open("xb") as raw:
        with gzip.GzipFile(fileobj=raw,mode="wb",compresslevel=1,mtime=0) as gz:
            with tarfile.open(fileobj=gz,mode="w") as tar:
                for root in (TOOLS,VALID):
                    for path in sorted(p for p in root.rglob("*") if p.is_file()):
                        info=tar.gettarinfo(str(path),arcname=path.relative_to(PUB).as_posix())
                        info.uid=info.gid=0;info.uname=info.gname="";info.mtime=0
                        with path.open("rb") as stream:tar.addfile(info,stream)
        raw.flush();os.fsync(raw.fileno())
    delivery={"schema":"r47.source-owner-cache-v5.delivery.v1","publication_root":str(PUB),
              "archive":{"path":str(archive),**pin(archive.read_bytes())},
              "roots":root_rows,"full_SOURCE_admission":None}
    put(PUB/"DELIVERY.json",enc(delivery))
    print(json.dumps(delivery,sort_keys=True))
if __name__=="__main__":main()
