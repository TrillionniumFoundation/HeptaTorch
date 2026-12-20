#!/usr/bin/env python3
"""Archive complete Half371/Wide405 originals, controls, references and every recorded input."""
import base64
import hashlib
import json
import lzma
from pathlib import Path
import stat
import sys
import tarfile

CHUNK=1<<20
def need(ok,message):
    if not ok:raise ValueError(message)
def encode(value):
    return (json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def identity(path):
    s=path.lstat()
    need(stat.S_ISREG(s.st_mode) and not path.is_symlink(),"regular original file: "+str(path))
    return [s.st_dev,s.st_ino,s.st_size,stat.S_IMODE(s.st_mode),s.st_mtime_ns,s.st_ctime_ns,s.st_nlink]
def digest_stream(stream,size):
    h=hashlib.sha256();g=hashlib.sha1(b"blob "+str(size).encode()+b"\0");count=0
    while raw:=stream.read(CHUNK):
        count+=len(raw);h.update(raw);g.update(raw)
    need(count==size,"complete stream extent")
    return dict(bytes=count,sha256=h.hexdigest(),git_blob=g.hexdigest())
def digest(path):
    before=identity(path)
    with path.open("rb") as stream:row=digest_stream(stream,before[2])
    need(identity(path)==before,"stable complete input: "+str(path))
    return row
def select(value,location):
    for name in location:value=value[name]
    return value
class HashedReader:
    def __init__(self,stream,size):
        self.stream=stream;self.size=size;self.count=0
        self.sha=hashlib.sha256();self.git=hashlib.sha1(b"blob "+str(size).encode()+b"\0")
    def read(self,n=-1):
        raw=self.stream.read(n);self.count+=len(raw);self.sha.update(raw);self.git.update(raw);return raw
    def result(self):
        need(self.count==self.size,"all source bytes streamed to tar")
        return dict(bytes=self.count,sha256=self.sha.hexdigest(),git_blob=self.git.hexdigest())
def write(path,raw):
    with path.open("xb") as out:out.write(raw)
    path.chmod(0o644)
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "nonoptimized isolated archive coordinator")
    package=Path(__file__).resolve().parent
    lock=json.loads((package/"source-lock.json").read_bytes())
    for row in lock["files"]:
        path=package/row["path"];got=digest(path)
        need(got["bytes"]==row["bytes"] and got["sha256"]==row["sha256"] and identity(path)[3]==row["mode"],
             "complete archive source package")
    inverse=json.loads((package/"archiver-inverse.json").read_bytes())
    restored=(package/"archive.py").read_bytes()
    for row in reversed(inverse["edits"]):
        before,after=row["before"].encode(),row["after"].encode()
        need(restored.count(after)==1,"whole archiver inverse context")
        restored=restored.replace(after,before,1)
    need(restored==(package/"basis/original270-archive.py").read_bytes(),
         "entire original streaming archive and full reread predicates retained")
    policy=json.loads((package/"policy.json").read_bytes())
    output=package.parent/"actual-v1";output.mkdir()
    sources=[];seen=set();expected={}
    def add(name,path):
        path=Path(path).absolute();spelling=str(path)
        if spelling in seen:return
        need(not Path(name).is_absolute() and ".." not in Path(name).parts,"safe complete member path")
        sources.append((name,path,identity(path)));seen.add(spelling)
    for row in policy["roots"]:
        root=Path(row["path"]).absolute();need(root.is_dir(),"whole original root")
        found=[]
        for path in sorted(root.rglob("*")):
            if path.is_file() or path.is_symlink():
                add(row["label"]+"/"+path.relative_to(root).as_posix(),path)
                found.append(identity(path))
        need(len(found)==row["files"]and sum(x[2]for x in found)==row["bytes"],
             "entire independently inspected original root population")
    for index,row in enumerate(policy["extra_files"]):
        path=Path(row["path"]);got=digest(path)
        need(got["bytes"]==row["bytes"]and got["sha256"]==row["sha256"]and identity(path)[3]==row["mode"],
             "whole independently pinned original copy census or baseline")
        add("explicit-originals/"+str(index)+"/"+path.name,path)
    for row in policy["reports"]:
        path=Path(row["path"]);raw=path.read_bytes()
        need(len(raw)==row["bytes"] and hashlib.sha256(raw).hexdigest()==row["sha256"],"whole pinned report")
        report=json.loads(raw)
        for check in row["checks"]:need(select(report,check["location"])==check["value"],"unchanged actual report field")
        for scope in row["input_maps"]:
            values=select(report,scope["location"])
            need(len(values)==scope["count"] and sum(v["bytes"]for v in values.values())==scope["bytes"],
                 "complete original input-map population and byte count")
            need(sum("mode"in v for v in values.values())==scope["mode_count"],"unchanged input-mode population")
            for spelling,pin in values.items():
                need(Path(spelling).is_absolute(),"original absolute physical input")
                base={key:pin[key] for key in ("bytes","sha256")}
                if spelling in expected:
                    need(all(expected[spelling][k]==v for k,v in base.items()),"same full input pin")
                    if "mode"in expected[spelling]and "mode"in pin:need(expected[spelling]["mode"]==pin["mode"],"same input mode")
                expected[spelling]={**expected.get(spelling,{}),**base,**({"mode":pin["mode"]}if"mode"in pin else{})}
    for spelling,pin in sorted(expected.items()):
        path=Path(spelling);got=digest(path)
        need(all(got[k]==pin[k]for k in("bytes","sha256")),"whole recorded actual input")
        if "mode"in pin:need(identity(path)[3]==pin["mode"],"original recorded input mode")
        add("all-recorded-inputs/"+path.as_posix().lstrip("/"),path)
    for path in sorted(package.rglob("*")):
        if path.is_file()or path.is_symlink():add("archive-package/"+path.relative_to(package).as_posix(),path)
    need(len({n for n,_,_ in sources})==len(sources),"unique complete member names")
    write(output/"prepared.json",encode(dict(status="ALL_ORIGINAL_FILES_ADMITTED_NOT_YET_ARCHIVED",
        files=len(sources),bytes=sum(before[2]for _,_,before in sources),recorded_inputs=len(expected))))
    archive=output/"complete-records.tar.xz";records=[]
    with archive.open("xb")as target,lzma.LZMAFile(target,"w",preset=6)as compressed,tarfile.open(fileobj=compressed,mode="w|")as tar:
        for name,path,before in sources:
            need(identity(path)==before,"original input unchanged before streaming")
            info=tarfile.TarInfo(name);info.size=before[2];info.mode=before[3];info.uid=info.gid=info.mtime=0
            with path.open("rb")as stream:
                reader=HashedReader(stream,before[2]);tar.addfile(info,reader);pin=reader.result()
            need(identity(path)==before,"original input unchanged during streaming")
            want=expected.get(str(path))
            if want:need(all(pin[k]==want[k]for k in("bytes","sha256")),"actual archived source equals bound input")
            records.append(dict(path=name,original_path=str(path),**pin,mode=before[3],source_identity=before))
    with tarfile.open(archive,"r|xz")as tar:
        for row in records:
            member=tar.next()
            need(member is not None and member.isfile() and member.name==row["path"] and
                 member.size==row["bytes"] and member.mode==row["mode"],"complete ordered tar member")
            stream=tar.extractfile(member)
            need(digest_stream(stream,member.size)=={k:row[k]for k in("bytes","sha256","git_blob")},
                 "whole tar member SHA256 and Git blob reread")
        need(tar.next()is None,"no unindexed tar member")
    for row,(_,path,before)in zip(records,sources):
        need(identity(path)==before and digest(path)=={k:row[k]for k in("bytes","sha256","git_blob")},
             "all originals unchanged after full archive reread")
    result=dict(schema="heptatorch.original-half371-wide405.complete-original-archive.v1",
        status="PASS_ALL_COMPLETE_ORIGINAL_RECORDS_AND_FULL_TAR_REREAD",files=records,
        member_count=len(records),member_bytes=sum(r["bytes"]for r in records),
        recorded_actual_inputs=len(expected),original_reports=policy["reports"],archive=digest(archive),
        source_sha256=policy["source_sha256"],native_sha256=policy["native_sha256"],
        original_failure_unchanged=True,complete_original_half371_wide405_and_strict_readers_included=True,
        complete_half2_wide4_fixed_references_and_factory3_included=True,
        archived_numerical_qualification_transferred=False,native_or_Torch_executed_by_archiver=False,
        whole35_status="OPEN",full_pytorch_rewrite_complete=False)
    index=encode(result);write(output/"index.json",index)
    with lzma.open(output/"index.json.xz","wb",preset=6)as out:out.write(index)
    parts=[]
    for artifact in("complete-records.tar.xz","index.json.xz"):
        directory=output/"parts"/artifact;directory.mkdir(parents=True)
        with (output/artifact).open("rb")as source:
            offset=0
            while raw:=source.read(CHUNK):
                at=len(parts);part=directory/("part-%04d.bin"%at);write(part,raw)
                row=dict(artifact=artifact,path=part.relative_to(output).as_posix(),offset=offset,**digest(part))
                textroot=output/"text"/("part-%04d"%at);textroot.mkdir(parents=True)
                row["text_path"]=textroot.relative_to(output).as_posix();row["chunks"]=[]
                for ci,start in enumerate(range(0,len(raw),45000)):
                    chunk=raw[start:start+45000];text=base64.b64encode(chunk)
                    name="chunk-%03d.b64"%ci;write(textroot/name,text)
                    row["chunks"].append(dict(path=name,offset=start,bytes=len(chunk),sha256=hashlib.sha256(chunk).hexdigest(),
                        encoded_bytes=len(text),encoded_sha256=hashlib.sha256(text).hexdigest()))
                descriptor=encode(row);write(textroot/"part.json",descriptor)
                row["descriptor"]={**digest(textroot/"part.json"),"path":(textroot/"part.json").relative_to(output).as_posix()}
                parts.append(row);offset+=len(raw)
        need(offset==(output/artifact).stat().st_size,"complete artifact part coverage")
    catalog=dict(schema="heptatorch.complete-original-records-part-catalog.v1",
        archive=digest(archive),index=digest(output/"index.json"),compressed_index=digest(output/"index.json.xz"),
        parts=parts,part_count=len(parts),all_artifact_bytes_parted_and_reread=True,Git_published=False)
    write(output/"parts-catalog.json",encode(catalog))
    summary=dict(status=result["status"],member_count=result["member_count"],member_bytes=result["member_bytes"],
        recorded_actual_inputs=len(expected),archive=result["archive"],index=digest(output/"index.json"),
        compressed_index=digest(output/"index.json.xz"),part_count=len(parts),catalog=digest(output/"parts-catalog.json"),
        full_pytorch_rewrite_complete=False)
    write(output/"summary.json",encode(summary));print(json.dumps(summary,sort_keys=True),flush=True)
if __name__=="__main__":main()
