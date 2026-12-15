#!/usr/bin/env python3
"""Join all eight complete raw trees and complete numerical controls without changing the shared checkout."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tarfile

HEAD="9417890f015a84467737e4565abf0b009487eeeb"
INDEX="a467ba8843a8e36941ee39f084a4f4ec836adfbd216fc541cc9c35083eac5128"
SOURCE="59eba191ed693a64bb306f6d5376d237dc72fe231419f2ce8462110eb662ffff"
NATIVE="8e1dff4acd9e1d656237aa553c027f2e6996dd463607258bf3b292df04a639be"
DRIVERS={"7d00e3f46e7908b95452800b2824bfaf7e074d112aacd64d4b22b9147d271ef1",
    "e6a28f30655a56e58e228311cf10b6f5be25b2834f6514e512276f2d8871bbc4"}
UNION_READER="f4fca98458e4a8d78ad34a23a664022b37495042b09cf9d1cefd4a005992759d"
PUBLISHER="79ce6f9fca6573225f68156454d7c17cc021002b4fb28efdb3eff5889fe51866"
PREFIX="reports/zero_stride_length2_native_v1/actual-recovered29920"
DATA=Path("/data/heptatorch-1b03-sum2-publication-v2")
EXTRA_PARENTS=("298a409e15df979d9b30be3610a1068cdc42604a",
    "8b745794660f35f0855ee1bb53f878211376d400","e854a25f2267a43fbb683b3795a03391fdc3a4b7")
def need(v,m):
    if not v:raise AssertionError(m)
def read(p):
    p=Path(p);a=p.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary explicit immutable complete evidence")
    raw=p.read_bytes();b=p.lstat()
    need(all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")),"whole stable original evidence")
    return raw
def identity(p):
    raw=read(p);return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def document(raw):
    def pairs(items):
        out={}
        for k,v in items:need(k not in out,"no duplicate evidence keys");out[k]=v
        return out
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=lambda x:(_ for _ in ()).throw(ValueError(x)))
def load(p):return document(read(p))
def save(p,v):
    with Path(p).open("x") as f:
        json.dump(v,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n");f.flush();os.fsync(f.fileno())
def blob(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def specification(index):
    start=(index//22)*1360+(index%22)*64;count=min(64,1360-(index%22)*64)
    return list(range(start,start+count))
def terminal(path,root,pins,summary):
    doc=load(path);q=doc["request"]
    def tool(raw):return document(raw["content"][0]["text"])
    launch=tool(doc["launch_raw"]);job=launch["job"];state=tool(doc["status_raw"])
    need(q["host"]==job["host"]=="desktop" and q["executable"]==job["executable"]=="/usr/bin/python3.12"
        and q["args"]==job["args"] and q["idempotency_key"]==job["idempotency_key"]
        and job["launch_state"]=="launched" and job["launch_error"] is None
        and launch["launch"]["ok"] is True and launch["local_record_pending"] is False
        and job["env_keys"]==[] and job["cwd"] is None,"whole exact actual qualified process launch")
    args=q["args"]
    need(args[:3]==["-I","-S","-B"] and identity(args[3])["sha256"] in pins
        and args[args.index("--output")+1]==str(root),"whole fixed producer and exact qualified output")
    need(state["job_id"]==job["id"] and state["state"]=="succeeded" and state["exit_code"]==0
        and state["output_complete"] is True and state["output_durable"] is True
        and state["terminal_publication_confirmed"] is True and state["timed_out"] is False and state["cancelled"] is False,
        "actual whole successful terminal authority")
    streams={"stdout":bytearray(),"stderr":bytearray()};offsets={"stdout":0,"stderr":0};last={}
    for raw in doc["pages_raw"]:
        page=tool(raw);need(page["job_id"]==job["id"],"whole stream job identity")
        for name in offsets:
            item=page[name];data=bytes.fromhex(item["bytes_hex"])
            need(data==item["text"].encode() and item["offset"]==offsets[name]
                and item["next_offset"]==offsets[name]+len(data),"whole exact stream byte pagination")
            offsets[name]=item["next_offset"];streams[name].extend(data);last[name]=item
    for name in offsets:
        need(last[name]["eof"] is True and last[name]["size"]==offsets[name]
            and state["log_bytes"][name]==dict(seen=offsets[name],stored=offsets[name])
            and state["log_synced"][name] is True and state["log_truncated"][name] is False
            and state["log_errors"][name] is None,"all actual original stream bytes complete and durable")
    expected=(json.dumps(summary,sort_keys=True)+"\n").encode()
    need(bytes(streams["stdout"]).endswith(expected) and bytes(streams["stderr"])==b"","whole successful stream ends with exact original complete result")
    return dict(job_id=job["id"],authority=identity(path),request=q,
        stdout=dict(bytes=len(streams["stdout"]),sha256=hashlib.sha256(streams["stdout"]).hexdigest()),
        stderr=dict(bytes=0,sha256=hashlib.sha256(b"").hexdigest()))
def bind_first64(git,parent,initial,watched):
    need(set(initial)=={"batch","cases","record","archive","original_first64","every_member_independently_verified"}
        and initial["batch"]==0 and initial["cases"]==64 and initial["original_first64"] is True
        and initial["every_member_independently_verified"] is True,"exact complete accepted first64 union entry")
    record=Path(initial["record"]).resolve(strict=True);root=record.parent
    checkpoint_path=record/"checkpoints/batch-000000.json";checkpoint_raw=read(checkpoint_path);checkpoint=document(checkpoint_raw)
    expected_batch=dict(dtype="Half",index=0,indices=list(range(64)),layout="inner1",name="batch-000000")
    need(checkpoint["batch"]==expected_batch and checkpoint["archive"]==initial["archive"]
        and checkpoint["source_sha256"]==SOURCE and checkpoint["native_sha256"]==NATIVE
        and checkpoint["status"]=="PASS_COMPLETE_BOUNDARY_BATCH_NATIVE_AND_PURE_REPLAY"
        and checkpoint["frames"]==960 and checkpoint["owner_observations"]==3328,
        "same whole original first64 checkpoint and qualified source/image/counts")
    archive=initial["archive"]
    need(archive["file"]=="sealed/batch-000000.tar.gz" and archive["manifest"]=="manifests/batch-000000.json",
        "exact original first64 native archive and census paths")
    native_path=record/archive["file"];native=read(native_path)
    need(dict(bytes=len(native),sha256=hashlib.sha256(native).hexdigest())=={k:archive[k] for k in ("bytes","sha256")}
        and blob(native)==archive["git_blob_sha1"]=="73096071109b8830e6eb232d2901df7f46679349",
        "whole first64 native archive bound to the same actual union")
    need(identity(record/archive["manifest"])==archive["manifest_identity"]
        and identity(record/checkpoint["batch_report"])==checkpoint["batch_report_identity"],
        "whole original first64 raw census and batch report")
    prefix="reports/zero_stride_length2_native_v1/actual-first64"
    native_git=prefix+"/batch-000000.tar.gz";provenance_git=prefix+"/complete-provenance.tar.gz"
    tree=git("ls-tree","-r",parent,"--",prefix).stdout.decode();found={}
    for line in tree.splitlines():
        meta,path=line.split("\t",1);mode,kind,oid=meta.split()
        need(path not in found,"no duplicate exact first64 Git path");found[path]=(mode,kind,oid)
    need(found.get(native_git)==("100644","blob",archive["git_blob_sha1"])
        and found.get(provenance_git)==("100644","blob","3ca244dec6250a4fd58b487f9b7cf42f4a1bd3ea"),
        "exact first64 native and complete-provenance Git paths and full blob identities")
    remote_native=git("cat-file","blob",archive["git_blob_sha1"]).stdout
    need(remote_native==native,"all first64 Git archive bytes equal the whole qualified local native archive")
    provenance=git("cat-file","blob","3ca244dec6250a4fd58b487f9b7cf42f4a1bd3ea").stdout
    need(len(provenance)==280966 and hashlib.sha256(provenance).hexdigest()=="b481556b5e0dc58b68c01d08ab3c0a5d5ad961dea3662a3cb145f7fe3bdcfb51"
        and blob(provenance)=="3ca244dec6250a4fd58b487f9b7cf42f4a1bd3ea","whole original complete first64 provenance Git blob")
    seen=set();original={};metadata={};checkpoint_member="first64/record/checkpoints/batch-000000.json"
    with tarfile.open(fileobj=io.BytesIO(provenance),mode="r:gz") as tar:
        for member in tar:
            name=member.name
            need(member.isfile() and name not in seen and not Path(name).is_absolute() and ".." not in Path(name).parts,
                "all complete ordinary unique first64 provenance members")
            data=tar.extractfile(member).read();need(len(data)==member.size,"complete first64 provenance member")
            seen.add(name)
            if name.startswith("first64/"):
                rel=name.removeprefix("first64/");target=root/rel
                need(data==read(target),"every original first64 provenance control still equals the exact published bytes")
                original[rel]=identity(target);watched[str(target)]=original[rel]
                if name==checkpoint_member:need(data==checkpoint_raw,"exact complete accepted checkpoint is in the precise provenance member")
            else:metadata[name]=data
    need(len(seen)==53 and len(original)==50 and checkpoint_member in seen
        and set(metadata)=={"evidence/actual-sdk-records.json","evidence/complete-first64-files.json","evidence/summary.json"},
        "whole original first64 provenance census and checkpoint inclusion")
    summary=document(metadata["evidence/summary.json"])
    need(summary["native_archive"]==archive and summary["completed_cases"]==64 and summary["completed_batches"]==1
        and summary["source_sha256"]==SOURCE and summary["native_sha256"]==NATIVE
        and summary["actual_native_and_pure_replay"] is True,"same complete published first64 numerical provenance")
    for path in (native_path,record/archive["manifest"],record/checkpoint["batch_report"]):watched[str(path)]=identity(path)
    return dict(batch=0,cases=64,record=str(record),native_git_path=native_git,native_archive=archive,
        checkpoint=identity(checkpoint_path),checkpoint_provenance_member=checkpoint_member,
        provenance_git_path=provenance_git,provenance=dict(bytes=len(provenance),sha256=hashlib.sha256(provenance).hexdigest(),
            git_blob_sha1=blob(provenance)),complete_original_provenance_files=original,
        all_53_provenance_members_read=True,all_native_archive_bytes_compared=True,
        exact_first64_union_checkpoint_and_git_bytes_bound=True)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    for n in ("repository","manifest","output"):ap.add_argument("--"+n,type=Path,required=True)
    ap.add_argument("--parent",required=True);ap.add_argument("--branch",required=True)
    a=ap.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated complete raw assembly")
    need(a.branch=="codex/hia-length2-native215-complete-raw-20261214","exact new complete raw branch")
    os.umask(0o077);repo=a.repository.resolve(strict=True);manifest_path=a.manifest.resolve(strict=True);m=load(manifest_path)
    need(m["schema"]=="heptatorch.boundary215.complete-raw-publication-input.v1"
        and [x["worker_id"] for x in m["workers"]]==list(range(8)),"all eight explicit completed raw branches")
    union_root=Path(m["union_output"]).resolve(strict=True);union_path=union_root/"report.json";u=load(union_path)
    need(u["status"]=="PASS_ALL_29920_BOUNDARY215_NATIVE_AND_COMPLETE_RECOVERED_RAW_REPLAYS"
        and u["full29920_qualification_complete"] is True and u["source_sha256"]==SOURCE and u["native_sha256"]==NATIVE
        and u["completed_cases"]==29920 and u["completed_batches"]==484
        and u["frames"]==448800 and u["owner_observations"]==1555840 and u["ordered_events"]==2004640,
        "actual complete original numerical and Owner union before raw assembly")
    union_summary={k:u[k] for k in ("status","completed_cases","completed_batches","frames","owner_observations",
        "ordered_events","actual_counts","capture_origins","full29920_qualification_complete")}
    union_authority=terminal(m["union_authority"],union_root,{UNION_READER},union_summary)
    need(len(u["archives"])==484 and all(type(x["batch"]) is int for x in u["archives"])
        and len({x["batch"] for x in u["archives"]})==484,"exact original archive list without duplicate batches")
    archives={x["batch"]:x for x in u["archives"]}
    need(sorted(archives)==list(range(484)),"whole original complete union archive set")
    controls=Path(m["controls"]).resolve(strict=True);receipt=load(controls/"archive-receipt.json")
    need(receipt["status"]=="PASS_COMPLETE_UNION_CONTROL_ARCHIVE_AND_ALL_RAW_BATCH_MAPPING"
        and receipt["whole_actual_union_report"]==identity(union_path)
        and receipt["whole_actual_union_authority"]==identity(m["union_authority"])
        and receipt["every_archive_member_fully_read_back"] is True and receipt["all_original_input_files_unchanged"] is True,
        "whole actual complete source/control archive bound to this successful union")
    need(identity(controls/"complete-controls.tar.xz")=={k:receipt["archive"][k] for k in ("bytes","sha256")}
        and identity(controls/"files.json")==receipt["manifest"]
        and identity(controls/"batch-coverage.json")==receipt["batch_coverage"],"whole unchanged complete control archive and indices")
    out=a.output.absolute();need(out.is_relative_to(DATA),"all final private objects/index/receipts remain in task-owned data")
    out.mkdir(parents=True,exist_ok=False);objects=out/"objects";objects.mkdir();(out/"git").mkdir()
    watched={str(manifest_path):identity(manifest_path),str(union_path):identity(union_path),str(Path(m["union_authority"]).resolve()):identity(m["union_authority"])}
    rows=[];all_batches=set();all_cases=set();alternates={str(repo/".git/objects")};expected_git={};parents=[a.parent]
    for entry in m["workers"]:
        i=entry["worker_id"];root=Path(entry["output"]).resolve(strict=True);p=root/"report.json";r=load(p)
        need(r["status"]=="PASS_ALL_ASSIGNED_COMPLETE_RAW_BATCHES_PUBLISHED_AND_READ_BACK"
            and r["worker"]==i and r["source_sha256"]==SOURCE and r["native_sha256"]==NATIVE
            and r["driver"]["sha256"] in DRIVERS and r["publisher"]["sha256"]==PUBLISHER
            and r["full29920_qualification_claimed_by_publication"] is False
            and r["worker_qualification_claimed"] is False and r["no_raw_evidence_deleted"] is True,
            "actual unchanged whole completed publication producer and scope")
        expected=[j for j in range(1,484) if (j-1)%8==i]
        need(r["published_batches"]==r["expected_batches"]==expected
            and r["published_cases"]==sum(len(specification(j)) for j in expected)
            and r["published_parts"]==len(r["parts"]),"exact whole assigned raw denominator")
        summary={k:r[k] for k in ("status","worker","final_commit","published_cases","published_parts",
            "published_files","full29920_qualification_claimed_by_publication")}
        auth=terminal(entry["authority"],root,DRIVERS,summary)
        qargs=auth["request"]["args"];need(qargs[qargs.index("--worker-id")+1]==str(i),"actual publication worker identity")
        prefix=PREFIX+"/worker-"+str(i);expected_files={};seen=[];parts=[]
        for part in r["parts"]:
            number=part["part"];indices=part["batches"]
            need(number==len(parts)+1 and indices==sorted(indices) and len(indices)==len(set(indices))
                and not set(indices).intersection(seen) and set(indices).issubset(expected),"all complete published parts without overlaps")
            need(part["cases"]==sum(len(specification(j)) for j in indices),"whole actual part case count")
            if parts:need(part["parent"]==parts[-1]["commit"],"exact confirmed part parent chain")
            required={prefix+"/publication/part-"+str(number).zfill(4)+".json"}
            file_map={x["path"]:x for x in part["files"]}
            for j in indices:
                name="batch-"+str(j).zfill(6);arc=archives[j]
                need(arc["worker_id"]==i and arc["cases"]==len(specification(j)),"same whole qualified numerical batch")
                for typ,suffix in (("batches",".tar.gz"),("checkpoints",".json")):
                    target=prefix+"/"+typ+"/"+name+suffix;required.add(target)
                    item=file_map[target]
                    source=Path(arc["record"])/(arc["archive"]["file"] if typ=="batches" else "checkpoints/"+name+".json")
                    expected_pin={k:arc["archive"][k] for k in ("bytes","sha256")} if typ=="batches" else arc["checkpoint"]
                    need(Path(item["source"]).resolve(strict=True)==source.resolve(strict=True)
                        and {k:item[k] for k in ("bytes","sha256")}==expected_pin,
                        "exact actual complete numerical archive/checkpoint published at the explicit path")
            need(set(file_map)==required and len(file_map)==len(part["files"]),"all and only original complete part files")
            for path,item in file_map.items():
                need(path not in expected_files,"no raw publication path overwritten between parts")
                raw=read(item["source"]);pin=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
                need(pin=={k:item[k] for k in ("bytes","sha256")},"whole original actual published input bytes still unchanged")
                oid=blob(raw);need("git_blob_sha1" not in item or oid==item["git_blob_sha1"],"same complete raw Git content identity")
                expected_files[path]=oid;watched[item["source"]]=pin
            parts.append(part);seen.extend(indices)
        need(sorted(seen)==expected and len(expected_files)==r["published_files"]
            and parts[-1]["commit"]==r["final_commit"],"whole final raw tree population and exact last confirmed commit")
        for j in seen:
            need(j not in all_batches and not all_cases.intersection(specification(j)),"all original raw assignments exactly once")
            all_batches.add(j);all_cases.update(specification(j))
        need(r["branch"]=="codex/hia-length2-native215-recovered-raw-w"+str(i)+"-20261214","exact original independent raw branch")
        candidate=root/"objects"
        if candidate.exists():alternates.add(str(candidate.resolve(strict=True)))
        if "explicit_resumption" in r:
            old=Path(r["explicit_resumption"]["original_failed_owner"]).resolve(strict=True)
            alternates.add(str((old/"objects").resolve(strict=True)))
        for path in alternates:
            need(path==str(repo/".git/objects") or Path(path).is_relative_to(DATA),"only original shared read-only objects and explicit task data alternates")
        expected_git[i]=expected_files;parents.append(r["final_commit"])
        rows.append(dict(worker_id=i,branch=r["branch"],commit=r["final_commit"],prefix=prefix,files=len(expected_files),
            cases=r["published_cases"],batches=expected,authority=auth,whole_report=identity(p),report_source=str(p),
            whole_report_text=read(p).decode(),whole_authority_text=read(entry["authority"]).decode()))
        watched[str(p)]=identity(p);watched[str(Path(entry["authority"]).resolve())]=identity(entry["authority"])
    need(sorted(all_batches)==list(range(1,484)) and sorted(all_cases)==list(range(64,29920)),"all remaining29856 raw cases exactly once before first64 Git binding")
    parents.extend(EXTRA_PARENTS);need(len(set(parents))==len(parents),"all independent raw parents preserved exactly once")
    env=dict(os.environ)
    for k in ("GIT_DIR","GIT_WORK_TREE","GIT_COMMON_DIR","GIT_INDEX_FILE","GIT_OBJECT_DIRECTORY","GIT_ALTERNATE_OBJECT_DIRECTORIES"):env.pop(k,None)
    env.update(GIT_INDEX_FILE=str(out/"git-index"),GIT_OBJECT_DIRECTORY=str(objects),
        GIT_ALTERNATE_OBJECT_DIRECTORIES=":".join(sorted(alternates)),GIT_TERMINAL_PROMPT="0",
        GIT_AUTHOR_NAME="Codex",GIT_AUTHOR_EMAIL="codex@openai.com",GIT_COMMITTER_NAME="Codex",GIT_COMMITTER_EMAIL="codex@openai.com")
    steps=[]
    def git(*args,input=None,check=True):
        n=len(steps);base=out/"git"/str(n).zfill(3)
        result=subprocess.run(["git","-c","maintenance.auto=false","-c","gc.auto=0","-C",str(repo),*args],
            input=input,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env,timeout=1800)
        base.with_suffix(".stdout").write_bytes(result.stdout);base.with_suffix(".stderr").write_bytes(result.stderr)
        steps.append(dict(argv=list(args),exit_code=result.returncode,stdout=identity(base.with_suffix(".stdout")),stderr=identity(base.with_suffix(".stderr"))))
        if check:need(result.returncode==0,"Git assembly operation failed; full raw command outputs retained")
        return result
    def text(*args):return git(*args).stdout.decode().strip()
    def remote(branch):
        value=text("ls-remote","--heads","origin","refs/heads/"+branch)
        if not value:return None
        words=value.split();need(len(words)==2 and words[1]=="refs/heads/"+branch,"exact explicit remote branch");return words[0]
    real_index=repo/".git/index";index_before=identity(real_index)
    need(index_before["sha256"]==INDEX and text("rev-parse","HEAD")==HEAD,"whole original shared checkout HEAD and index")
    report=dict(schema="heptatorch.boundary215.complete-raw-multiparent-publication.v1",status="RUNNING",
        source=identity(Path(__file__)),input_manifest=identity(manifest_path),union=identity(union_path),
        union_authority=union_authority,workers=rows,parents=parents,branch=a.branch,steps=steps,
        shared_head_before=HEAD,shared_index_before=index_before,native_spawned_by_assembler=0,
        raw_sources_deleted=False,full_pytorch_rewrite_complete=False)
    try:
        need(remote(a.branch) is None,"only a new explicit complete raw branch")
        for row in rows:need(remote(row["branch"])==row["commit"],"all exact successful independent remote raw heads")
        for parent in parents:
            git("fetch","--no-write-fetch-head","--filter=blob:none","--no-tags","origin",parent)
            need(text("rev-parse",parent+"^{commit}")==parent,"exact complete retained parent")
        git("read-tree",a.parent)
        for row in rows:
            prefix=row["prefix"];raw=git("ls-tree","-r",row["commit"],"--",prefix).stdout.decode();found={}
            for line in raw.splitlines():
                meta,path=line.split("\t",1);mode,kind,oid=meta.split()
                need(mode=="100644" and kind=="blob" and path not in found,"whole ordinary unique complete raw subtree")
                found[path]=oid
            need(found==expected_git[row["worker_id"]],"complete actual Git tree exactly matches every whole qualified published archive/checkpoint")
            value=text("ls-tree",row["commit"],"--",prefix);meta,path=value.split("\t",1);mode,kind,tree=meta.split()
            need(path==prefix and mode=="040000" and kind=="tree","exact whole raw worker subtree")
            need(text("ls-tree",a.parent,"--",prefix)=="","new raw trees do not overwrite existing source evidence")
            for path,oid in sorted(found.items()):
                git("update-index","--add","--cacheinfo","100644",oid,path)
            row["subtree"]=tree
        first64=bind_first64(git,a.parent,archives[0],watched)
        need(not all_cases.intersection(range(64)),"first64 does not overlap any recovery raw assignment")
        all_cases.update(range(64));need(sorted(all_cases)==list(range(29920)),"all29920 exact raw Git mappings after complete first64 binding")
        report["first64"]=first64
        index_path=out/"publication-index.json"
        save(index_path,dict(schema="heptatorch.boundary215.all29920-complete-raw-index.v1",
            completed_cases=29920,completed_batches=484,source_sha256=SOURCE,native_sha256=NATIVE,
            actual_union=identity(union_path),actual_union_authority=union_authority,
            complete_controls_receipt=receipt,workers=rows,parents=parents,
            first64=first64,first64_commit=EXTRA_PARENTS[1],original_failed_partial_raw_parent=EXTRA_PARENTS[0],
            full_private_reference_commit=EXTRA_PARENTS[2],all_old_failures_preserved=True,
            all_independent_raw_branches_preserved=True,automatic_backward=False,full_pytorch_rewrite_complete=False))
        new_files=[(PREFIX+"/controls/"+name,controls/name) for name in
            ("complete-controls.tar.xz","files.json","batch-coverage.json","archive-receipt.json")]
        new_files.append((PREFIX+"/publication-index.json",index_path));staged=[]
        need(sum(path.stat().st_size for _,path in new_files)<=80000000,"whole new control/index publication remains at most80MB")
        for path,source in new_files:
            raw=read(source);need(len(raw)<100000000,"each explicit complete file below100MB")
            oid=text("hash-object","-w","--",str(source));need(oid==blob(raw),"whole complete control Git blob")
            git("update-index","--add","--cacheinfo","100644",oid,path)
            staged.append(dict(path=path,source=str(source),**identity(source),git_blob_sha1=oid))
        tree=text("write-tree","--missing-ok")
        for row in rows:
            need(text("rev-parse",tree+":"+row["prefix"])==row["subtree"],"whole rebuilt private-index raw subtree equals the exact qualified remote tree")
        argv=["commit-tree",tree]
        for parent in parents:argv.extend(["-p",parent])
        commit=git(*argv,input=b"Preserve complete29920 boundary215 raw evidence and every independent publication parent\n").stdout.decode().strip()
        need(text("rev-parse","HEAD")==HEAD and identity(real_index)==index_before,"whole shared checkout unchanged before explicit final push")
        report.update(status="PREPARED_COMPLETE_RAW_MULTIPARENT_COMMIT",commit=commit,tree=tree,staged=staged)
        save(out/"prepared.json",report)
        pushed=git("push","--porcelain","--force-with-lease=refs/heads/"+a.branch+":","origin",commit+":refs/heads/"+a.branch,check=False)
        need(remote(a.branch)==commit,"actual exact complete raw commit published and read back")
        for row in rows:need(remote(row["branch"])==row["commit"],"all independent raw branches retained at their exact heads")
        for path,pin in watched.items():need(identity(path)==pin,"all numerical/archive/publication evidence unchanged after final assembly")
        for item in staged:need(identity(item["source"])=={k:item[k] for k in ("bytes","sha256")},"all control/index sources unchanged")
        need(text("rev-parse","HEAD")==HEAD and identity(real_index)==index_before,"whole original shared checkout unchanged after final publication")
        report.update(status="PASS_ALL29920_RAW_TREES_CONTROLS_AND_PARENTS_PUBLISHED",
            remote_readback=commit,push_exit_code=pushed.returncode,completed_cases=29920,completed_batches=484,
            shared_head_after=HEAD,shared_index_after=index_before,shared_worktree_not_modified=True,
            independent_raw_heads_preserved=True,full29920_raw_publication_complete=True)
    except BaseException as e:report.update(status="FAIL_OR_INDETERMINATE_COMPLETE_RAW_PUBLICATION",error_type=type(e).__name__,error=str(e));raise
    finally:save(out/"report.json",report)
    print(json.dumps({k:report[k] for k in ("status","commit","tree","branch","remote_readback","completed_cases",
        "completed_batches","full29920_raw_publication_complete","shared_worktree_not_modified")},sort_keys=True),flush=True)
if __name__=="__main__":main()
