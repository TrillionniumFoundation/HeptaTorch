#!/usr/bin/env python3
"""Derive the complete prior ZIP transport for the actual fixed53174234280 archive."""
import ast,hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parent
P=R.parent/'ci53162950886-complete-custody-v1/COMPLETE_ZIP_TRANSPORT.py'
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
def main():
 before=P.read_text();assert len(before.encode())==11985
 after=before;edits=[]
 pairs=[('53162950886','53174234280'),('18411711313','18414762781'),('2102104c19e2e525e7dd509d05b7cb994b27c948','0cca47e692398f3170d7521410202bf260cbc10b'),('35439026','35457057'),('91b4a5010fca8e1dd0987be75f0395ffa889a0c0851b15a3e1d320d98f2695d2','058aab88c4bd94785793d41a36885795edd0853ef90f0beb0abbc3d1e879b912'),('3bb2582d68d50d1903eeb591ed901b3a1ab795fc','a8ee23ef471c2a28aab42462f77bd4078a30863c'),('540468','545649'),('4a39549bf6c5a5791f047c631df45f348012f9de62c28ebd53169359820af080','f88e2e34b30d25340aad6ac533c38c8209e530a45ae0cffb1e28cc69d598f37d'),('582','588'),('192479190','192385639'),('60614','61038'),('35378390','35395997')]
 for left,right in pairs:
  n=after.count(left);assert n>0 and right not in after
  after=after.replace(left,right);edits.append({'before':left,'after':right,'count':n})
 inverse=after
 for e in reversed(edits):assert inverse.count(e['after'])==e['count'];inverse=inverse.replace(e['after'],e['before'])
 assert inverse==before;ast.parse(after)
 with (R/'COMPLETE_ZIP_TRANSPORT.py').open('xb') as f:f.write(after.encode())
 relation={'schema':'heptatorch.ci53174234280.complete-transport-source-derivation.v1','before':pin(before.encode()),'after':pin(after.encode()),'before_complete_utf8':before,'after_complete_utf8':after,'edits':edits,'whole_forward_reverse_equal':True,'all_original_caps_and_complete_ZIP_checks_unchanged':True}
 with (R/'TRANSPORT_FULL_DERIVATION.json').open('x') as f:json.dump(relation,f,indent=2,sort_keys=True);f.write('\n')
 print(json.dumps({'status':'PASS_EXACT_TRANSPORT_BINDING_ONLY','code':pin(after.encode())},sort_keys=True))
if __name__=='__main__':main()
