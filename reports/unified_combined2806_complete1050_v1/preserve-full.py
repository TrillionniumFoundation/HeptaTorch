import hashlib,importlib.util,inspect,json,pathlib,stat,sys,zipfile
root=pathlib.Path("/tmp/heptatorch-combined2806-profile-r52-v1")
packet=pathlib.Path("/tmp/heptatorch-combined2806-profile-r52-complete-packet-v1")
helpers=pathlib.Path("/tmp/heptatorch-combined2806-full4648-recovered-r52-v1/source")
source=root/"repository/tools/current_runtime/combined_matmul2806_v1/leaf/process.py"
assert hashlib.sha256(source.read_bytes()).hexdigest()=="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
spec=importlib.util.spec_from_file_location("complete_restore_process",source);p=importlib.util.module_from_spec(spec);sys.modules[spec.name]=p;spec.loader.exec_module(p)
folder=pathlib.Path("/tmp/heptatorch-combined2806-profile-full-restore-authority-v1");folder.mkdir(exist_ok=False)
target=pathlib.Path("/tmp/heptatorch-combined2806-profile-full-restored-v1")
packet_raw=(packet/"packet.json").read_bytes();packet_sha=hashlib.sha256(packet_raw).hexdigest();info=json.loads(packet_raw)
assert info["file_count"]==1050 and info["logical_bytes"]==327608259
command=[sys.executable,"-I","-S","-B",str(helpers/"restore.py"),"--package",str(packet),"--packet-sha256",packet_sha,"--output",str(target)]
(folder/"request.json").write_text(json.dumps({"argv":command,"cwd":"/tmp","timeout_seconds":300},sort_keys=True,indent=2)+"\n")
inspect.signature(p.execute).bind(command,folder,300,cwd="/tmp",mirror_stderr=True)
r=p.execute(command,folder,300,cwd="/tmp",mirror_stderr=True)
assert r["argv"]==command and r["exit_code"]==0 and r["stdout_EOF"] and r["stderr_EOF"] and not r["forced_cleanup"] and not r.get("timed_out") and not r.get("execution_error") and not r.get("cleanup_errors")
report_path=pathlib.Path(str(target)+"-restore-report.json");recovery=json.loads(report_path.read_bytes())
assert recovery["files"]==1050 and recovery["logical_bytes"]==327608259 and recovery["audit"]=={"original_path_read_attempts":0,"process_attempts":0}
zip_path=pathlib.Path("/tmp/HeptaTorch-unified-combined2806-complete-1050-files-ff865b61.zip")
pairs=[("package/"+q.relative_to(packet).as_posix(),q) for q in sorted(packet.rglob("*")) if q.is_file() and q.name!="complete.tar.xz"]
pairs += [("source/"+name,helpers/name) for name in ("capture.py","restore.py")]
pairs += [("independent-restore/"+q.name,q) for q in sorted(folder.iterdir()) if q.is_file()]
pairs += [("independent-restore/report.json",report_path)]
with zipfile.ZipFile(zip_path,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for name,q in pairs:
  i=zipfile.ZipInfo(name,date_time=(2026,12,17,0,0,0));i.create_system=3;i.external_attr=(stat.S_IFREG|stat.S_IMODE(q.stat().st_mode))<<16;i.compress_type=zipfile.ZIP_DEFLATED;z.writestr(i,q.read_bytes())
with zipfile.ZipFile(zip_path) as z:
 assert z.namelist()==[n for n,q in pairs]
 for n,q in pairs:assert z.read(n)==q.read_bytes() and stat.S_IMODE(z.getinfo(n).external_attr>>16)==stat.S_IMODE(q.stat().st_mode)
b=zip_path.read_bytes()
proof={"status":"PASS_FULL1050_RESTORE_AND_COMPLETE_LIBRARY_ZIP","file":str(zip_path),"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"members":len(pairs),"original_files":1050,"original_bytes":327608259,"packet_sha256":packet_sha,"archive":info["archive"],"restore_exit_code":r["exit_code"],"original_path_reads":0,"numerical_execution_repeated":False}
pathlib.Path("/tmp/heptatorch-combined2806-profile-full-library-proof-v1.json").write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n")
print(json.dumps(proof),flush=True)
