#!/usr/bin/env python3
"""Derive the complete previous ZIP verifier only for this fixed successful CI archive."""
import ast,hashlib,json,os
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OLD=ROOT.parent/'ci53162950886-complete-custody-v1'
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
def put(p,b):
 with p.open('xb') as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
def main():
 raw=(OLD/'VERIFY_COMPLETE_ARTIFACT.py').read_bytes()
 assert len(raw)==6493
 before=raw.decode();after=before;edits=[]
 for old,new in [
 ('35439026','35457057'),
 ('91b4a5010fca8e1dd0987be75f0395ffa889a0c0851b15a3e1d320d98f2695d2','058aab88c4bd94785793d41a36885795edd0853ef90f0beb0abbc3d1e879b912'),
 ('53162950886','53174234280'),('18411711313','18414762781'),
 ('2102104c19e2e525e7dd509d05b7cb994b27c948','0cca47e692398f3170d7521410202bf260cbc10b'),
 ('582','588'),('192479190','192385639'),('60614','61038'),('35378390','35395997'),
 ('heptatorch.actual88f4-mov32-ci','heptatorch.actual38b5-exact-release-ci')]:
  n=after.count(old);assert n>0 and new not in after
  after=after.replace(old,new);edits.append({'before':old,'after':new,'count':n})
 inverse=after
 for e in reversed(edits):assert inverse.count(e['after'])==e['count'];inverse=inverse.replace(e['after'],e['before'])
 assert inverse==before;ast.parse(after)
 put(ROOT/'VERIFY_COMPLETE_ARTIFACT.py',after.encode())
 put(ROOT/'VERIFY_ARTIFACT_FULL_DERIVATION.json',enc({'schema':'heptatorch.ci53174234280.whole-archive-verifier-derivation.v1','before_complete_utf8':before,'after_complete_utf8':after,'before':pin(raw),'after':pin(after.encode()),'edits':edits,'whole_forward_and_inverse':True,'all_previous_ZIP_CRC_DEFLATE_EOF_modes_checks_unchanged':True,'originals_reexecuted':False}))
 w=(OLD/'RUN_BOUNDED.py').read_bytes();assert len(w)==3914 and hashlib.sha256(w).hexdigest()=='20d35dfb27f469c468512c0fdbd0479da9f86a771221682d756f8';put(ROOT/'RUN_BOUNDED.py',w)
 print(json.dumps({'status':'PASS_EXPLICIT_FIXED_ARCHIVE_DERIVATION_ONLY','verifier':pin(after.encode()),'original':pin(raw)},sort_keys=True))
if __name__=='__main__':main()
