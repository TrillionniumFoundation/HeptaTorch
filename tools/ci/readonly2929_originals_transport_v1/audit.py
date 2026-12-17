#!/usr/bin/env python3
"""Verify the complete transport derivation; no archive data or numerical execution."""
import ast,hashlib,json,sys
from pathlib import Path
def main():
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 root=Path(__file__).resolve().parents[3]
 here=Path(__file__).resolve().parent
 source=(here/'transport.py').read_bytes();basis=(root/'tools/ci/artifact_transport_v1.py').read_bytes();proof=json.loads((here/'source-inverse.json').read_bytes())
 assert hashlib.sha256(source).hexdigest()=="91748c58b6418d229893e33b4d7f4dc7fc1e9b8dd40bba43b5f0ac11a7346cac"==proof['source_sha256']
 assert hashlib.sha256(basis).hexdigest()=="7f052ec0d5888827b4b467aae63e94f03adfc49c846986774ecd2e2450c938ef"==proof['basis_sha256']
 inverse=source
 for edit in reversed(proof['edits']):
  before,after=edit['before'].encode(),edit['after'].encode()
  assert inverse.count(after)==edit['count']
  inverse=inverse.replace(after,before)
 assert inverse==basis
 forward=basis
 for edit in proof['edits']:
  before,after=edit['before'].encode(),edit['after'].encode()
  assert forward.count(before)==edit['count']
  forward=forward.replace(before,after)
 assert forward==source
 for name in ['transport.py','audit.py']:ast.parse((here/name).read_bytes(),filename=name)
 req=(here/'requests.json').read_bytes()
 assert hashlib.sha256(req).hexdigest()=="46b9a7a61e63a24cbf299554b115e7cfd282b825b0dc60b612a5407b1d557099"
 fields=json.loads(req)['requests'];assert set(fields)=={'readonly2929'}
 assert fields['readonly2929']['artifact_id']==17171119078 and fields['readonly2929']['bytes']==748105083
 print(json.dumps(dict(status='PASS_COMPLETE_ORIGINAL_ARTIFACT_HELPER_SOURCE_INVERSE',helper_sha256=proof['source_sha256'],fixed_original_artifact_id=17171119078,raw_part_limit=100663296,expected_parts=8,native_or_Torch_executed=False)),flush=True)
if __name__=='__main__':main()
