#!/usr/bin/env python3
"""Read the completed archive-verifier derivation and install the unchanged bounded reader wrapper."""
import ast,hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parent
O=R.parent/'ci53162950886-complete-custody-v1'
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def main():
 relation=json.loads((R/'VERIFY_ARTIFACT_FULL_DERIVATION.json').read_bytes())
 before=(O/'VERIFY_COMPLETE_ARTIFACT.py').read_bytes();after=(R/'VERIFY_COMPLETE_ARTIFACT.py').read_bytes()
 assert relation['before_complete_utf8'].encode()==before and relation['after_complete_utf8'].encode()==after
 text=before.decode()
 for e in relation['edits']:assert text.count(e['before'])==e['count'];text=text.replace(e['before'],e['after'])
 assert text.encode()==after
 for e in reversed(relation['edits']):assert text.count(e['after'])==e['count'];text=text.replace(e['after'],e['before'])
 assert text.encode()==before;ast.parse(after)
 wrapper=(O/'RUN_BOUNDED.py').read_bytes()
 assert pin(wrapper)=={'bytes':3914,'sha256':'20d35dfb27f469c468512c0fdbd0479da9f86a771221fd6863ca221682d756f8'}
 with (R/'RUN_BOUNDED.py').open('xb') as f:assert f.write(wrapper)==len(wrapper)
 assert (R/'RUN_BOUNDED.py').read_bytes()==wrapper
 report={'status':'PASS_COMPLETE_ARCHIVE_CONTROLS_READBACK','verifier_before':pin(before),'verifier_after':pin(after),'whole_inverse':True,'wrapper':pin(wrapper),'previous_deriver_status':'FAIL_after_verifier_creation_wrong_truncated_wrapper_pin_literal','previous_deriver_reexecuted':False,'archive_or_controllers_executed':False}
 (R/'ARCHIVE_PREPARATION_REVIEW.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
 print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
