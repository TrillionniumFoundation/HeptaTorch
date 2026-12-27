import ast,base64,hashlib,json,os,pathlib,stat,struct,sys,traceback,zlib
P=pathlib.Path;F=P("/home/qq/HeptaTorch-work/r47-case397400-original64-numeric-v1");O=F/"failure-metadata-v1";O.mkdir(parents=True,exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return{k:e[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path,expected=None):
 p=P(path);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1;b=f.read();z=os.fstat(f.fileno())
 s=p.lstat();assert all(getattr(a,k)==getattr(z,k)==getattr(s,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
 if expected is not None:assert pin(b)==ident(expected),(str(p),pin(b),expected)
 return b,dict(device=a.st_dev,inode=a.st_ino,size=a.st_size,mode=a.st_mode,nlink=a.st_nlink,mtime_ns=a.st_mtime_ns,ctime_ns=a.st_ctime_ns)
def put(name,b):
 p=O/name
 if not isinstance(b,bytes):b=enc(b)
 with p.open("xb")as f:f.write(b)
 assert read(p)[0]==b
 return dict(path=str(p),**pin(b))
selfpin=put("COLLECTOR.py",sys.orig_argv[-1].encode())
def raw(rel):return read(F/rel)[0]
H=json.loads(raw("original-cold-v1/HANDOFF.json"));R=json.loads(read(H["report"]["path"],H["report"])[0]);Jb=read(F/"original-cold-v1/cold/build.json",dict(bytes=51455,sha256="ac946b5bfe259782c6bab8a9cb107474a3fe7ddabe5a5d2602534cb3c312fa96"))[0];J=json.loads(Jb)
receipt=json.loads(read(F/"operator-cold-v1/RECEIPT.json",dict(bytes=9841,sha256="c799368e6bdc4f2e24aa65977d8712d7a8c4bfd5d4034d7d15f955bb76f31e86"))[0])
q=json.loads(raw("controls-v1/REQUEST.json"));launch=json.loads(raw("controls-v1/LAUNCH.json"))
assert R["status"]==H["status"]=="FAIL_CUMULATIVE_SOURCE_ORIGINAL64_COLD"and H["native"]is None and H["original65"]is None
assert R["compiler_executed"]is True and R["native_executed"]is False and R["Torch_executed"]is False
assert J["status"]=="FAIL"and J["error"]=="native tool refused: scan3920v1_27"and J["units_planned"]==64
assert len(J["processes"])==len(R["children"])==29 and len(J["units"])==28
assert receipt["exit_code"]==1 and receipt["output_complete"]and receipt["observation_check"]and not receipt["supervisor_timeout"]and receipt["error"]is None
assert receipt["timeout_seconds"]==600 and receipt["memory_max_bytes"]==4294967296
assert receipt["command"]==[launch["executable"],*launch["args"]]and receipt["cwd"]==launch["cwd"]
assert raw("controls-v1/REQUEST.json")==read(receipt["stdin"]["path"],receipt["stdin"])[0]
rq=json.loads(read(receipt["request"]["path"],receipt["request"])[0])
assert rq["original_launch"]==dict(path=str(F/"controls-v1/LAUNCH.json"),**pin(raw("controls-v1/LAUNCH.json")))
assert json.loads(read(receipt["stdout"]["path"],receipt["stdout"])[0])["status"]==R["status"]
assert read(receipt["stderr"]["path"],receipt["stderr"])[0]==b'{"status": "FAIL", "error": "native tool refused: scan3920v1_27"}\n'
observer=read(F/"operator-cold-v1/OBSERVED_CGROUP.json",receipt["observed_cgroup"])[0]
assert json.loads(observer)["memory_max"]=="4294967296"and json.loads(observer)["runtime_max_seconds"]==600
I=json.loads(read(q["source_index"]["path"],q["source_index"])[0]);assert J["limits"]==q["limits"]==I["limits"]and len(I["limits"])==14
assert all(J[k]==I[k]for k in("functions","blocks","instructions"))and J["complete_core_bodies_matched"]==4453
assert J["source_sha256"]==I["source82"]["tools/current_runtime/source/runtime.hepta"]["sha256"]
assert J["objects_reused"]is False
cold=F/"original-cold-v1/cold";products=[]
for i,proc in enumerate(J["processes"]):
 name=proc["name"];assert proc["started"]and proc["stdout_EOF"]and proc["stderr_EOF"]and not proc.get("timed_out",False)
 source,_=read(cold/(name+".hepta"),dict(bytes=proc["input_bytes"],sha256=proc["input_sha256"]))
 ob,_=read(cold/(name+".o"),dict(bytes=proc["stdout_bytes"],sha256=proc["stdout_sha256"]))
 er,_=read(cold/(name+".stderr"),dict(bytes=proc["stderr_bytes"],sha256=proc["stderr_sha256"]))
 assert er==b""
 child=R["children"][i];tool=str(cold/"toolchain/stack-module-compiler")
 assert child==dict(executable=tool,argv=[tool],cwd=str(cold),env={"PATH":""})
 if i<28:
  row=J["units"][i];assert row["name"]==name and row["compiler_exit"]==proc["exit_code"]==0
  assert row["source_sha256"]==pin(source)["sha256"]and pin(ob)==dict(bytes=row["object_bytes"],sha256=row["object_sha256"])
  assert len(ob)<=I["limits"]["object_bytes"]and ob[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<2H",ob,16)==(1,62)
 else:
  assert name=="scan3920v1_27"and proc["exit_code"]==2 and ob==b""
  assert pin(source)==dict(bytes=698528,sha256="e0ba6b787e6914bcf7d0ac168eadb81c0ed2110b7450ad0f1491b330b914e435")
 products.append(dict(name=name,actual_process=proc,source=dict(path=str(cold/(name+".hepta")),**pin(source)),stdout=dict(path=str(cold/(name+".o")),**pin(ob)),stderr=dict(path=str(cold/(name+".stderr")),**pin(er))))
assert not(cold/"heptatorch").exists()and not(cold/"link.request.bin").exists()
for name in("compiler","linker"):
 e=q[name];read(e["path"],e)
 read(cold/"toolchain"/("stack-module-compiler"if name=="compiler"else"stack-linker-session"),e)
verifier_path=q["operator_records"]["path"];vb=read(verifier_path,q["operator_records"])[0]
assert pin(vb)==dict(bytes=11863,sha256="16ae899dc52e4c579cdd8ac5dd42b9cb58e8fa6221b85cd9026b6622c1aaacd0")
import types
VM=types.ModuleType("_failed_cold_original_operator");VM.__file__=verifier_path;exec(compile(vb,verifier_path,"exec"),VM.__dict__)
def boundread(e):return read(e["path"],e)[0]
authority=dict(receipt=dict(path=str(F/"operator-cold-v1/RECEIPT.json"),**pin(raw("operator-cold-v1/RECEIPT.json"))),observer=dict(path="/home/qq/HeptaTorch-work/r47-half-complex-original318-controls-numeric-v1/operator-publication-v2/actual-cli-v1/materialized/controls/LOCAL_TASK_STAGE_ENTRY.py",bytes=7160,sha256="b1d513a7ed74894776c28d4f483fd93f58822ba5e118f3461c95f7ac40a8445f"))
expected=dict(task_kind="cold",timeout_seconds=600,memory_max_bytes=4294967296,command=receipt["command"],cwd=receipt["cwd"],env={},controller=rq["controller"],interpreter=rq["interpreter"],execution_mode="code",original_launch=rq["original_launch"],stdin=receipt["stdin"],exit_code=1,unit=receipt["unit"])
actual_fact=VM.verify(boundread,authority,expected)
for e in R["watched_inputs"].values():read(e["path"],e)
roots=["controls-v1","correction-controls-v1","preparation-v1","read-only-source-binding-v1","operator-launch-v1","operator-cold-v1","original-cold-v1"]
physical={};texts={}
for dirname in roots:
 root=F/dirname;assert root.is_dir()
 for p in sorted(root.rglob("*")):
  assert not p.is_symlink()
  if p.is_dir():continue
  b,meta=read(p);rel=p.relative_to(F).as_posix();physical[rel]=dict(path=str(p),**pin(b),physical=meta)
  iscold=dirname=="original-cold-v1"and p.is_relative_to(cold)
  include=(not iscold)or p.name in("build.json","scan3920v1_27.hepta","scan3920v1_27.o")or p.suffix==".stderr"
  if include:texts[rel]=dict(pin=pin(b),whole_utf8=b.decode("utf-8"))
assert "original-cold-v1/cold/scan3920v1_27.hepta"in texts
assert all(x in texts for x in["operator-cold-v1/RECEIPT.json","operator-cold-v1/REQUEST.json","operator-cold-v1/LAUNCH.json","operator-cold-v1/OBSERVED_CGROUP.json","operator-cold-v1/stdout.log","operator-cold-v1/stderr.log","original-cold-v1/REPORT.json","original-cold-v1/cold/build.json"])
facts=dict(source_index=q["source_index"],source_status=I["status"],cold_status=H["status"],actual_exit_code=1,compiler_processes_actual=29,compiler_processes_successful=28,compiler_process_failure=J["processes"][-1],planned_objects=64,remaining_objects_not_started=35,link_started=False,native_created=False,native_executed=False,original318_started=False,original14_limits=I["limits"],all_actual29_source_stdout_stderr_fully_read=True,all_actual29_processes_preserved=True,original_source_inputs_read=len(R["watched_inputs"]),original_source_inputs_unchanged=True,actual_operator=actual_fact,actual_authority=authority,supervisor_timeout=False)
for rel,e in physical.items():
 read(e["path"],e)
archive=dict(schema="r47.case397400.preserved-failed-cold-originals.v1",files=texts,physical_index=physical,facts=facts,products=products,raw_successful_objects_uploaded=False,raw_successful_sources_uploaded=False,all_raw_products_retained_at_original_paths=True)
decoded=enc(archive);compressed=zlib.compress(decoded,9);dc=zlib.decompressobj();back=dc.decompress(compressed)+dc.flush()
assert dc.eof and not dc.unused_data and back==decoded
encoded=base64.b64encode(compressed);parts=[]
for offset in range(0,len(encoded),900000):
 name="ORIGINALS-%03d.json.zlib.b64"%(offset//900000);e=put(name,encoded[offset:offset+900000]+b"\n");parts.append(dict(file=name,**ident(e)))
pi=put("PHYSICAL_FILES.json",physical);ri=put("RECORDS_INDEX.json",dict(schema="r47.case397400.complete-selected-original-index.v1",files={n:e["pin"]for n,e in texts.items()}))
verifier=base64.b64decode("IiIiVmVyaWZ5IHByZXNlcnZlZCBmYWlsZWQgY29sZCByZWNvcmRzIG9ubHk7IG5ldmVyIGNvbXBpbGUgb3IgZXhlY3V0ZSBhIG5hdGl2ZSBpbWFnZS4iIiIKaW1wb3J0IGFyZ3BhcnNlLGJhc2U2NCxoYXNobGliLGpzb24scGF0aGxpYixzdGF0LHpsaWIKZGVmIHBpbihiKTpyZXR1cm4gZGljdChieXRlcz1sZW4oYiksc2hhMjU2PWhhc2hsaWIuc2hhMjU2KGIpLmhleGRpZ2VzdCgpKQpkZWYgbmVlZCh2LG0pOgogaWYgbm90IHY6cmFpc2UgVmFsdWVFcnJvcihtKQpkZWYgdW5pcXVlKHJvd3MpOgogZD17fQogZm9yIGssdiBpbiByb3dzOm5lZWQoayBub3QgaW4gZCwiZHVwbGljYXRlIGtleSIpO2Rba109dgogcmV0dXJuIGQKZGVmIHBhcnNlKGIpOnJldHVybiBqc29uLmxvYWRzKGIsb2JqZWN0X3BhaXJzX2hvb2s9dW5pcXVlKQpkZWYgbG9hZChyb290LGUpOgogcD1yb290L2VbImZpbGUiXTtuZWVkKHAucGFyZW50PT1yb290IGFuZCBub3QgcC5pc19zeW1saW5rKCksIm9uZSBvcmRpbmFyeSBwYWNrYWdlIG1lbWJlciIpCiBiPXAucmVhZF9ieXRlcygpO25lZWQocGluKGIpPT17azplW2tdZm9yIGsgaW4oImJ5dGVzIiwic2hhMjU2Iil9LCJ3aG9sZSBwYWNrYWdlIG1lbWJlciBpZGVudGl0eSIpO3JldHVybiBiCmRlZiBtYWluKCk6CiBhcD1hcmdwYXJzZS5Bcmd1bWVudFBhcnNlcihkZXNjcmlwdGlvbj1fX2RvY19fKTthcC5hZGRfYXJndW1lbnQoIi0taG9zdC12ZXJpZnkiLGFjdGlvbj0ic3RvcmVfdHJ1ZSIpO2E9YXAucGFyc2VfYXJncygpCiByb290PXBhdGhsaWIuUGF0aChfX2ZpbGVfXykuYWJzb2x1dGUoKS5wYXJlbnQ7TT1wYXJzZSgocm9vdC8iTUFOSUZFU1QuanNvbiIpLnJlYWRfYnl0ZXMoKSkKIG5lZWQoTVsic2NoZW1hIl09PSJyNDcuY2FzZTM5NzQwMC5mYWlsZWQtY29sZC1tZXRhZGF0YS1wYWNrYWdlLnYxIiwiZXhhY3QgcGFja2FnZSBzY2hlbWEiKQogbmVlZChwaW4ocGF0aGxpYi5QYXRoKF9fZmlsZV9fKS5yZWFkX2J5dGVzKCkpPT1NWyJ2ZXJpZmllciJdLCJleGFjdCByZWFkb25seSB2ZXJpZmllciIpCiBlbmNvZGVkPWIiIi5qb2luKGxvYWQocm9vdCxlKS5zdHJpcCgpZm9yIGUgaW4gTVsicGFydHMiXSk7Y29tcHJlc3NlZD1iYXNlNjQuYjY0ZGVjb2RlKGVuY29kZWQsdmFsaWRhdGU9VHJ1ZSkKIG5lZWQocGluKGNvbXByZXNzZWQpPT1NWyJjb21wcmVzc2VkIl0sIndob2xlIGNvbXByZXNzZWQgaWRlbnRpdHkiKQogej16bGliLmRlY29tcHJlc3NvYmooKTtyYXc9ei5kZWNvbXByZXNzKGNvbXByZXNzZWQsTVsiZGVjb2RlZCJdWyJieXRlcyJdKzEpCiBuZWVkKGxlbihyYXcpPD1NWyJkZWNvZGVkIl1bImJ5dGVzIl1hbmQgbm90IHoudW5jb25zdW1lZF90YWlsLCJkZWNvZGVkIGJvdW5kIikKIHJhdys9ei5mbHVzaCgpO25lZWQoei5lb2YgYW5kIG5vdCB6LnVudXNlZF9kYXRhIGFuZCBwaW4ocmF3KT09TVsiZGVjb2RlZCJdLCJzaW5nbGUgY29tcGxldGUgaW52ZXJzZSBhcmNoaXZlIikKIFg9cGFyc2UocmF3KTtuZWVkKFhbInNjaGVtYSJdPT0icjQ3LmNhc2UzOTc0MDAucHJlc2VydmVkLWZhaWxlZC1jb2xkLW9yaWdpbmFscy52MSIsImFyY2hpdmUgc2NoZW1hIikKIGlkeD1wYXJzZShsb2FkKHJvb3QsTVsicmVjb3Jkc19pbmRleCJdKSk7cGh5c2ljYWw9cGFyc2UobG9hZChyb290LE1bInBoeXNpY2FsX2luZGV4Il0pKQogbmVlZChYWyJwaHlzaWNhbF9pbmRleCJdPT1waHlzaWNhbCBhbmQgc2V0KFhbImZpbGVzIl0pPT1zZXQoaWR4WyJmaWxlcyJdKSwiYWxsIGV4YWN0IGRlY2xhcmVkIG9yaWdpbmFsIG1lbWJlcnMiKQogbmVlZChsZW4oWFsiZmlsZXMiXSk9PU1bInNlbGVjdGVkX29yaWdpbmFsX2NvdW50Il1hbmQgbGVuKHBoeXNpY2FsKT09TVsicGh5c2ljYWxfZmlsZV9jb3VudCJdLCJubyBvbWl0dGVkIG1ldGFkYXRhIG9yIHBoeXNpY2FsIG1lbWJlcnMiKQogZm9yIG4scm93IGluIFhbImZpbGVzIl0uaXRlbXMoKToKICBiPXJvd1sid2hvbGVfdXRmOCJdLmVuY29kZSgpO25lZWQocGluKGIpPT1yb3dbInBpbiJdPT1pZHhbImZpbGVzIl1bbl09PXtrOnBoeXNpY2FsW25dW2tdZm9yIGsgaW4oImJ5dGVzIiwic2hhMjU2Iil9LCJjb21wbGV0ZSBvcmlnaW5hbCB0ZXh0IGlkZW50aXR5IikKIGRlZiBqKG4pOnJldHVybiBwYXJzZShYWyJmaWxlcyJdW25dWyJ3aG9sZV91dGY4Il0uZW5jb2RlKCkpCiBKPWooIm9yaWdpbmFsLWNvbGQtdjEvY29sZC9idWlsZC5qc29uIik7Uj1qKCJvcmlnaW5hbC1jb2xkLXYxL1JFUE9SVC5qc29uIik7cmM9aigib3BlcmF0b3ItY29sZC12MS9SRUNFSVBULmpzb24iKQogbmVlZChKWyJzdGF0dXMiXT09IkZBSUwiYW5kIEpbImVycm9yIl09PSJuYXRpdmUgdG9vbCByZWZ1c2VkOiBzY2FuMzkyMHYxXzI3IiwicHJlc2VydmVkIG5hdGl2ZSBjb21waWxlciByZWplY3Rpb24iKQogbmVlZChsZW4oSlsicHJvY2Vzc2VzIl0pPT0yOSBhbmQgbGVuKEpbInVuaXRzIl0pPT0yOCBhbmQgbGVuKFJbImNoaWxkcmVuIl0pPT0yOSBhbmQgSlsidW5pdHNfcGxhbm5lZCJdPT02NCwiYWN0dWFsIHBhcnRpYWwgYnVpbGQgcG9wdWxhdGlvbiIpCiBuZWVkKGFsbChwWyJleGl0X2NvZGUiXT09MCBmb3IgcCBpbiBKWyJwcm9jZXNzZXMiXVs6LTFdKWFuZCBKWyJwcm9jZXNzZXMiXVstMV1bImV4aXRfY29kZSJdPT0yLCIyOCBzdWNjZXNzZnVsIGFuZCBvbmUgZmFpbGVkIGNvbXBpbGVyIHByb2Nlc3MiKQogbmVlZChKWyJwcm9jZXNzZXMiXVstMV1bIm5hbWUiXT09InNjYW4zOTIwdjFfMjciYW5kIEpbInByb2Nlc3NlcyJdWy0xXVsic3Rkb3V0X2J5dGVzIl09PUpbInByb2Nlc3NlcyJdWy0xXVsic3RkZXJyX2J5dGVzIl09PTAsImFjdHVhbCBmYWlsZWQgY29tcGlsZXIgc3RyZWFtcyIpCiBuZWVkKHJjWyJleGl0X2NvZGUiXT09MSBhbmQgcmNbIm91dHB1dF9jb21wbGV0ZSJdYW5kIG5vdCByY1sic3VwZXJ2aXNvcl90aW1lb3V0Il1hbmQgcmNbImVycm9yIl1pcyBOb25lIGFuZCByY1sib2JzZXJ2YXRpb25fY2hlY2siXSwicHJlc2VydmVkIGNvbXBsZXRlIGFjdHVhbCBvdXRlciBmYWlsdXJlIikKIG5lZWQocmNbInRpbWVvdXRfc2Vjb25kcyJdPT02MDAgYW5kIHJjWyJtZW1vcnlfbWF4X2J5dGVzIl09PTQyOTQ5NjcyOTYsIm9yaWdpbmFsIGFjdHVhbCBidWRnZXQiKQogbmVlZChYWyJmYWN0cyJdPT1NWyJmYWN0cyJdYW5kIFhbImZhY3RzIl1bIm9yaWdpbmFsMzE4X3N0YXJ0ZWQiXWlzIEZhbHNlIGFuZCBYWyJmYWN0cyJdWyJuYXRpdmVfY3JlYXRlZCJdaXMgRmFsc2UsInJlY29yZC1vbmx5IHNjb3BlIikKIGNoZWNrZWQ9MAogaWYgYS5ob3N0X3ZlcmlmeToKICBmb3IgbixlIGluIHBoeXNpY2FsLml0ZW1zKCk6CiAgIHA9cGF0aGxpYi5QYXRoKGVbInBhdGgiXSk7bmVlZChwLmlzX2Fic29sdXRlKClhbmQgbm90IGFueSh2LmlzX3N5bWxpbmsoKWZvciB2IGluKHAsKnAucGFyZW50cykpLCJmaXhlZCBvcmRpbmFyeSBvcmlnaW5hbCBwYXRoIikKICAgd2l0aCBwLm9wZW4oInJiIilhcyBmOgogICAgYmVmb3JlPXAuc3RhdCgpO25lZWQoc3RhdC5TX0lTUkVHKGJlZm9yZS5zdF9tb2RlKWFuZCBiZWZvcmUuc3Rfbmxpbms9PTEsInJlZ3VsYXIgb3JpZ2luYWwiKTtiPWYucmVhZCgpCiAgIGFmdGVyPXAuc3RhdCgpO25lZWQoKGJlZm9yZS5zdF9kZXYsYmVmb3JlLnN0X2lubyxiZWZvcmUuc3Rfc2l6ZSxiZWZvcmUuc3RfbXRpbWVfbnMsYmVmb3JlLnN0X2N0aW1lX25zKT09KGFmdGVyLnN0X2RldixhZnRlci5zdF9pbm8sYWZ0ZXIuc3Rfc2l6ZSxhZnRlci5zdF9tdGltZV9ucyxhZnRlci5zdF9jdGltZV9ucyksInN0YWJsZSBvcmlnaW5hbCIpCiAgIG5lZWQocGluKGIpPT17azplW2tdZm9yIGsgaW4oImJ5dGVzIiwic2hhMjU2Iil9LCJjb21wbGV0ZSBvcmlnaW5hbCBob3N0IGlkZW50aXR5IikKICAgaWYgbiBpbiBYWyJmaWxlcyJdOm5lZWQoYj09WFsiZmlsZXMiXVtuXVsid2hvbGVfdXRmOCJdLmVuY29kZSgpLCJ3aG9sZSBhcmNoaXZlL29yaWdpbmFsIGVxdWFsaXR5IikKICAgY2hlY2tlZCs9MQogcHJpbnQoanNvbi5kdW1wcyhkaWN0KHN0YXR1cz0iUEFTU19QUkVTRVJWRURfRkFJTEVEX0NPTERfUkVDT1JEU19PTkxZIixzZWxlY3RlZF9vcmlnaW5hbHM9bGVuKFhbImZpbGVzIl0pLHBoeXNpY2FsX2luZGV4ZWQ9bGVuKHBoeXNpY2FsKSxob3N0X2ZpbGVzX2NoZWNrZWQ9Y2hlY2tlZCxhY3R1YWxfY29sZF9leGl0X2NvZGU9MSxhY3R1YWxfY29tcGlsZXJfc3VjY2Vzcz0yOCxhY3R1YWxfY29tcGlsZXJfZmFpbGVkPTEsY29tcGlsZXJfZXhlY3V0ZWRfYnlfdmVyaWZpZXI9RmFsc2UsbmF0aXZlX2V4ZWN1dGVkPUZhbHNlLG9yaWdpbmFsMzE4X3F1YWxpZmljYXRpb249Tm9uZSksc29ydF9rZXlzPVRydWUpKQppZiBfX25hbWVfXz09Il9fbWFpbl9fIjptYWluKCkK",validate=True)
assert pin(verifier)==dict(bytes=4374,sha256="2e8e381856d52d06babf1ac791f3149606856a4c900c5e95323ec7c5fbcff435")
vp=put("VERIFY.py",verifier)
manifest=dict(schema="r47.case397400.failed-cold-metadata-package.v1",facts=facts,selected_original_count=len(texts),physical_file_count=len(physical),parts=parts,compressed=pin(compressed),decoded=pin(decoded),physical_index=dict(file="PHYSICAL_FILES.json",**ident(pi)),records_index=dict(file="RECORDS_INDEX.json",**ident(ri)),verifier=ident(vp),collector=selfpin,metadata_bytes=sum(e["pin"]["bytes"]for e in texts.values()),all_produced_bytes=sum(e["bytes"]for e in physical.values()),raw_successful_objects_uploaded=False,all_original_products_preserved=True)
mp=put("MANIFEST.json",manifest)
readme="""# Original cold compiler rejection: case397/case400 source
This archive preserves the actual failed cold build of source 5c2bd197. The original compiler completed 28 objects and returned exit 2 with empty stdout and stderr for scan3920v1_27. The enclosing original 600 second / 4 GiB task returned exit 1. No link or new native image was produced, and neither original318 task was started.
VERIFY.py checks preserved records only. It never invokes the compiler or a native image. The optional --host-verify flag compares every indexed original product with its current complete bytes. All operator records, controller/request revisions, source-record verification, failed compiler input, and complete process records are included losslessly. Successful object binaries and the other compiler source inputs remain at their indexed original host paths; they are not claimed as uploaded by this metadata package.
Run: python3 -I -S -B VERIFY.py
"""
put("README.md",readme.encode())
import resource,subprocess,time
cmd=["/usr/bin/python3","-I","-S","-B",vp["path"],"--host-verify"]
cr=put("VERIFY_REQUEST.json",dict(command=cmd,cwd=str(O),env={},stdin=None,timeout_seconds=180,memory_max_bytes=2147483648,memory_mechanism="POSIX_RLIMIT_AS",record_verification_only=True))
def limit():resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
started=time.time_ns();tm=time.monotonic()
p=subprocess.run(cmd,cwd=O,env={},stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=180,preexec_fn=limit)
so=put("VERIFY_STDOUT.log",p.stdout);se=put("VERIFY_STDERR.log",p.stderr)
act=put("VERIFY_ACTUAL.json",dict(request=cr,exit_code=p.returncode,stdout=so,stderr=se,elapsed_seconds=time.monotonic()-tm,started_time_ns=started,finished_time_ns=time.time_ns(),output_complete=True,supervisor_timeout=False,compiler_executed=False,native_executed=False,record_verification_only=True,actual_H_job=None))
assert p.returncode==0 and not p.stderr
verification=json.loads(p.stdout);assert verification["status"]=="PASS_PRESERVED_FAILED_COLD_RECORDS_ONLY"and verification["host_files_checked"]==len(physical)
rp=put("REPORT.json",dict(status="PASS_COMPLETE_FAILED_COLD_RECORD_PRESERVATION_ONLY",source_index=q["source_index"],original_cold_status=H["status"],actual_outer_exit_code=1,all29_original_processes=products,physical_index=pi,selected_original_index=ri,manifest=mp,verifier=vp,actual_verification=act,all_raw_objects_preserved=True,raw_successful_objects_uploaded=False,new_native_executed=False,original318_qualification=None))
files={}
for p in sorted(O.iterdir()):
 if p.is_file():files[p.name]=dict(path=str(p),**pin(read(p)[0]))
ledger=put("PACKAGE_FILES.json",dict(schema="r47.case397400.failed-cold-physical-package.v1",files=files,total_bytes=sum(x["bytes"]for x in files.values())))
hp=put("HANDOFF.json",dict(schema="r47.case397400.failed-cold-record-handoff.v1",status="PRESERVED_ACTUAL_COMPILER_REJECTION",report=rp,manifest=mp,package_files=ledger,verification=act,source_index=q["source_index"],actual_receipt=authority["receipt"],original_build=dict(path=str(cold/"build.json"),**pin(Jb)),original_outer_report=H["report"],physical_files=len(physical),selected_originals=len(texts),archive_parts=len(parts),actual_compiler_started=29,actual_compiler_pass=28,actual_compiler_failure="scan3920v1_27:exit2",native_created=False,original318_started=False,raw_successful_objects_uploaded=False))
print(json.dumps(dict(handoff=hp,report=rp,package_files=ledger,selected_originals=len(texts),physical_files=len(physical),parts=len(parts),archive_bytes=len(encoded),verification=verification),sort_keys=True))
