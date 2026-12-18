"""Bind the complete current public-gradient publication bodies before using the original ownership protocol."""
import hashlib,json,re
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def verify(raw):
    need(pin(raw)==dict(bytes=11316532,sha256="5df78f18e9d8296457ecd1a226485342dd83ccb4a39f6af26b8ec751cad25c6f"),"entire actual admitted class-index aggregate")
    expected=json.loads((HERE/"public-gradient-ownership-bodies.json").read_bytes())
    matches=list(re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n",raw,re.M|re.S))
    actual={m[1].decode():m[0] for m in matches}
    need(len(actual)==len(matches)==3471,"whole actual unique source population")
    need(set(expected)=={"gradient_get_public","ranknmmad3128_previous_gradient_get_public","publish_tensor","retained_publish_original","retained_row","retained_row_release_original"},"entire declared ownership routing bodies")
    for name,body in expected.items():need(actual[name]==body.encode(),"complete original public ownership body: "+name)
    branch=b'  already_public:bool = compare.ge(previous_public_count,v163)\n  public_word:u64 = select(already_public,previous_public_word,v163)\n  v164:u64 = call(v158,v162,public_word) {"function":"putw"}\n'
    need(actual["retained_publish_original"].count(branch)==1,"existing public word is preserved by the exact original publication branch")
    return dict(status="PASS_COMPLETE_ORIGINAL_PUBLIC_GRADIENT_OWNERSHIP_SOURCE",source=pin(raw),
        complete_bodies={n:pin(actual[n]) for n in expected},duplicate_handle_policy="one outstanding public handle; duplicate publication requires the complete actual descriptor public word to remain exactly one",
        original_final_eight_table_empty_lifetime_still_required=True,native_executed=False,Torch_executed=False)
