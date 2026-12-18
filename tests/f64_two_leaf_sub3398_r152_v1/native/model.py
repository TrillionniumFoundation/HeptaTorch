"""Whole original84-word/eight-table model, explicit two-parent and two-Saved extension."""
import json,sys
from pathlib import Path
import binding,derive
HERE=Path(__file__).resolve().parent
ORIGINAL=binding.ROOT/"tests/f64_inplace_ad_saved_v1/model.py"
raw=binding.read(ORIGINAL)
proof=json.loads(binding.read(HERE/"model-derivation.json"))
binding.need(derive.pin(raw)==proof["original"],"whole original105 graph model")
source,DERIVATION=derive.apply(raw,[(x["before"],x["after"],x["count"]) for x in proof["edits"]],"explicit both-Saved graph model")
binding.need(derive.pin(source.encode())==proof["effective"],"whole new dual-parent model")
derived=sys.modules[__name__]
need=binding.need
def initial_or_original_pages(memory,expected,initial_owner,has_known):
  if memory.q(8)!=1 or memory.q(4096)!=0:
   return derived.old.page_rows(memory,expected)
  need(not has_known and memory.raw==initial_owner,"only the identical captured empty initial Owner")
  need(all(memory.q(4096+8*i)==0 and memory.q(6144+8*i)==0 for i in range(256)),"all512 original descriptor page and Buffer pointers are zero")
  actual={k:derived.live_rows(memory,k) for k in range(1,9)}
  need(actual==expected and all(not actual[k] for k in (1,3,4,5,8)),"all eight exact initial live-table inventories")
  need(len(actual[2])==len(actual[6])==len(actual[7])==1,"one original Generator and its sole complete Buffer/Storage")
  generator,gr=next(iter(actual[7].items()));buffer,br=next(iter(actual[6].items()));storage,sr=next(iter(actual[2].items()))
  need(gr==(generator>>32,1,buffer,0,0,0,0,0) and br==(buffer>>32,1,storage,1,0,0,0,0),"complete original Generator/Buffer owner edges")
  need(sr[0:2]==(storage>>32,1) and sr[3:]==(5056,5056,1,1,0),"whole original 5056-byte Generator Storage")
  need(0<=memory.start+sr[2]<=len(memory.raw)-5056,"whole original Generator physical extent")
  return set(),set()
_INITIAL_ORIGINAL_PAGES=initial_or_original_pages
exec(compile(source,str(HERE/"effective-model.py"),"exec",dont_inherit=True,optimize=0),globals())
