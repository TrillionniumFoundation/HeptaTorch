"""Verify complete compressed contract artifacts against fixed original byte identities."""
import base64, hashlib, json, resource, signal, time, zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(15,15))
resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
signal.alarm(30)
ROOT=Path(__file__).resolve().parent
FIXED=[
("PREDICATES_TRANSPORT.json","complete-contract-predicates.json",17236288,"298b06017baa109522095763c2aac289ac8453a71580071cea19e7e5e3fe40ca",1138676,"9a729a06640f33cbf4e72d99f6fc9c9b6e87a8df21595b8599d363c09f0bf7af"),
("REPORT_TRANSPORT.json","report.json",4644,"8bbdc05768554b475c31588394a6150abf639f9278f1019527e9d198d3d6665f",1366,"04dbba56a4cbf116c159c66d1ac77673e2e9ffe0e7ead89d8bcaa00f044aff48")]
def need(value,message):
 if not value:raise AssertionError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def create_or_verify(path,raw):
 need(not path.is_symlink(),"ordinary local output")
 if path.exists():need(path.is_file()and path.read_bytes()==raw,"existing output must be identical")
 else:
  with path.open("xb")as f:f.write(raw)
 need(path.read_bytes()==raw,"whole local output readback")
started=time.monotonic();results=[]
for tn,name,n,sha,zn,zsha in FIXED:
 tb=(ROOT/tn).read_bytes();item=json.loads(tb)
 need(set(item)=={"schema","encoding","compressed","version","original","data_base64"},"closed transport fields")
 need(item["schema"]=="r54.current-complete-contract.exact-zlib-transport.v1"and item["encoding"]=="base64","fixed format")
 need(item["compressed"]["bytes"]==zn and item["compressed"]["sha256"]==zsha,"compressed identity")
 need(item["original"]["bytes"]==n and item["original"]["sha256"]==sha,"original identity")
 packed=base64.b64decode(item["data_base64"],validate=True)
 need(base64.b64encode(packed).decode("ascii")==item["data_base64"],"canonical full base64")
 need(pin(packed)==dict(bytes=zn,sha256=zsha),"every compressed byte")
 d=zlib.decompressobj();raw=d.decompress(packed,n+1)
 need(len(raw)==n and d.eof and not d.unused_data and not d.unconsumed_tail,"one complete bounded zlib member")
 need(d.flush()==b"","no remaining decoded bytes")
 need(int.from_bytes(packed[-4:],"big")==zlib.adler32(raw)&0xffffffff,"full Adler32")
 need(pin(raw)==dict(bytes=n,sha256=sha),"all original decoded bytes")
 raw.decode("utf-8","strict");create_or_verify(ROOT/name,raw)
 if name=="report.json":
  report=json.loads(raw)
  need(report["status"]=="PASS_TWO_COMPLETE_NATIVE_CONTRACTS_ON_EXACT_CURRENT_R54_C8FD","same actual result")
  need(report["full_domain"]==4608 and len(report["contracts"])==2 and len(report["negative_gates"])==8,"original domain and gates")
  need(report["complete_predicates"]==dict(bytes=FIXED[0][2],sha256=FIXED[0][3]),"final report binds whole predicates")
 results.append(dict(transport=tn,transport_identity=pin(tb),compressed=pin(packed),original=pin(raw),local_file=str(ROOT/name),strict_UTF8=True,complete_decoded_byte_identity=True,single_member_EOF_and_Adler32=True))
receipt=dict(schema="r54.complete-contract-local-byte-readback.v1",status="PASS_ALL_17240932_ORIGINAL_CONTRACT_BYTES",files=results,original_total_bytes=sum(x["original"]["bytes"]for x in results),predicates_JSON_tree_parsed=False,original_JSON_numbers_reserialized=False,new_native_execution=False,qualification_changed=False,elapsed_seconds=time.monotonic()-started,cpu_seconds=resource.getrusage(resource.RUSAGE_SELF).ru_utime+resource.getrusage(resource.RUSAGE_SELF).ru_stime,max_rss_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
raw=(json.dumps(receipt,sort_keys=True,indent=2)+"\n").encode()
create_or_verify(ROOT/"ROOT_READBACK.json",raw)
print(raw.decode(),end="")
