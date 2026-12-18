from pathlib import Path
import ast,hashlib,json
p=Path(__file__).resolve().parent/'package-v3/tools/current_runtime/portable_training3478_source_v1'
d=json.loads((p/'inputs.json').read_text());d['producer_inputs']={}
for n in ['materialize.py','common.py','admission.py']:
 raw=(p/n).read_bytes();ast.parse(raw);compile(raw,str(p/n),'exec');d['producer_inputs'][n]={'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()};(p/n).chmod(0o644)
raw=(json.dumps(d,sort_keys=True,indent=2)+'\n').encode();(p/'inputs.json').write_bytes(raw);(p/'inputs.json').chmod(0o644)
print(json.dumps({'lock':{'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()},'producer_inputs':d['producer_inputs']}))
