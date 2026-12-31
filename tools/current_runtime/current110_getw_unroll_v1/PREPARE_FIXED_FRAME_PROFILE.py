"""Bind the original bounded full-prefix diagnostic to actual v10/getw images."""
from pathlib import Path
import ast,hashlib,json,zipfile
G=Path('/workspace/heptatorch-getw-fixed8-v1')
OLD=Path('/workspace/heptatorch-numeric-query-journal-recovery-v2/PROFILE_ARCHIVED_ATOMICITY.v10.py')
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
raw=OLD.read_bytes();text=raw.decode();steps=[]
def edit(name,before,after):
 global text
 assert text.count(before)==1,name
 old=text;text=text.replace(before,after);steps.append({'name':name,'before':before,'after':after,'whole_before':pin(old.encode()),'whole_after':pin(text.encode())})
inputs=G/'profile-inputs';inputs.mkdir(exist_ok=False)
with zipfile.ZipFile('/tmp/heptatorch-query-journal-52906211096/complete.zip') as z:
 b=z.read('restored/client14/heptatorch/_native.py');assert pin(b)=={'bytes':18709,'sha256':'4dec04918159b07a2cb0c4e75932ce176c7db3e023d751be793c7a5d9afbd026'}
 (inputs/'_native.py').write_bytes(b)
for name in ['owner_observer.py','owner_client.py']:
 p=Path('/workspace/heptatorch-owner-bulk-formal-v3/frozen-repository/tests/current110_original3043/original')/name
 (inputs/name).write_bytes(p.read_bytes())
edit('exact frozen v9 archive',"BASE = Path('/tmp/heptatorch-numeric-query-journal-recovery-v2/archive')","BASE = Path('/tmp/heptatorch-query-journal-52906211096')")
edit('fresh two diagnostic outputs',"OUT = Path('/tmp/heptatorch-numeric-query-journal-recovery-v2/bounded-atomicity-'+TARGET+'-v10')","OUT = Path('/tmp/heptatorch-getw-fixed8-v1/bounded-atomicity-'+TARGET+'-v1')")
edit('archive whole bytes',"'b07b818361429de8c8040aa864119cb7e310f4093f72efa2d7a7096937096271'","'163486394f239d0fa426b62151428ed60fec9afaa5a2257af73a5ddd75865e9e'")
edit('new actual image identity',"NATIVE_SHA = '411f6f2d1f23c995081d0d4c2b46d90620786bb4a9c892dd3613644f98f73493' if TARGET=='candidate' else '8f898d43946becbf2f8b0627621cc6d36c3e29645ff16cca84411cf52e0f263d'","NATIVE_SHA = 'd371caaa1256ce85105228a1a84b23f917311f36ca396656ade59f1daf84c876' if TARGET=='candidate' else '7c60440b5b1fb8fba57a57e2da13eba49ed725a7c178dc9f0a7b0693213246fc'")
edit('actual image locator without rewriting recorded provenance',"CANDIDATE = Path('/tmp/heptatorch-numeric-query-journal-recovery-v2/diagnostic-build-recovery-v12/heptatorch')","CANDIDATE = Path('/tmp/heptatorch-getw-fixed8-v1/native-build-v1/heptatorch') if TARGET=='candidate' else Path('/workspace/heptatorch-root-owner-journal-bulk-io-recovered-v1/restored/native-build/heptatorch')\nDECLARED_NATIVE_PATH = '/tmp/heptatorch-getw-fixed8-v1/native-build-v1/heptatorch' if TARGET=='candidate' else '/tmp/heptatorch-root-owner-journal-bulk-io-v1/native-build/heptatorch'\nBUILD_PIN = {'bytes':250560,'sha256':'f50c3db57319dd76fdee7765ed8189ba1984b84bda4ced0cfbadc46d05af2f7e'} if TARGET=='candidate' else {'bytes':248184,'sha256':'05723d2bb0f53a01aa6d8bb72e24b1e2919ef5dc1b66588ff15f59c7146e1c39'}")
edit('actual archive size assertion','ZIP.stat().st_size == 273272619','ZIP.stat().st_size == 239660211')
edit('actual archive recorded size',"'archive': {'bytes': 273272619, 'sha256': SHA}","'archive': {'bytes': 239660211, 'sha256': SHA}")
edit('actual image complete size',"'native': {'bytes':16777216 if TARGET=='candidate' else 16756736, 'sha256': NATIVE_SHA}","'native': {'bytes':16773120, 'sha256': NATIVE_SHA}")
edit('v9 archived executable identity retained',"'original_native': {'bytes':16756736,'sha256':'8f898d43946becbf2f8b0627621cc6d36c3e29645ff16cca84411cf52e0f263d'}","'original_native': {'bytes':16777216,'sha256':'411f6f2d1f23c995081d0d4c2b46d90620786bb4a9c892dd3613644f98f73493'}")
edit('same complete NativeSession source',"BASE / 'sources/restored/client14/heptatorch/_native.py'","Path('/workspace/heptatorch-getw-fixed8-v1/profile-inputs/_native.py')")
edit('same complete Owner observer source',"BASE / 'sources/tests/current110_original3043/original/owner_observer.py'","Path('/workspace/heptatorch-getw-fixed8-v1/profile-inputs/owner_observer.py')")
edit('actual full build report',"pin(build_raw)=={'bytes':248289,'sha256':'a500365447d809fc017018cd24c9a3f14962e730b20b7e2865b94a83a015e53c'}","pin(build_raw)==BUILD_PIN")
edit('actual report whole image tuple',"build['native']=={'path':str(CANDIDATE),'bytes':16777216,'sha256':'411f6f2d1f23c995081d0d4c2b46d90620786bb4a9c892dd3613644f98f73493'}","build['native']=={'path':DECLARED_NATIVE_PATH,'bytes':16773120,'sha256':NATIVE_SHA}")
edit('both actual physical images',"raw_native=CANDIDATE.read_bytes() if TARGET=='candidate' else raw_native","raw_native=CANDIDATE.read_bytes()")
edit('whole actual image final check',"need(BUILD_REPORT.read_bytes()==build_raw,'final whole candidate build report reread')","need(BUILD_REPORT.read_bytes()==build_raw,'final whole candidate build report reread')\n            need(pin(CANDIDATE.read_bytes())==result['native'],'final whole physical executable reread')")
ast.parse(text)
back=text
for s in reversed(steps):
 assert back.count(s['after'])==1,s['name'];back=back.replace(s['after'],s['before']);assert pin(back.encode())==s['whole_before']
assert back.encode()==raw
(G/'PROFILE_FIXED_FRAMES.py').write_text(text)
(G/'PROFILE_CONTROLLER_WHOLE_INVERSE.json').write_bytes(enc({'schema':'heptatorch.getw-fixed8.original-fixed-prefix-controller-inverse.v1','before':{**pin(raw),'whole_utf8':raw.decode()},'after':{**pin(text.encode()),'whole_utf8':text},'steps':steps,'original_population_and_limits_unchanged':True,'native_executed':False}))
print(json.dumps({'controller':pin(text.encode()),'steps':len(steps),'whole_reverse':pin(back.encode())},sort_keys=True))
