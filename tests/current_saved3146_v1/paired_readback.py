"""Entire prior paired reader plus the fourth whole builder inverse."""
from pathlib import Path
import json
import derive
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
path=ROOT/'tests/current_f64_clone3143_v1/paired_readback.py'
raw=path.read_bytes()
declaration=json.loads((HERE/'derivations.json').read_bytes())['paired_readback']
derive.need(derive.pin(raw)==declaration['original'],'whole fixed original3143 pair wrapper')
prior=dict(__name__='saved3146_prior_pair',__file__=str(HERE/'paired_readback.py'))
exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),prior)
base=prior['source'].encode()
derive.need(derive.pin(base)==declaration['prior_effective'],'entire effective3143 reader')
source,proof=derive.apply(base,[(x['before'],x['after'],x['count']) for x in declaration['current']['edits']],declaration['current']['label'])
derive.need(proof==declaration['current'] and path.read_bytes()==raw,'whole inverse and original unchanged')
DERIVATION=dict(complete_prior=prior['DERIVATION'],complete_current=proof)
scope=dict(__name__='saved3146_complete_pair',__file__=str(HERE/'paired_readback.py'))
exec(compile(source,str(path)+':whole3146-four-builder-chain','exec',dont_inherit=True,optimize=0),scope)
source_paths=scope['source_paths']
paired_readback=scope['paired_readback']
