import hashlib,json
from pathlib import Path
OLD=Path('/home/agent/heptatorch-original9-two-original-libraries-preflight-r3.py')
OUT=Path('/home/agent/heptatorch-resource7-preflight-v4')
OUT.mkdir()
original=OLD.read_bytes();text=original.decode();edits=[]
def edit(a,b,count=1):
 global text
 assert text.count(a)==count and b not in text,a[:100]
 text=text.replace(a,b);edits.append(dict(before=a,after=b,count=count))
edit("out=ROOT/'complete-original-libraries-preflight-v3'","out=ROOT/'resource7-source-paths-preflight-v4'")
edit("for group,original in ORIGINALS.items():","for group,original in [('resource7',ORIGINALS['resource7'])]:")
edit("('original9_'+group+'_unified2662_v2')","('original9_'+group+'_unified2662_v3')")
edit("    group_producers=dict(producers)\n","    group_producers=dict(producers)\n    for name in source['files']:\n     path=here/name;raw=inputs.bind(path);group_producers[str(path)]=pin(raw)\n")
edit("  producers[str(Path(__file__).resolve())]=pin(inputs.bind(Path(__file__).resolve()))\n",
"  producers[str(Path(__file__).resolve())]=pin(inputs.bind(Path(__file__).resolve()))\n  prior3=json.loads(inputs.bind(ROOT/'complete-original-libraries-preflight-v3/report.json','ccf1b7759abcf6e3327f41515fa2c1a625c6085c5236ad39c947762919406397'))\n  assert prior3['status']=='FAIL_SOURCE_PREFLIGHT' and prior3['groups']['resource7']['status']=='FAIL_SOURCE_PREFLIGHT' and not prior3['native_executed']\n  current_stage=json.loads(inputs.bind(ROOT/'resource7-source-stage-v3.json'))\n  for record in current_stage['files']:\n   path=ROOT/record['path'];raw=inputs.bind(path,record['sha256'])\n   assert len(raw)==record['bytes'] and stat.S_IMODE(path.stat().st_mode)==record['mode']\n   producers[str(path)]=pin(raw)\n")
edit("'PASS_COMPLETE_TWO_ORIGINAL_LIBRARIES_AND_CURRENT2662_SOURCE_ONLY'","'PASS_RESOURCE7_ALL59_CURRENT2662_SOURCE_ROUTES_ONLY'")
result=text.encode();compile(result,'preflight.py','exec')
inverse=text
for e in reversed(edits):assert inverse.count(e['after'])==e['count'];inverse=inverse.replace(e['after'],e['before'])
assert inverse.encode()==original
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
proof=dict(original=pin(original),derived=pin(result),edits=edits,whole_original_inverse_exact=True,numerical_predicates_modified=False)
(OUT/'original-two-library-preflight-v3.py').write_bytes(original)
(OUT/'preflight.py').write_bytes(result)
(OUT/'preflight-source-inverse.json').write_text(json.dumps(proof,indent=2,sort_keys=True)+'\n')
print(json.dumps(dict(source=pin(result),edits=len(edits)),sort_keys=True))

