"""Read every archived CI22 record; optionally re-read the original ZIP and packed proofs."""
import argparse,base64,hashlib,json,pathlib,sys,types,zlib,zipfile
HERE=pathlib.Path(__file__).resolve().parent
VPIN={"bytes":13201,"sha256":"ba36dd3269621138696152a3416be2a5f7e517cf088f36613bd7d4f1de62220a"}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
raw=(HERE/"RECORD_VALIDATOR.py").read_bytes()
assert pin(raw)==VPIN
V=types.ModuleType("_ci22_record_validator");V.__file__=str(HERE/"RECORD_VALIDATOR.py");exec(compile(raw,V.__file__,"exec"),V.__dict__)
p=argparse.ArgumentParser();p.add_argument("--zip");a=p.parse_args()
M=V.parse((HERE/"MANIFEST.json").read_bytes())
V.need(M["schema"]=="r47.ci22.lossless-compact-record-manifest.v1"and M["identity"]==V.IDENTITY,"fixed compact record manifest")
V.need(pin(pathlib.Path(__file__).read_bytes())==M["reader"]and pin(raw)==M["validator"],"whole declared record programs")
chunks=[]
for e in M["archive"]["parts"]:
 path=HERE/V.relative(e["path"]);b=path.read_bytes();V.need(pin(b)==V.ident(e),"whole archive part");chunks.append(b)
b64=b"".join(chunks);V.need(pin(b64)==M["archive"]["base64"],"complete base64 stream")
compressed=base64.b64decode(b64,validate=True);V.need(pin(compressed)==M["archive"]["compressed"],"whole compact compressed stream")
z=zlib.decompressobj();decoded=z.decompress(compressed)+z.flush()
V.need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(decoded)==M["archive"]["decoded"],"single whole decoded compact archive")
A=V.parse(decoded);V.need(A["schema"]=="r47.ci22.lossless-original-records.v1"and A["identity"]==V.IDENTITY,"complete raw-record archive")
raws={}
for n,e in A["files"].items():
 b=e["whole_utf8"].encode();V.need(pin(b)==e["pin"]==M["files"][n],"whole untouched original member");raws[n]=b
V.need(set(raws)==set(M["files"]),"all complete raw members")
facts=V.verify_records(raws,A["zip_directory"],A["packed_proof_verification"])
zip_rechecked=False
if a.zip:
 path=pathlib.Path(a.zip);h=hashlib.sha256();size=0
 with path.open("rb")as f:
  while True:
   b=f.read(1048576)
   if not b:break
   h.update(b);size+=len(b)
 V.need(dict(bytes=size,sha256=h.hexdigest())==V.ZIP_PIN,"whole original ZIP")
 with zipfile.ZipFile(path)as Z:
  V.need(V.verify_packed_zip(Z,V.parse(raws["FINAL_REPORT.json"]))==A["packed_proof_verification"],"same full packed proof observations")
 zip_rechecked=True
print(json.dumps(dict(status=facts["status"],identity=V.IDENTITY,original_stages=22,selected_files=facts["selected_files"],selected_bytes=facts["selected_bytes"],all_original_raw_bytes_checked=True,original_zip_and_three_proofs_rechecked=zip_rechecked,source_predicates_reexecuted=False,compiler_executed=False,native_executed=False,Torch_executed=False,actual_cold=None,actual_native=None),sort_keys=True))
