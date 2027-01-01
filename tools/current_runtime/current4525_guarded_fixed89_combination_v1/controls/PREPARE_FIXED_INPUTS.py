"""Create exact new fixed-proof input copies; no model or native execution."""
import ast,hashlib,json,os,stat
from pathlib import Path
ROWS=json.loads("[{\"name\":\"CHECK_TOTAL_CONSTANTS_RELATION.py\",\"source\":\"/workspace/library-files/heptatorch-execution-cp175/source/af72-total-constants-v1/controls/CHECK_TOTAL_CONSTANTS_RELATION.py\",\"bytes\":12896,\"sha256\":\"fb6fe79bb13d6462893bab8884b9dacd9933e9edc6c9ed4159d9a34a87337868\"},{\"name\":\"CHECK_COMMON_TOTAL_VALUES.py\",\"source\":\"/workspace/library-files/heptatorch-execution-cp175/source/block-total-values-v1/controls/CHECK_COMMON_TOTAL_VALUES.py\",\"bytes\":10945,\"sha256\":\"40ede8a1b1bdd1907f6fdc52022bc4169a6b7c7f4e0e6c3999078864175d33df\"},{\"name\":\"FIXED_CF_RELATION.json.zlib\",\"source\":\"/workspace/library-files/heptatorch-execution-cp175/source/af72-total-constants-v1/actual-v1/COMPLETE_SOURCE_RELATION.json.zlib\",\"bytes\":497216,\"sha256\":\"0e1098deca152409408e98e6e1299e062ce70c55ac8dde8cd2c0aa1908f188b7\"},{\"name\":\"FIXED_CSE_RELATION.json.zlib\",\"source\":\"/workspace/library-files/heptatorch-execution-cp175/source/block-total-values-v1/actual-v1/COMPLETE_SOURCE_RELATION.json.zlib\",\"bytes\":788771,\"sha256\":\"2203d3f6c52f3cf6feeac33608a102291a69b7c9a7716d958d4b505929771af6\"}]")
ROOT=Path("/workspace/library-files/heptatorch-execution-cp175/source/guarded-fixed-scalar-combination-v1")
def fields(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_uid,s.st_gid,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def main():
 out=ROOT/"INPUTS_PREPARED.json";assert not out.exists();observed=[]
 for row in ROWS:
  src=Path(row["source"]);dst=ROOT/"controls"/row["name"]
  assert not src.is_symlink()and not dst.exists()
  with src.open("rb")as f:
   a=os.fstat(f.fileno());b=f.read();z=os.fstat(f.fileno())
  assert stat.S_ISREG(a.st_mode)and fields(a)==fields(z)==fields(src.lstat())and pin(b)=={k:row[k]for k in("bytes","sha256")}
  with dst.open("xb")as f:assert f.write(b)==len(b)
  assert dst.read_bytes()==b
  observed.append({**row,"source_nine_fields":fields(a),"destination":str(dst),"new_nine_fields":fields(dst.lstat()),"whole_equal":True})
 controls=[]
 for p in sorted((ROOT/"controls").glob("*.py")):
  raw=p.read_bytes();ast.parse(raw);compile(raw,str(p),"exec");controls.append({"name":p.name,**pin(raw)})
 report={"schema":"heptatorch.fixed89.actual-input-copy-preparation.v1","status":"PASS","fixed_input_rows":observed,
         "all_complete_python_AST_and_compile":controls,"source_model_started":False,"native_executed":False}
 out.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print(json.dumps({"status":"PASS","report":pin(out.read_bytes()),"fixed_inputs":len(observed),"complete_AST_count":len(controls)}))
if __name__=="__main__":main()
