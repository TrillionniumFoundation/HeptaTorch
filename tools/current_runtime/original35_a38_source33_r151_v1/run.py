"""Prepare one independent original33 source overlay; never execute native or Torch."""
import hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def sha(raw):return hashlib.sha256(raw).hexdigest()
def verify(index):
 for spelling,row in index["files"].items():
  path=Path(spelling)
  assert path.is_file() and not path.is_symlink()
  raw=path.read_bytes()
  assert len(raw)==row["bytes"] and sha(raw)==row["sha256"],spelling
def main():
 assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__
 request=json.loads((ROOT/"execution-request.json").read_bytes())
 index_raw=(ROOT/"input-index.json").read_bytes()
 assert sha(index_raw)==request["input_index_sha256"]
 index=json.loads(index_raw);verify(index)
 sys.path.insert(0,str(ROOT))
 from prepare_base import prepare_base
 from prepare_domains import prepare_domains
 from prepare_integration import integrate_routes,integrate_generator,integrate_fe,integrate_preflight
 from prepare_finish import finish
 ctx=prepare_base()
 prepare_domains(ctx)
 integrate_routes(ctx)
 integrate_generator(ctx)
 integrate_fe(ctx)
 integrate_preflight(ctx)
 report=finish(ctx)
 verify(index)
 assert report["original_33_stages_executed"] is False and report["native_executed"] is False
 print(json.dumps(dict(all_inputs_unchanged=True,source_preparation_complete=True,
  original33_executed=False,native_executed=False)),flush=True)
if __name__=="__main__":main()
