#!/usr/bin/env python3
"""Capture complete immutable original32 reports; raw-frame archive remains separate."""
import base64,hashlib,json,lzma,stat,sys,tarfile
from pathlib import Path
ROOT=Path("/var/tmp/HeptaTorch-original-live32-complete-oracle-assembly-v1/original32-actual-v1")
HERE=Path(__file__).resolve().parent
sha=lambda b:hashlib.sha256(b).hexdigest()
def need(ok,message):
    if not ok:raise ValueError(message)
def write(path,data):
    with path.open("xb")as stream:stream.write(data)
    path.chmod(0o644)
def encoded(value):return(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def ident(path):
    s=path.lstat();need(stat.S_ISREG(s.st_mode)and not path.is_symlink(),"ordinary original file")
    return(s.st_dev,s.st_ino,s.st_size,stat.S_IMODE(s.st_mode),s.st_mtime_ns,s.st_ctime_ns)
def pin(path):
    a=ident(path);h=hashlib.sha256();n=0
    with path.open("rb")as f:
        while raw:=f.read(1<<20):h.update(raw);n+=len(raw)
    need(a==ident(path),"original file unchanged during full read")
    return dict(bytes=n,sha256=h.hexdigest(),mode=a[3])
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"all original assertions")
    lock=json.loads((HERE/"source-lock.json").read_bytes())
    for row in lock["files"]:
        need(pin(HERE/row["path"])=={k:row[k]for k in("bytes","sha256","mode")},"whole frozen capture source")
    out=HERE.parent/"actual-v1";out.mkdir()
    originals=[];values={}
    def add(name,path,size=None,digest=None):
        path=Path(path);a=ident(path);raw=path.read_bytes();need(a==ident(path),"stable complete report")
        need(size is None or len(raw)==size,"full original report length")
        need(digest is None or sha(raw)==digest,"full original report identity")
        row=dict(path=name,original_path=str(path),bytes=len(raw),sha256=sha(raw),mode=a[3],identity=a)
        originals.append(row)
        if name.endswith(".json"):values[name]=json.loads(raw)
        return raw
    add("outer-report.json",ROOT/"report.json",6484089,"d3e3819f414f52c1c4c52ec07b136934de53f670671f8a90d5dba8a6dc1515e7")
    add("current-report.json",ROOT/"live32/report.json",6475461,"222bb282cc870eaace220fd08a885775835f896ef0b579627298e1d0e8032da3")
    add("original-math-report.json",ROOT/"live32/original/original-report.json",35275,"a27a1f258d352365ea3e9489ad43dfea646c5620b5c9cda6cd8904557253b1bb")
    outer,current,math=(values[n]for n in("outer-report.json","current-report.json","original-math-report.json"))
    original_pin=current["original_report"]
    need(original_pin["path"]=="original/report.json","original report chain")
    add("original-enhanced-report.json",ROOT/"live32"/original_pin["path"],original_pin["bytes"],original_pin["sha256"])
    add("group-runner.json",ROOT/"execution/runner.json",4095,"62271c2c7e284a3990dfe0298b20549eba4acddec0a0ac1891fa2da55e47596e")
    add("group-runner.stdout",ROOT/"execution/runner.stdout",236,"e1bf5d6cc1100a215119b78c38f507cda5f4c47893c63d291399b56c5a30e86f")
    add("group-runner.stderr",ROOT/"execution/runner.stderr",0,"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855")
    add("child-runner.json",ROOT/"live32/native_and_live_reference-execution/runner.json")
    add("child-runner.stdout",ROOT/"live32/native_and_live_reference-execution/runner.stdout")
    add("child-runner.stderr",ROOT/"live32/native_and_live_reference-execution/runner.stderr")
    enhanced=values["original-enhanced-report.json"]
    need(outer["status"]=="PASS_ALL_ORIGINAL32_AND_COMPLETE_PHYSICAL_REPLAY"and
         current["status"]=="PASS"and enhanced["status"]=="PASS_CURRENT701_ORIGINAL_LIVE32"and
         math["status"]=="PASS"and math["cases"]==math["expected_cases"]==len(math["rows"])==32 and
         math["failed_cases"]==0 and all(r["status"]=="PASS"for r in math["rows"]),"all complete original32 reports")
    need(math["frames"]==2132 and math["exact_binary32_words"]==17455 and math["serialized_state_bytes"]==1137600 and
         math["absolute_version_comparisons"]==238 and math["gradient_presence_comparisons"]==166,"entire original mathematical denominator")
    need(math["oracle_provenance"]["status"]=="PASS"and len(math["oracle_provenance"]["checks"])==11 and
         all(v is True for v in math["oracle_provenance"]["checks"].values()),"all original11 independent fixed-reference provenance checks")
    need(outer["physical_qualification"]==current["readback"]and outer["all_inputs_unchanged"]is True and
         current["all_inputs_unchanged"]is True and enhanced["all_inputs_unchanged"]is True and
         outer["changed_inputs"]==current["changed_inputs"]==[],"both full original physical replays and unchanged inputs")
    need(values["group-runner.json"]==outer["receipt"]and values["child-runner.json"]==current["execution"],
         "complete original group and mathematical-process receipts")
    for name in("group-runner.json","child-runner.json"):
        r=values[name]
        need(r["timeout_seconds"]==1800 and r["exit_code"]==0 and r["started"]is True and
             r["stdout_EOF"]is True and r["stderr_EOF"]is True and not any(r.get(k)for k in
             ("timed_out","execution_error","forced_cleanup","cleanup_errors","running_descendants_after_cleanup")),
             "all original process bounds/EOF/cleanup")
    archive=out/"complete-reports.tar.xz"
    with tarfile.open(archive,"w:xz",preset=6)as tar:
        for row in originals:
            path=Path(row["original_path"]);need(ident(path)==tuple(row["identity"]),"same original before archive")
            info=tarfile.TarInfo(row["path"]);info.size=row["bytes"];info.mode=row["mode"];info.uid=info.gid=info.mtime=0
            with path.open("rb")as f:tar.addfile(info,f)
    with tarfile.open(archive,"r|xz")as tar:
        for row in originals:
            m=tar.next();need(m is not None and m.isfile()and m.name==row["path"]and m.size==row["bytes"]and m.mode==row["mode"],"complete original archive order and mode")
            raw=tar.extractfile(m).read();need(len(raw)==row["bytes"]and sha(raw)==row["sha256"],"whole archived original report reread")
        need(tar.next()is None,"no unindexed archive member")
    for row in originals:need(pin(Path(row["original_path"]))=={k:row[k]for k in("bytes","sha256","mode")},"all originals unchanged after archive")
    populations=[]
    for name,j in values.items():
        if isinstance(j,dict)and isinstance(j.get("inputs"),dict):
            m=j["inputs"]
            if all(isinstance(r,dict)and"bytes"in r and"sha256"in r for r in m.values()):
                populations.append(dict(report=name,count=len(m),bytes=sum(r["bytes"]for r in m.values()),
                                        mode_count=sum("mode"in r for r in m.values())))
    chunks=[];offset=0
    with archive.open("rb")as f:
        while raw:=f.read(18000):
            name="chunk-%04d.b64"%len(chunks);data=base64.b64encode(raw);write(out/name,data)
            chunks.append(dict(path=name,offset=offset,bytes=len(raw),sha256=sha(raw),encoded_bytes=len(data),encoded_sha256=sha(data)))
            offset+=len(raw)
    summary=dict(schema="heptatorch.original-live32.complete-report-capture.v1",
        status="PASS_COMPLETE_ORIGINAL32_REPORTS_AND_FULL_ARCHIVE_REREAD_ONLY",
        original_files=originals,archive=pin(archive),chunks=chunks,physical_qualification=outer["physical_qualification"],
        original_cases=32,original_frames=2132,exact_binary32_words=17455,serialized_state_bytes=1137600,
        absolute_version_comparisons=238,gradient_presence_comparisons=166,oracle_provenance_checks=11,
        input_map_populations=populations,full_raw_frame_archive_pending=True,
        new_native_or_Torch_executed=False,whole35_status="OPEN",full_pytorch_rewrite_complete=False)
    write(out/"index.json",encoded(summary))
    print(json.dumps({k:summary[k]for k in("status","archive","original_cases","original_frames","full_raw_frame_archive_pending")}),flush=True)
if __name__=="__main__":main()
