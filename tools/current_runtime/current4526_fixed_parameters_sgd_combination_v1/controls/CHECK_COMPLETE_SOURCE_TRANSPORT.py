"""Independent exact five-part source-proof inverse; no model or native."""
import argparse,base64,hashlib,json,zlib
from pathlib import Path
INDEX=(3322,"e011492afa65c2a731970e4a4c1c7b21f74dd3d993cb99ecb2e72e05a166c511")
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def main():
 p=argparse.ArgumentParser();p.add_argument("--transport",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 a.output.mkdir(parents=True,exist_ok=False);raw=(a.transport/"TRANSPORT.json").read_bytes()
 assert(len(raw),hashlib.sha256(raw).hexdigest())==INDEX
 index=json.loads(raw);assert len(index["parts"])==5 and index["exact_decoded_cap"]==1707317
 assert {p.name for p in a.transport.iterdir()}=={"TRANSPORT.json"}|{"part-%03d.json"%i for i in range(5)}
 chunks=[];offset=0
 for i,row in enumerate(index["parts"]):
  assert row["name"]=="part-%03d.json"%i and type(row["offset"])is int and row["offset"]==offset
  path=a.transport/row["name"];assert not path.is_symlink();raw=path.read_bytes();assert pin(raw)==row["carrier"]
  carrier=json.loads(raw);assert carrier["schema"]=="heptatorch.exact.binary-part.v1"and type(carrier["offset"])is int and carrier["offset"]==offset
  part=base64.b64decode(carrier["base64"],validate=True);assert base64.b64encode(part).decode()==carrier["base64"]
  assert pin(part)==row["raw"]and type(carrier["part_bytes"])is int and carrier["part_bytes"]==len(part)and carrier["part_sha256"]==pin(part)["sha256"]
  assert len(part)==min(65536,297855-offset);chunks.append(part);offset+=len(part)
 packed=b"".join(chunks);assert pin(packed)==index["compressed"]
 d=zlib.decompressobj();decoded=d.decompress(packed,1707318)
 assert d.eof and not d.unconsumed_tail and not d.unused_data and pin(decoded)==index["decoded"]
 out=a.output/"COMPLETE_SOURCE_RELATION.json.zlib";out.write_bytes(packed);assert out.read_bytes()==packed
 report={"status":"PASS_COMPLETE5_PARTS_AND_WHOLE_ZLIB_INVERSE","compressed":pin(packed),"decoded":pin(decoded),"native_executed":False,"models_executed":False}
 (a.output/"REPORT.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n");print(json.dumps(report))
if __name__=="__main__":main()
