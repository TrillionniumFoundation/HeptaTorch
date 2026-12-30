from pathlib import Path
import json,hashlib
H=Path(__file__).resolve().parent
enc=lambda x:(json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
def pin(s):
 b=s.encode()if isinstance(s,str)else s
 return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def derive(before,edits,path,inverse):
 s=before;steps=[]
 for a,b in edits:
  assert s.count(a)==1,(path,a[:160]);p=s.index(a);out=s[:p]+b+s[p+len(a):]
  assert out[:p]+a+out[p+len(b):]==s
  steps.append({'before':a,'after':b,'offset':p,'input':pin(s),'output':pin(out)});s=out
 with (H/path).open('x')as f:f.write(s)
 with (H/inverse).open('xb')as f:f.write(enc({'before':{**pin(before),'whole_utf8':before},'after':{**pin(s),'whole_utf8':s},'steps':steps}))
validator=(H.parent/'precision-logical-not-v1/HIA_VM.py').read_text()
a='"int.shl.checked", "int.shr.checked", "int.div.checked", "int.rem.checked"):'
b='"int.shl.checked", "int.shr.checked", "int.div.checked", "int.rem.checked", "int.add.checked", "int.sub.checked", "int.mul.checked"):'
derive(validator,[(a,b)],'TYPED_CFG_VALIDATOR.py','TYPED_CFG_VALIDATOR_INVERSE.json')
frame=(H/'CHECK_CAPTURED_PUBLIC_FRAME.py').read_text()
a="    raw, fs = functions()\n"
b="    raw, fs = functions()\n    extra_names = ('rankn_cast_ad_view_backward_r46_v1', 'normalization_cast_capture_r46_v1')\n    for n in extra_names:\n        fs[n] = (HERE / 'high-view-capture-candidate-v1' / (n + '.hepta')).read_text()\n    sys.dont_write_bytecode = True\n"
a2="    directory = HERE / ('public-frame-v1-' + case + '-r' + str(rank) + '-d' + str(target_dtype))\n"
b2="    directory = HERE / ('public-frame-v2-' + case + '-r' + str(rank) + '-d' + str(target_dtype))\n    predecessor_directory = directory\n    if step == 5:\n        directory.mkdir(exist_ok=False)\n        predecessor_directory = HERE / ('public-frame-v1-' + case + '-r' + str(rank) + '-d' + str(target_dtype))\n        assert case == '050' and rank == 5 and target_dtype == 0\n        prefix = []\n        for i in range(5):\n            m = json.loads((predecessor_directory / (str(i).zfill(2) + '.meta.json')).read_bytes())\n            packed = (predecessor_directory / (str(i).zfill(2) + '.json.zlib')).read_bytes()\n            decoded = zlib.decompress(packed)\n            assert pin(decoded) == m['complete_record']\n            r = json.loads(decoded)\n            assert r['exception'] is None and r['response_status'] == 0\n            assert not set(extra_names).intersection(r['calls'])\n            prefix.append({'step': i, 'complete_record': pin(decoded), 'packed': pin(packed), 'no_new_function_called': True, 'owner_after': m['owner_after']})\n        with (directory / 'PREFIX_LINEAGE.json').open('xb') as f:\n            f.write(enc({'source_derived_prefix': prefix, 'native_executed': False, 'new_functions_not_called_in_preserved_prefix': list(extra_names)}))\n"
a3="        prior = json.loads((directory / (str(step - 1).zfill(2) + '.meta.json')).read_text())\n"
b3="        prior = json.loads((predecessor_directory / (str(step - 1).zfill(2) + '.meta.json')).read_text())\n"
a4="        state = bytearray((directory / (str(step - 1).zfill(2) + '.owner.raw')).read_bytes())\n"
b4="        state = bytearray((predecessor_directory / (str(step - 1).zfill(2) + '.owner.raw')).read_bytes())\n"
a5="'overrides': {n: pin(fs[n].encode()) for n in ('retained_enable', 'r45_leaf_view_route', 'scanad3845_basic', 'retainedlayout_leaf_valid')},"
b5="'overrides': {n: pin(fs[n].encode()) for n in ('retained_enable', 'r45_leaf_view_route', 'scanad3845_basic', 'retainedlayout_leaf_valid') + extra_names},"
derive(frame,[(a,b),(a2,b2),(a3,b3),(a4,b4),(a5,b5)],'CHECK_CAPTURED_PUBLIC_FRAME.v2.py','CHECK_CAPTURED_PUBLIC_FRAME_V2_INVERSE.json')
