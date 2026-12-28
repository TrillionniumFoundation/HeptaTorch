"""Collect lossless CI22 records from the already completed immutable ZIP."""
import ast,base64,hashlib,json,os,pathlib,resource,stat,sys,time,traceback,types,zipfile,zlib
ROOT=pathlib.Path("/home/qq/HeptaTorch-work/r47-ci22-compact-originals-numeric-v1")
SOURCE=pathlib.Path("/home/qq/HeptaTorch-work/r47-ci22-actual-artifact-root-v2")
HERE=pathlib.Path(__file__).resolve().parent
O=pathlib.Path(sys.argv[1]);O.mkdir(parents=True,exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def need(v,m):
 if not v:raise ValueError(m)
def put(name,value):
 b=value if isinstance(value,bytes)else enc(value);p=O/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"entire new output readback");return dict(path=str(p),**pin(b))
start=time.monotonic();R=dict(schema="r47.ci22.actual-compact-collector.v1",status="STARTING",new_CI_execution=False,compiler_executed=False,linker_executed=False,native_executed=False,Torch_executed=False,source_predicates_reexecuted=False,actual_cold=None,actual_native=None)
try:
 vb=(HERE/"RECORD_VALIDATOR.py").read_bytes();need(pin(vb)=={"bytes":13201,"sha256":"ba36dd3269621138696152a3416be2a5f7e517cf088f36613bd7d4f1de62220a"},"frozen strict validator")
 rb=(HERE/"VERIFY_RECORDS.py").read_bytes();need(pin(rb)=={"bytes":2837,"sha256":"5b853eadd0fb9e270eff8634b64e97d7f9754068cb3ca1989fe39e0b419987d4"},"frozen default reader")
 for b in(vb,rb):ast.parse(b);compile(b,"record-program","exec")
 V=types.ModuleType("_ci22_archive_validator");V.__file__=str(HERE/"RECORD_VALIDATOR.py");exec(compile(vb,V.__file__,"exec"),V.__dict__)
 zp=SOURCE/"ARTIFACT.zip";need(not zp.is_symlink(),"ordinary original ZIP")
 h=hashlib.sha256();n=0
 with zp.open("rb")as f:
  before=os.fstat(f.fileno());need(stat.S_ISREG(before.st_mode)and before.st_nlink==1,"single-link original ZIP")
  while True:
   b=f.read(1048576)
   if not b:break
   h.update(b);n+=len(b)
  after=os.fstat(f.fileno())
 need(dict(bytes=n,sha256=h.hexdigest())==V.ZIP_PIN,"complete original ZIP identity")
 for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"):need(getattr(before,k)==getattr(after,k)==getattr(zp.lstat(),k),"original ZIP stable while hashing")
 with zipfile.ZipFile(zp)as Z:
  items=Z.infolist();need(all(not i.is_dir()and not stat.S_ISLNK(i.external_attr>>16)for i in items),"complete ordinary ZIP members")
  directory=[dict(name=i.filename,bytes=i.file_size,compressed_bytes=i.compress_size,zip_header_offset=i.header_offset,zip_CRC32=i.CRC,zip_compression=i.compress_type)for i in items]
  names=[x["name"]for x in directory];need(len(names)==len(set(names))==4102,"original full unique ZIP directory")
  fb=Z.read("FINAL_REPORT.json");need(pin(fb)==V.FINAL_PIN and fb==(SOURCE/"FINAL_REPORT.json").read_bytes(),"original extracted FINAL_REPORT exact bytes")
  F=V.parse(fb);selected=V.select_names(F,names);raws={name:Z.read(name)for name in selected}
  proofs=V.verify_packed_zip(Z,F)
  facts=V.verify_records(raws,directory,proofs)
 for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"):need(getattr(before,k)==getattr(zp.lstat(),k),"original ZIP unchanged after all selected/proof reads")
 archive=dict(schema="r47.ci22.lossless-original-records.v1",identity=V.IDENTITY,zip_directory=directory,packed_proof_verification=proofs,files={name:dict(pin=pin(b),whole_utf8=b.decode("utf-8"))for name,b in raws.items()})
 decoded=enc(archive);compressed=zlib.compress(decoded,9);b64=base64.b64encode(compressed)
 need(zlib.decompress(base64.b64decode(b64,validate=True))==decoded,"entire compact archive forward/inverse")
 parts=[]
 for i,offset in enumerate(range(0,len(b64),850000)):
  name="records/ORIGINALS-%03d.zlib.b64"%i;b=b64[offset:offset+850000];e=put(name,b);parts.append(dict(path=name,**pin(b)))
 manifest=dict(schema="r47.ci22.lossless-compact-record-manifest.v1",identity=V.IDENTITY,original_zip=dict(path=str(zp),**V.ZIP_PIN),original_final_report=V.FINAL_PIN,reader=pin(rb),validator=pin(vb),archive=dict(codec="zlib/base64",parts=parts,base64=pin(b64),compressed=pin(compressed),decoded=pin(decoded)),files={name:pin(b)for name,b in raws.items()},scope=dict(original_CI_source_stages=22,original_raw_json_preserved=True,complete_receipt_siblings=True,all_stage_controls_and_reports=True,all_three_stage22_packed_proofs_read_and_hashed=True,large_proof_bytes_uploaded=False,unselected_original_members_retained_in_fixed_zip=True,new_native_qualification=False,new_source_execution=False))
 mp=put("MANIFEST.json",manifest);put("RECORD_VALIDATOR.py",vb);put("VERIFY_RECORDS.py",rb)
 readme="""# CI22 original source-stage records
This package preserves the original CI run 52232664073, attempt 1, commit f19addfe43ace45e3976042b322e73c6f1841843.
The original 22 stages completed successfully. They are source-only stages: no compiler, linker, native or Torch execution is transferred from this run.
The compact archive contains the complete original FINAL_REPORT, both requested ARTIFACT_INDEX files, the four CI21 coordinator records, every sibling of all 22 receipt directories, all stage controls and referenced reports/handoffs/source indexes, and the final real344 reports/index. Every JSON member is stored as its original UTF-8 string; nanosecond integers are never reconstructed.
The collector hashed the complete original 352,529,642-byte ZIP and streamed each of the three final packed proofs through zlib, checking its full compressed bytes, decoded bytes, SHA256, CRC and single-stream termination. The large proof payloads and unselected members remain in the fixed original ZIP; they are not uploaded in this compact package.
Run the portable default record reader:
    python3 -I -S -B VERIFY_RECORDS.py
To independently re-read the full original ZIP and the three proofs as well:
    python3 -I -S -B VERIFY_RECORDS.py --zip /absolute/path/ARTIFACT.zip
The default reader verifies all archived raw members and their source-stage identities, command/environment/cgroup observations and original budgets. It does not reexecute source predicates, compiler or native tests. The optional ZIP check additionally reads the original archive/proofs.
"""
 put("README.md",readme.encode());R.update(status="PASS_COMPLETE_CI22_COMPACT_ORIGINALS",facts=facts,manifest=mp,archive=manifest["archive"],selected_files=len(raws),selected_bytes=sum(map(len,raws.values())),original_zip=manifest["original_zip"],complete_zip_hashed=True,complete_stage22_packed_proofs_streamed=True,original_member_bytes_not_reserialized=True,zip_stat_before={k:getattr(before,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns","st_nlink")},current_posix_address_space=list(resource.getrlimit(resource.RLIMIT_AS)),current_posix_cpu_seconds=list(resource.getrlimit(resource.RLIMIT_CPU)))
except BaseException as e:R.update(status="FAIL_COMPLETE_CI22_COMPACT_ORIGINALS",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
R["elapsed_seconds"]=time.monotonic()-start;rp=put("COLLECTOR_REPORT.json",R);hp=put("HANDOFF.json",dict(status=R["status"],report=rp,manifest=R.get("manifest"),source_only=True,new_CI_execution=False,actual_cold=None,actual_native=None))
print(json.dumps(dict(status=R["status"],report=rp,handoff=hp,selected_files=R.get("selected_files"),selected_bytes=R.get("selected_bytes"),archive=R.get("archive"),error=R.get("error")),sort_keys=True))
raise SystemExit(0 if R["status"].startswith("PASS_")else 1)
