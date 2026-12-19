import gzip,hashlib,io,json,stat,sys,tarfile
from pathlib import Path
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
basis=Path("/tmp/HeptaTorch-adam-default-step3695-public16-strict-H-v3/comparison-v1/report.json")
source=Path("/tmp/HeptaTorch-adam-default-step3695-public16-native-H-v1/native-sampled-v2")
output=Path("/tmp/HeptaTorch-adam16-native-complete-readback-H-v1")
keys=("st_dev","st_ino","st_size","st_mode","st_nlink","st_mtime_ns","st_ctime_ns")
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def read(path,wanted=None):
 a=path.lstat();b=path.read_bytes();c=path.lstat()
 assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink()
 assert all(getattr(a,k)==getattr(c,k) for k in keys) and len(b)==a.st_size
 if wanted is not None:assert pin(b)==wanted
 return b,{k:getattr(a,k) for k in keys}
raw,_=read(basis,{"bytes":253208,"sha256":"6810c20d5cc26431882c45f24daee91729e5f1d482f2a4e92e83aebca6bce101"})
original=json.loads(raw)
expected={p:w for p,w in original["inputs"].items() if p.startswith(str(source)+"/")}
assert len(expected)==137
selected={p:w for p,w in expected.items() if not p.endswith("/aggregate.hepta")}
omitted={p:w for p,w in expected.items() if p not in selected}
assert len(omitted)==7 and len(selected)==130
output.mkdir(parents=True,exist_ok=False)
archive=output/"original-native-records.tar.gz"
records={};plain_bytes=0
with archive.open("xb") as stream:
 with gzip.GzipFile(filename="",mode="wb",fileobj=stream,mtime=0,compresslevel=9) as compressed:
  with tarfile.open(fileobj=compressed,mode="w|",format=tarfile.USTAR_FORMAT) as tar:
   for name,wanted in sorted(selected.items()):
    path=Path(name);data,identity=read(path,wanted);relative=path.relative_to(source).as_posix()
    info=tarfile.TarInfo(relative);info.size=len(data);info.mode=stat.S_IMODE(identity["st_mode"]);info.mtime=0;info.uid=0;info.gid=0
    tar.addfile(info,io.BytesIO(data));plain_bytes+=len(data)
    records[relative]={**wanted,"actual_source_path":str(path),"original_mode":info.mode,"original_identity":identity}
archive.chmod(0o644)
for name,wanted in selected.items():
 data,identity=read(Path(name),wanted)
 assert records[Path(name).relative_to(source).as_posix()]["original_identity"]==identity
assert read(basis)[0]==raw
compressed=archive.read_bytes()
decoded={}
with tarfile.open(archive,"r:gz") as tar:
 for item in tar:
  assert item.isfile() and item.name in records and item.name not in decoded
  data=tar.extractfile(item).read();wanted=records[item.name]
  assert pin(data)=={"bytes":wanted["bytes"],"sha256":wanted["sha256"]} and item.mode==wanted["original_mode"]
  decoded[item.name]=pin(data)
assert set(decoded)==set(records)
report={"schema":"heptatorch.complete-original-adam16-native-archive.v1","status":"PASS_COMPLETE130_ORIGINAL_RECORDS","original_strict_report":pin(raw),"source_root":str(source),"original_manifest_input_count":137,"archived_file_count":130,"original_member_bytes":plain_bytes,"archive":pin(compressed),"members":records,"whole_source_aggregates_omitted_from_transport":omitted,"all_original_full_inputs_unchanged":True,"archive_fully_decoded_and_all_members_verified":True,"original72_word_numeric_FAIL_retained":True,"Torch_executed":False,"native_executed":False,"source_aggregate_qualification_transferred":False,"whole_PyTorch_rewrite_complete":False}
data=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode()
with (output/"report.json").open("xb") as stream:stream.write(data)
(output/"report.json").chmod(0o644)
print(json.dumps({"status":report["status"],"archive":report["archive"],"files":130,"original_bytes":plain_bytes,"report":pin(data)}),flush=True)
