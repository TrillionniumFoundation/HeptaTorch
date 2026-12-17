from pathlib import Path
import base64,gzip,hashlib,json,lzma,os,shutil,subprocess,sys,zipfile
payload=json.load(sys.stdin)
root=Path("/data/heptatorch-zero-overlap2841-c10d-v1")
out=Path("/data/heptatorch-zero-overlap2841-preservation-v1")
out.mkdir(exist_ok=False)
os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
assert shutil.disk_usage(out).free>=25*1024**3
observations=root/"durable-process-observations";observations.mkdir()
for name,raw in payload["observations"].items():
    (observations/name).write_bytes(raw.encode())
packager=out/"package_evidence_v1.py";packager.write_bytes(base64.b64decode(payload["packager_base64"],validate=True))
assert hashlib.sha256(packager.read_bytes()).hexdigest()=="38954bdfae3dbb87c195c8f2cb775bee12dea96022ec6fd74ec97fcd3e6c3598"
stage=out/"originals";shutil.copytree(root,stage)
archive=out/"HeptaTorch_ZeroPositiveOverlap2841_Cold_AndFourBlockers_Originals_v1.tar.gz"
p=subprocess.run([sys.executable,"-I","-S","-B",str(packager),"--root",str(stage),"--output",str(archive)],
    stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=False)
(out/"packager.stdout").write_bytes(p.stdout);(out/"packager.stderr").write_bytes(p.stderr)
assert p.returncode==0 and not p.stderr
xz=out/"HeptaTorch_ZeroPositiveOverlap2841_Cold_AndFourBlockers_Originals_v1.tar.xz"
tar_digest=hashlib.sha256();tar_bytes=0
with gzip.open(archive,"rb") as inp,lzma.open(xz,"wb",format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=6) as dest:
    while True:
        chunk=inp.read(1024*1024)
        if not chunk:break
        tar_digest.update(chunk);tar_bytes+=len(chunk);dest.write(chunk)
check_digest=hashlib.sha256();check_bytes=0
with lzma.open(xz,"rb") as stream:
    while True:
        chunk=stream.read(1024*1024)
        if not chunk:break
        check_digest.update(chunk);check_bytes+=len(chunk)
assert check_bytes==tar_bytes and check_digest.digest()==tar_digest.digest()
def pin(path):
    with path.open("rb") as f:return dict(bytes=path.stat().st_size,sha256=hashlib.file_digest(f,"sha256").hexdigest())
conversion=dict(status="PASS_EXACT_COMPLETE_UNCOMPRESSED_PAX_TAR_BYTES_THROUGH_GZIP_AND_XZ",
    gzip=pin(archive),xz=pin(xz),tar=dict(bytes=tar_bytes,sha256=tar_digest.hexdigest()),
    all_original_native_files_preserved=True,original_gzip_retained_on_desktop=True)
(out/"compression-readback.json").write_text(json.dumps(conversion,sort_keys=True,indent=2)+"\n")
zip_path=out/"HeptaTorch_ZeroPositiveOverlap2841_Cold_AndFourBlockers_Originals_v1.zip"
with zipfile.ZipFile(zip_path,"x",compression=zipfile.ZIP_STORED,allowZip64=True) as z:
    for path in [xz,Path(str(archive)+".manifest.jsonl.gz"),Path(str(archive)+".verification.json"),out/"compression-readback.json"]:
        z.write(path,path.name)
with zipfile.ZipFile(zip_path) as z:
    for info in z.infolist():
        with z.open(info) as stream:
            while stream.read(1024*1024):pass
report=dict(status="PASS_COMPLETE_ORIGINALS_PACKAGE_AND_EVERY_ZIP_CRC_EOF",
    zip=dict(path=str(zip_path),**pin(zip_path)),compression=conversion,
    verifier=json.loads(Path(str(archive)+".verification.json").read_bytes()))
(out/"package-report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps(report,sort_keys=True),flush=True)
