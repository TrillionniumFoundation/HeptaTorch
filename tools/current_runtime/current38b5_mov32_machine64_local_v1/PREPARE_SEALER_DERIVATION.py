import hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parent
a=(R.parent/'machine38b5a8b2-v1/DERIVE_SEALER.py').read_text()
changes=[('38b5a8b2','38b5_mov32'),('8f0a25982fae9eda528eb333e8724c9fea73dd12da7fa11819d04f246da05a2f','ad2f27d43fd13a7cd1af232f69c1755a0f5e6bf4f045adcf8483c721c4ba1ec7'),('935cf6399253ac8082f37fb13b5b254e40592b0df28d34fc5874f77b0c04ae16','6f4cc03b6df5719629f9289605fc83130b9ffdb14f50333c6d3bb4768a79b56f'),('20418','33431')]
b=a;edits=[]
for x,y in changes:
 n=b.count(x);assert n>0 and y not in b;b=b.replace(x,y);edits.append(dict(before=x,after=y,count=n))
rev=b
for e in reversed(edits):assert rev.count(e['after'])==e['count'];rev=rev.replace(e['after'],e['before'])
assert rev==a
for n,s in [('DERIVE_SEALER.py',b),('SEALER_DERIVATION_FULL_INVERSE.json',json.dumps(dict(schema='heptatorch.compact38-machine-sealer-derivation.v1',before_utf8=a,after_utf8=b,edits=edits,whole_inverse_equal=True,native_executed=False),sort_keys=True,indent=2)+'\n')]:
 with(R/n).open('x')as f:assert f.write(s)==len(s)
 assert(R/n).read_text()==s
print(json.dumps(dict(status='PASS_FULL_SOURCE_INVERSE',bytes=len(b.encode()),sha256=hashlib.sha256(b.encode()).hexdigest())))
