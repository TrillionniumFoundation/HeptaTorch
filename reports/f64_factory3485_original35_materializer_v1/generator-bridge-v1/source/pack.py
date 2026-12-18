"""Preserve all Generator bridge source attempts and actual ordinary-Python results."""
import hashlib
import json
import os
from pathlib import Path
import stat
import zipfile

TASKS=[Path("/dev/shm/heptatorch-materializer-generator-bridge-c10d-v"+str(i)) for i in (1,2,3,4)]
OUTPUT=Path("/dev/shm/heptatorch-materializer-generator-publication-c10d-v1")
PREFIX="reports/f64_factory3485_original35_materializer_v1/generator-bridge-v1"
LIVE="tools/current_runtime/f64_factory3485_original35_materializer_v1"
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")


def need(ok,message):
    if not ok:raise ValueError("Generator source preservation: "+message)


def encoded(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()


def sha(raw):return hashlib.sha256(raw).hexdigest()


def state(st):return {x:getattr(st,x) for x in FIELDS}


def inspect(path):
    st=path.lstat()
    need(path.resolve(strict=True)==path and stat.S_ISREG(st.st_mode) and st.st_nlink==1,
         "ordinary complete source file: "+str(path))
    h=hashlib.sha256();g=hashlib.sha1(b"blob "+str(st.st_size).encode()+b"\0");n=0
    with path.open("rb") as stream:
        need(state(os.fstat(stream.fileno()))==state(st),"same original opened file")
        while block:=stream.read(1048576):h.update(block);g.update(block);n+=len(block)
        need(state(os.fstat(stream.fileno()))==state(st),"full original file unchanged through EOF")
    need(state(path.lstat())==state(st) and n==st.st_size,"whole original file stable")
    return dict(path=str(path),bytes=n,sha256=h.hexdigest(),git_sha=g.hexdigest(),
                mode=stat.S_IMODE(st.st_mode),physical=state(st))


def write(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as f:f.write(raw)
    need(path.read_bytes()==raw,"whole new result readback")


def parse(path):return json.loads(path.read_bytes())


def main():
    need(not OUTPUT.exists(),"new independent publication namespace")
    OUTPUT.mkdir()
    rows={};directories={}
    for number,root in enumerate(TASKS,1):
        need(root.is_dir() and not root.is_symlink(),"all existing complete original attempts")
        prefix="attempt-v"+str(number)
        directories[prefix]=stat.S_IMODE(root.stat().st_mode)
        for directory,dirs,files in os.walk(root,followlinks=False):
            directory=Path(directory)
            for name in dirs:
                p=directory/name;need(not p.is_symlink() and p.is_dir(),"no linked source directory")
                directories[prefix+"/"+p.relative_to(root).as_posix()]=stat.S_IMODE(p.stat().st_mode)
            for name in files:
                p=directory/name;rows[prefix+"/"+p.relative_to(root).as_posix()]=inspect(p)
    for name,digest in [
        ("actual3485.hepta","8c029f6c60b42868399a68e35f25742d3d593ad6635427e83d4c4cb6b65bb84f"),
        ("canonical800.hepta","aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c")]:
        p=Path("/workspace/scratch/c10d27f434b9/f64-factory3485-resource37-audit-join-c10d-v1/source-inputs")/name
        record=inspect(p);need(record["sha256"]==digest,"full actual/canonical source subject")
        rows["source-inputs/"+name]=record
    directories["source-inputs"]=0o755;directories["preservation-source"]=0o755
    rows["preservation-source/pack.py"]=inspect(Path(__file__).resolve())
    last=TASKS[-1]
    focused=parse(TASKS[2]/"controls-actual-v1/report.json")
    focused_terminal=parse(TASKS[2]/"control-process-v1/terminal.json")
    original=parse(last/"original-controls-actual-v1/report.json")
    original_terminal=parse(last/"original-control-process-v1/terminal.json")
    need(focused["status"]=="PASS_GENERATOR_SOURCE_ADAPTER_AND_COMPLETE_INVERSES_ONLY"
         and focused["source_gate_positives"]==4 and focused["rejected_controls"]==22
         and focused["source_inputs_before"]==focused["source_inputs_after"],"complete focused source gate")
    need(original["status"]=="PASS_MATERIALIZER_SOURCE_PHASE_ONE_ONLY"
         and original["rejected_controls"]==22 and original["actual_twelve_domain_source_entry_executions"]==1
         and original["complete_domains_per_execution"]==12
         and original["all_inputs_before"]==original["all_inputs_after"],"complete original source gate")
    for terminal in [focused_terminal,original_terminal]:
        need(terminal["exit_code"]==0 and terminal["timed_out"] is False
             and terminal["stdout"]["eof"] is True and terminal["stderr"]["eof"] is True
             and terminal["stderr"]["bytes"]==0 and terminal["source_unchanged"],"actual clean terminal")
    manifest=dict(schema="heptatorch.materializer.generator.complete-originals.v1",
        source_only=True,files=rows,directories=directories,
        original_files=len(rows),original_bytes=sum(row["bytes"] for row in rows.values()),
        original_attempts=4,native_executed=False,Torch_executed=False,actual_cold_profile_admitted=False)
    manifest_raw=encoded(manifest);write(OUTPUT/"complete-file-manifest.json",manifest_raw)
    archive=OUTPUT/"CompleteOriginal35GeneratorBridgeSourcesAndControls_v1.zip"
    def info(name,mode,directory=False):
        value=zipfile.ZipInfo(name+("/" if directory else ""),(2020,1,1,0,0,0));value.create_system=3
        value.external_attr=((stat.S_IFDIR if directory else stat.S_IFREG)|mode)<<16
        if directory:value.external_attr|=0x10
        value.compress_type=zipfile.ZIP_DEFLATED;value._compresslevel=9
        return value
    with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=9,allowZip64=True) as output:
        for name,mode in sorted(directories.items()):output.writestr(info(name,mode,True),b"")
        for name,row in sorted(rows.items()):
            p=Path(row["path"]);need(inspect(p)==row,"entire original input unchanged before archival")
            with p.open("rb") as src,output.open(info(name,row["mode"]),"w",force_zip64=True) as dst:
                while block:=src.read(1048576):dst.write(block)
        output.writestr(info("complete-file-manifest.json",0o644),manifest_raw)
    verification=[]
    with zipfile.ZipFile(archive) as z:
        infos=z.infolist();need(len({x.filename for x in infos})==len(infos),"unique complete archive names")
        need({x.filename for x in infos}==set(rows)|{x+"/" for x in directories}|{"complete-file-manifest.json"},
             "no missing or extra original member")
        for item in infos:
            mode=(item.external_attr>>16)&0o177777
            if item.is_dir():
                need(stat.S_ISDIR(mode) and stat.S_IMODE(mode)==directories[item.filename[:-1]]
                     and z.read(item)==b"","whole original directory mode and CRC")
                continue
            need(stat.S_ISREG(mode),"ordinary archived file")
            h=hashlib.sha256();length=0
            with z.open(item) as stream:
                while block:=stream.read(1048576):h.update(block);length+=len(block)
            if item.filename=="complete-file-manifest.json":
                need(z.read(item)==manifest_raw and stat.S_IMODE(mode)==0o644,"whole exact original census")
            else:
                row=rows[item.filename]
                need(length==row["bytes"] and h.hexdigest()==row["sha256"]
                     and stat.S_IMODE(mode)==row["mode"],"every original byte, mode, CRC and EOF")
                verification.append(dict(name=item.filename,bytes=length,sha256=h.hexdigest(),mode=row["mode"]))
    need(all(inspect(Path(row["path"]))==row for row in rows.values()),"all original source physical identities unchanged")
    archive_row=inspect(archive)
    parts=[];join=hashlib.sha256();joined=0
    repo=OUTPUT/"repository";reports=repo/PREFIX
    with archive.open("rb") as stream:
        index=0
        while raw:=stream.read(196608):
            name=f"archive/part-{index:04d}.bin";p=reports/name;write(p,raw)
            parts.append(dict(path=name,bytes=len(raw),sha256=sha(raw),
                              git_sha=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()))
            join.update(raw);joined+=len(raw);index+=1
    need(joined==archive_row["bytes"] and join.hexdigest()==archive_row["sha256"],"all parts join to the whole original ZIP")
    write(reports/"archive/join.json",encoded(dict(schema="heptatorch.lossless-original-zip-parts.v1",
        original_name=archive.name,original=archive_row,parts=parts,part_max_bytes=196608,
        every_part_complete=True,joined_bytes=joined,joined_sha256=join.hexdigest())))
    write(reports/"archive/complete-file-manifest.json",manifest_raw)
    write(reports/"archive/readback.json",encoded(dict(schema="heptatorch.materializer.generator.archive-readback.v1",
        archive=archive_row,files=verification,directories=directories,
        whole_member_population_equal=True,all_SHA256_modes_CRC_EOF=True,
        all_original_physical_inputs_unchanged=True)))
    for relative in [LIVE+"/derive.py",LIVE+"/prepare_execution.py",LIVE+"/generator_bridge.py",LIVE+"/README.md",
                     "tests/f64_factory3485_original35_materializer_v1/controls.py"]:
        write(repo/relative,(last/"repository"/relative).read_bytes())
    copies=[
        ("source-check-v1","source-check-v1",last),
        ("focused-current-controls","controls-actual-v1",TASKS[2]),
        ("focused-current-process","control-process-v1",TASKS[2]),
        ("original-current-process","original-control-process-v1",last),
        ("failed-focused-process","control-process-v1",TASKS[0]),
        ("failed-original-report-process","original-control-process-v1",TASKS[2]),
    ]
    for target,relative,root in copies:
        for p in sorted((root/relative).rglob("*")):
            if p.is_file():write(reports/target/p.relative_to(root/relative),p.read_bytes())
    for name in ["controls.py","run_controls.py","integrate.py","run_original_controls.py",
                 "controls-v2-inverse.json","profile-lock-increment-inverse.json",
                 "original-controls-increment-inverse.json","original-controls-report-correction-inverse.json",
                 "original-controls-controller-inverse.json","readme-parent-inverse.json",
                 "tool-observations.json","independent-review-observation.json"]:
        write(reports/"source"/name,(last/name).read_bytes())
    for name in ["report.json","prepare-whole-inverse.json","command-whole-inverse.json"]:
        write(reports/"original-current-controls"/name,(last/"original-controls-actual-v1"/name).read_bytes())
    write(reports/"source/pack.py",Path(__file__).read_bytes())
    qualification=dict(schema="heptatorch.materializer.generator.source-qualification.v1",
        status="PASS_COMPLETE_GENERATOR_SOURCE_BRIDGE_AND_CONTROL_REPLAYS_ONLY",
        live_profile_sha256="1bd1f847ea24d4700155831aa54fbd1ea7191c2710697e31202741614464f560",
        live_runtime_reader_sha256="b86a380ad2686c1b62e54abe9f22e958f7da5611129d4394dd7518d1cd4b1e24",
        focused_source_gate=dict(positives=4,refusals=22,terminal=focused_terminal),
        original_source_gate=dict(complete_twelve_domain_executions=1,refusals=22,inputs=len(original["all_inputs_before"]),
                                  terminal=original_terminal,whole_source_report=original["full_source_certificate"]),
        complete_archive=archive_row,complete_original_files=len(rows),
        complete_original_bytes=sum(row["bytes"] for row in rows.values()),archive_parts=len(parts),
        preserved_failures=[
            dict(attempt="v1",kind="projected one-file fixture refused by intact original205 population gate"),
            dict(attempt="v3",kind="original source controls completed but report serialization failed on shadowed bytes label")],
        original206_materialized=False,original221_inputs_materialized=False,original33_source_gates_executed=False,
        original6_Generator_processes_executed=False,actual_cold_profile_admitted=False,
        synthetic_profile_used_as_admission=False,native_executed=False,Torch_executed=False,full_original35_qualified=False)
    write(reports/"qualification.json",encoded(qualification))
    final=[]
    for p in sorted(repo.rglob("*")):
        if p.is_file():
            row=inspect(p);final.append(dict(path=p.relative_to(repo).as_posix(),local=str(p),
                 bytes=row["bytes"],sha256=row["sha256"],git_sha=row["git_sha"]))
    write(OUTPUT/"publish-manifest.json",encoded(dict(schema="heptatorch.materializer.generator.publication.v1",
        files=final,count=len(final),bytes=sum(row["bytes"] for row in final))))
    print(json.dumps(dict(status=qualification["status"],archive_bytes=archive_row["bytes"],
        archive_sha256=archive_row["sha256"],original_files=len(rows),original_bytes=manifest["original_bytes"],
        parts=len(parts),publish_files=len(final),publish_bytes=sum(row["bytes"] for row in final)),sort_keys=True))


if __name__=="__main__":main()
