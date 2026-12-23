"""Restore every retained public-run file using immutable published evidence plus new content bytes."""
import argparse,base64,gzip,io,json,os,stat,sys,tarfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).absolute().parent))
import public_common as c
def main():
    c.guard();ap=argparse.ArgumentParser(description=__doc__)
    for name in("evidence","output"):ap.add_argument("--"+name,type=Path,required=True)
    ap.add_argument("--inputs-sha256",required=True);a=ap.parse_args();pkg=c.direct(Path(__file__).absolute().parent);evidence=c.direct(a.evidence);out=c.direct(a.output)
    c.need(not out.exists()and out.parent.is_dir(),"new qualification restore output")
    raw,ip=c.read(pkg/"QUALIFICATION_INPUTS.json");c.need(c.sha(raw)==a.inputs_sha256,"complete qualification index")
    idx=c.parse(raw);c.need(idx["schema"]=="heptatorch.rankn-f64-complex-joint.qualification-inputs.r40.v1","qualification schema")
    c.read(pkg/"restore_qualification.py",idx["restorer"]);c.read(pkg/"public_common.py",idx["common"]);c.read(pkg/"INPUTS.json",idx["source_inputs"])
    parts=[]
    for row in idx["parts"]:
        data,_=c.read(pkg/c.relative(row["path"]),row);c.need(data.endswith(b"\n")and b"\n"not in data[:-1],"canonical base64 part");parts.append(data[:-1])
    encoded=b"".join(parts);c.need(len(encoded)==idx["base64_bytes"],"complete encoded archive")
    compressed=base64.b64decode(encoded,validate=True);c.need(len(compressed)==idx["gzip"]["bytes"]and c.sha(compressed)==idx["gzip"]["sha256"],"complete compressed archive")
    with gzip.GzipFile(fileobj=io.BytesIO(compressed),mode="rb")as stream:
        tar_bytes=stream.read(idx["tar"]["bytes"]+1);c.need(not stream.read(1),"bounded complete gzip")
    c.need(len(tar_bytes)==idx["tar"]["bytes"]and c.sha(tar_bytes)==idx["tar"]["sha256"],"complete decoded tar")
    contents={};manifest_raw=None;seen=set()
    with tarfile.open(fileobj=io.BytesIO(tar_bytes),mode="r:")as tar:
        for member in tar:
            c.relative(member.name);c.need(member.isfile()and not member.issym()and not member.islnk()and member.name not in seen,"unique regular archive member");seen.add(member.name)
            stream=tar.extractfile(member);c.need(stream is not None,"member readable");data=stream.read();c.need(len(data)==member.size,"full member")
            if member.name=="MANIFEST.json":manifest_raw=data
            else:contents[member.name]=data
    c.need(manifest_raw is not None and len(manifest_raw)==idx["manifest"]["bytes"]and c.sha(manifest_raw)==idx["manifest"]["sha256"],"complete member manifest")
    manifest=c.parse(manifest_raw);c.need(manifest["schema"]=="heptatorch.rankn-f64-complex-joint.qualification-members.r40.v1","member schema")
    c.need(len(manifest["files"])==idx["files"]and sum(p["bytes"]for p in manifest["files"].values())==idx["total_bytes"],"complete retained population")
    expected=set()
    for digest,row in manifest["contents"].items():
        c.need(row["sha256"]==digest,"content identity")
        if "archive"in row:
            name=row["archive"];expected.add(name);data=contents[name];c.need(len(data)==row["bytes"]and c.sha(data)==digest,"complete archived content")
        else:
            dep=row["dependency"];c.need(dep["population"]in("numeric","alias","fill72"),"fixed published dependency");c.read(evidence/dep["population"]/c.relative(dep["member"]),row)
    c.need(set(contents)==expected and len(contents)==idx["unique_archived_contents"],"no omitted or unexpected content payload")
    c.unchanged();out.mkdir(mode=0o700);written={};dependency_files=0
    for name,pin in sorted(manifest["files"].items()):
        row=manifest["contents"][pin["sha256"]];c.need(pin["bytes"]==row["bytes"],"complete file reference")
        if "archive"in row:data=contents[row["archive"]]
        else:
            dep=row["dependency"];data=c.read(evidence/dep["population"]/c.relative(dep["member"]),row)[0];dependency_files+=1
        path=out/c.relative(name);c.put(path,data);c.need(type(pin["mode"])is int and 0<=pin["mode"]<=0o777,"bounded recorded file mode");os.chmod(path,pin["mode"]);written[name]=c.read(path,pin)[1]
    c.need({str(p.relative_to(out))for p in out.rglob("*")if p.is_file()}==set(manifest["files"]),"complete restored membership");c.unchanged()
    report={"schema":"heptatorch.rankn-f64-complex-joint.qualification-restored.r40.v1","status":"PASS_COMPLETE_PUBLIC_RUN_SNAPSHOT_RESTORED","files":len(written),"total_bytes":idx["total_bytes"],"dependency_backed_files":dependency_files,"unique_archived_contents":len(contents),"all_written_bytes_match_frozen_manifest":True,"all_inputs_and_restored_files_nine_fields_unchanged":True,"native_executed":False,"torch_executed":False,"original_host_physical_identity_recreated":False,"published_evidence_dependency_directories_excluded":True,"all_other_original_public_run_files_restored":True,"full_pytorch_rewrite_complete":False}
    rp=c.put(out/"qualification-restore-report.json",c.encoded(report));print(c.encoded({"status":report["status"],"report":rp,"files":len(written),"total_bytes":idx["total_bytes"]}).decode(),end="",flush=True)
if __name__=="__main__":main()
