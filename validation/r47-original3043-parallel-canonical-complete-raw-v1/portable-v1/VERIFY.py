"""Verify regrouped transport and all original member bytes without original host paths."""
import hashlib,json
from pathlib import Path
PINS=json.loads("{\"ORIGINAL_ARTIFACT_INDEX.json\":{\"bytes\":54678,\"sha256\":\"9125896a0846ceef36e9ff4c5ced55f21762888128ddb4b9d862c30be2894333\"},\"ARTIFACT_INDEX.json\":{\"bytes\":33897,\"sha256\":\"d611e6fa279ac2b79e899d8f3b357ba53005b119014204b72c9982ccd9e2269e\"},\"COMPLETE_GROUPING.json\":{\"bytes\":65933,\"sha256\":\"7671029aa14497668ef8c5e9ad70d299e44a38e5e20554ce7a8faffe4b16fb33\"},\"READ_ARCHIVE.py\":{\"bytes\":3870,\"sha256\":\"6af9c859e9caf5211aa947fbeddc4ef09e314a37dad0680832118da6e26cc071\"}}")
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def need(v,s):
 if not v:raise AssertionError(s)
def main():
 root=Path(__file__).resolve().parent
 raw={}
 for name,wanted in PINS.items():
  f=root/name;need(f.is_file() and not f.is_symlink(),"regular metadata")
  raw[name]=f.read_bytes();need(pin(raw[name])==wanted,"whole metadata "+name)
 old=json.loads(raw["ORIGINAL_ARTIFACT_INDEX.json"]);new=json.loads(raw["ARTIFACT_INDEX.json"]);g=json.loads(raw["COMPLETE_GROUPING.json"])
 need(g["original_index"]==pin(raw["ORIGINAL_ARTIFACT_INDEX.json"]),"old index")
 need(g["new_index"]==pin(raw["ARTIFACT_INDEX.json"]),"new index")
 need(g["old_parts"]==234 and g["new_parts"]==107,"group counts")
 old_rest={k:v for k,v in old.items() if k!="parts"};new_rest={k:v for k,v in new.items() if k!="parts"}
 need(old_rest==new_rest,"only transport grouping changed")
 flat=[]
 for row in g["rows"]:
  name=row["name"];need(Path(name).name==name,"group basename")
  f=root/name;need(f.is_file() and not f.is_symlink(),"regular group")
  b=f.read_bytes();need(pin(b)=={k:row[k]for k in("bytes","sha256")},"group bytes")
  need(b.endswith(b"\n") and b.count(b"\n")==1,"single LF");chars=b[:-1];off=0
  for original in row["original_parts"]:
   n=original["bytes"]-1;part=chars[off:off+n]+b"\n";off+=n
   need(pin(part)=={k:original[k]for k in("bytes","sha256")},"original part restored")
   flat.append(original)
  need(off==len(chars),"exact group extent")
 need(flat==old["parts"],"all original parts in original order")
 need([{k:r[k]for k in("name","bytes","sha256")}for r in g["rows"]]==new["parts"],"all new parts")
 scope={"__name__":"exact_original_reader","__file__":str(root/"READ_ARCHIVE.py")}
 exec(compile(raw["READ_ARCHIVE.py"],str(root/"READ_ARCHIVE.py"),"exec"),scope)
 report=scope["verify_transport"](root/"ARTIFACT_INDEX.json")
 report.update(regrouping_verified=True,original_part_count=234,delivery_part_count=107,original_reader=pin(raw["READ_ARCHIVE.py"]))
 print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
