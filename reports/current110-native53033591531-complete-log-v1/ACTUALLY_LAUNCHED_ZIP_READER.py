#!/usr/bin/env python3
"""Read every byte of one fixed original CI artifact; execute no archived code."""
import base64, hashlib, json, os, resource, signal, stat, struct, time, zipfile, zlib
from pathlib import Path, PurePosixPath
ZIP = Path("/workspace/scratch/d5c0a953b5f8/native-audit-cp148/heptatorch-native-53033591531-original.zip")
OUT = Path("/tmp/heptatorch-native53033591531-cp148-v1")
EXPECTED = {"bytes": 31516110, "sha256": "b8e41fecb79cf3274bb0292d606cbc9e60c3a5b7d4710a0cd6455f9e4d24a2cd"}
HEAD = "5df7a9d5a09760d514a36df74ff45b8c2cd06876"
OLD_LOCAL_IMAGE = "fd2290954eef229597dab3bcc5bd08771ba84d2ac7d26feed7544d6cea8182b1"
LIMITS = {"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096}
def require(ok, message):
    if not ok: raise ValueError(message)
def pin(data):
    return {"bytes":len(data), "sha256":hashlib.sha256(data).hexdigest()}
def version(p):
    s=p.stat()
    return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def dump(p, value):
    p.write_text(json.dumps(value,ensure_ascii=True,sort_keys=True,indent=2)+"\n",encoding="utf-8")
def main():
    started=time.monotonic()
    resource.setrlimit(resource.RLIMIT_CPU,(90,90))
    resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824))
    signal.alarm(120)
    os.nice(19)
    OUT.mkdir()
    files=OUT/"files"; files.mkdir()
    before=version(ZIP); raw=ZIP.read_bytes()
    require(pin(raw)==EXPECTED,"fixed original ZIP length/hash")
    eocd=raw.rfind(b"PK\x05\x06")
    require(eocd>=0 and eocd+22+struct.unpack_from("<H",raw,eocd+20)[0]==len(raw),"ZIP exact EOF")
    rows=[]
    with zipfile.ZipFile(ZIP) as archive:
        infos=archive.infolist()
        require(len(infos)==543 and sum(x.file_size for x in infos)==173379489,"fixed whole member population")
        require(len({x.filename for x in infos})==len(infos),"duplicate member")
        for info in infos:
            path=PurePosixPath(info.filename)
            require(not path.is_absolute() and str(path)==info.filename and all(x not in ("..",".","") for x in path.parts),"unsafe member path")
            require(not info.is_dir() and not info.flag_bits&1,"directory or encrypted member")
            require(not stat.S_ISLNK(info.external_attr>>16),"symlink member")
            dest=files.joinpath(*path.parts);dest.parent.mkdir(parents=True,exist_ok=True)
            h=hashlib.sha256();g=hashlib.sha1(("blob "+str(info.file_size)+"\0").encode());crc=0;n=0
            with archive.open(info) as src, dest.open("xb") as dst:
                while True:
                    b=src.read(1048576)
                    if not b:break
                    n+=len(b);require(n<=info.file_size,"member expansion")
                    h.update(b);g.update(b);crc=zlib.crc32(b,crc);dst.write(b)
            require(n==info.file_size and crc==info.CRC,"member EOF/CRC")
            rows.append({"path":info.filename,"bytes":n,"sha256":h.hexdigest(),"git_blob_sha1":g.hexdigest(),"crc32":format(crc,"08x"),"compressed_bytes":info.compress_size,"compression":info.compress_type,"whole_EOF":True})
    require(version(ZIP)==before and pin(ZIP.read_bytes())==EXPECTED,"original ZIP changed")
    index={r["path"]:r for r in rows}
    def data(name):return (files/name).read_bytes()
    def obj(name):return json.loads(data(name))
    def check(name, expected):
        r=index[name];require(all(r[k]==expected[k] for k in ("bytes","sha256")),"content binding "+name)
    build=obj("native/result/cold/build.json")
    require(build["status"]=="PASS_NATIVE_BUILD_ONLY" and build["limits"]==LIMITS,"original build status and limits")
    require(build["units_planned"]==64 and len(build["units"])==64 and len(build["processes"])==65,"original 65 population")
    require(not build["objects_reused"] and not build["result_executable_executed"] and not build["runtime_qualified"],"original scope")
    for p in build["processes"]:
        require(p["started"] and p["exit_code"]==0 and p["stdout_EOF"] and p["stderr_EOF"] and p["stderr_bytes"]==0 and not p.get("timed_out",False),"original process completion")
    for u,p in zip(build["units"],build["processes"]):
        require(u["name"]==p["name"],"unit process order")
        source="native/result/cold/"+u["name"]+".hepta"
        target="native/result/cold/"+u["name"]+".o"
        check(source,{"bytes":p["input_bytes"],"sha256":u["source_sha256"]})
        check(target,{"bytes":u["object_bytes"],"sha256":u["object_sha256"]})
        require(index[target]["sha256"]==p["stdout_sha256"] and index[source]["sha256"]==p["input_sha256"],"process content pair")
        require(index[target]["bytes"]<=LIMITS["object_bytes"] and index[source]["bytes"]<=LIMITS["source_bytes"],"original per unit bounds")
        require(index["native/result/cold/"+u["name"]+".stderr"]["bytes"]==0,"complete compiler stderr")
    check("native/result/cold/heptatorch",{"bytes":build["native_bytes"],"sha256":build["native_sha256"]})
    check("native/result/cold/runtime.hepta",{"bytes":15674964,"sha256":"917d6c66328fd743545e338ba41b0d05179e8090ed2699c5cce6c80305fc71d2"})
    p=build["processes"][-1]
    require(p["name"]=="link","final process")
    check("native/result/cold/link.request.bin",{"bytes":p["input_bytes"],"sha256":p["input_sha256"]})
    require(index["native/result/cold/link.stderr"]["bytes"]==0,"link stderr")
    require(p["stdout_sha256"]==build["native_sha256"] and p["stdout_bytes"]==build["native_bytes"],"link output binding")
    require(build["native_bytes"]<=LIMITS["image_bytes"] and p["input_bytes"]<=LIMITS["link_bytes"],"image/request limits")
    stages={}
    for stage,nice in (("source",0),("toolchain",19),("native",0),("machine",19)):
        r=obj(stage+"/REPORT.json");p=r["process"];lim=r["limits"]
        require(r["head"]==HEAD and r["status"].startswith("PASS_"),"stage exact original head/status")
        require(p["exit_code"]==0 and p["child_reaped"] and p["stdout_EOF"] and p["stderr_EOF"] and p["all_child_processes_terminated"],"stage original process")
        require(lim["aggregate_memory_max_bytes"]==4294967296 and lim["runtime_max_seconds"]==600 and lim["nice"]==nice,"original observed stage bounds")
        require(lim["properties"]["MemoryMax"]=="4294967296" and lim["properties"]["KillMode"]=="control-group" and lim["properties"]["RuntimeMaxUSec"]=="10min","original systemd enforcement")
        require(lim["cgroup"] in lim["cgroup_membership"] and lim["service"] in lim["cgroup"],"stage cgroup identity")
        for events in (lim["memory_events_before"],r["memory_events_after"]):
            ev=dict(x.split() for x in events.splitlines())
            require(all(int(ev.get(k,0))==0 for k in ("max","oom","oom_kill","oom_group_kill")),"original resource breach")
        for stream in ("stdout","stderr"):
            check(stage+"/child."+stream,p[stream])
        require(p["stderr"]["bytes"]==0,"stage stderr empty")
        stages[stage]={"status":r["status"],"elapsed_seconds":p["elapsed_seconds"],"cgroup":lim["cgroup"],"nice":lim["nice"],"memory_max_bytes":lim["aggregate_memory_max_bytes"],"runtime_max_seconds":lim["runtime_max_seconds"],"full_original_report":index[stage+"/REPORT.json"]}
    tools=obj("toolchain/build/build.json")
    require(tools["actual_native_processes"]==4 and len(tools["processes"])==4,"original toolchain four")
    for p in tools["processes"]:
        require(p["started"] and p["exit_code"]==0 and p["stdout_EOF"] and p["stderr_EOF"] and p["stderr"]["bytes"]==0 and not p["timed_out"],"toolchain process completion")
    machine=obj("machine/result/REPORT.json")
    for key in ("all110_files_fully_read","all14_limits_unchanged","all64_call_matrices_recomputed","all64_machine_frames_decoded","all65_products_fully_read","original65_process_records_fully_verified","whole_stack_longest_path_recomputed"):
        require(machine[key] is True,"original machine "+key)
    require(machine["units_decoded"]==64 and machine["image_headroom_bytes"]==57344 and not machine["native_execution"],"machine original scope")
    transport=OUT/"transport";transport.mkdir();parts=[]
    for i,off in enumerate(range(0,len(raw),262144)):
        b=raw[off:off+262144]
        part={"schema":"heptatorch.original-ci-artifact.transport-part.v1","artifact_id":18366340266,"archive":EXPECTED,"index":i,"offset":off,**pin(b),"base64":base64.b64encode(b).decode("ascii")}
        path=transport/(str(i).zfill(3)+".json");dump(path,part);parts.append({"path":path.name,"offset":off,"raw":pin(b),"serialized":pin(path.read_bytes())})
    dump(transport/"MANIFEST.json",{"schema":"heptatorch.original-ci-artifact.transport.v1","archive":EXPECTED,"run_id":53033591531,"artifact_id":18366340266,"parts":parts,"complete_original_zip_preserved":True})
    report={"schema":"heptatorch.original-native-ci-whole-artifact-readback.v1","status":"PASS_COMPLETE_ORIGINAL_ZIP_ALL543_AND_NATIVE64_BINDINGS","run_id":53033591531,"job_id":164215772593,"artifact_id":18366340266,"head":HEAD,"archive":EXPECTED,"original_local_archive_image_sha256":OLD_LOCAL_IMAGE,"original_local_image_bytes_recovered":build["native_sha256"]==OLD_LOCAL_IMAGE,"image":index["native/result/cold/heptatorch"],"member_count":len(rows),"decoded_bytes":sum(x["bytes"] for x in rows),"members":rows,"ZIP_EOF_CRC_and_all_SHA256":True,"original_native_processes":65,"original_toolchain_processes":4,"all64_sources_objects_bound":True,"stages":stages,"stack":build["stack"],"limits":LIMITS,"all14_limits_unchanged":True,"reader_cpu_seconds_limit":90,"reader_wall_seconds_limit":120,"reader_RLIMIT_AS_bytes":1073741824,"reader_nice":os.getpriority(os.PRIO_PROCESS,0),"reader_elapsed_seconds":time.monotonic()-started,"archived_code_executed":False,"fresh_native_execution":False,"original_result_execution":False,"numerical_qualification":None,"full_SOURCE_admission":None,"full_pytorch_rewrite_complete":False}
    dump(OUT/"REPORT.json",report)
    signal.alarm(0)
    print(json.dumps({"status":report["status"],"report":pin((OUT/"REPORT.json").read_bytes()),"output":str(OUT),"elapsed_seconds":report["reader_elapsed_seconds"],"image":report["image"],"old_local_image_recovered":report["original_local_image_bytes_recovered"],"transport_parts":len(parts)},sort_keys=True))
if __name__=="__main__":main()

