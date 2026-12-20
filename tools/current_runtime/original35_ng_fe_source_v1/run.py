"""Execute the complete finite FE99 source proof from restored originals."""
from pathlib import Path
import argparse,gzip,hashlib,json,sys,time,types
def module(path,name):
 m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(path.read_bytes(),str(path),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
def main():
 p=argparse.ArgumentParser();p.add_argument('--restored',required=True);p.add_argument('--output',required=True);a=p.parse_args();root=Path(a.restored).resolve(strict=True);out=Path(a.output);out.mkdir(parents=True,exist_ok=False);repo=root/'repository';fe=repo/'tools/current_runtime/retained800_owner_source_domains_v1';prefix=repo/'tools/current_runtime/successor_admission/ng_original35_source_v1'
 entry=module(fe/'basis-fe97/source_domains.py','packet_FE_original');checker=module(prefix/'fe_complete_ng.py','packet_FE_current');owner=json.loads((fe/'basis-fe97/owner-contract.json').read_bytes());tomb=json.loads((fe/'basis-fe97/tombstone-contract.json').read_bytes());start=time.monotonic()
 proof=checker.prove_bodies((root/'inputs/runtime.hepta').read_bytes(),(root/'inputs/canonical800.hepta').read_bytes(),(root/'inputs/rng03.hepta').read_bytes(),owner,tomb,entry.selected_names(owner,tomb),repository=repo)
 raw=(json.dumps(proof,sort_keys=True,indent=2)+'\n').encode();(out/'proof.json.gz').write_bytes(gzip.compress(raw,mtime=0));report=dict(status=proof['status'],proof_bytes=len(raw),proof_sha256=hashlib.sha256(raw).hexdigest(),elapsed=time.monotonic()-start,closure=len(proof['actual_complete_selected_closure']),changed=proof['changed_body_count'],native_executed=False)
 (out/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps(report))
if __name__=='__main__':main()
