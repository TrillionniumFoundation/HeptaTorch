"""Adapt the complete original preflight to five exact source changes."""
import ast,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
BASE=Path('/workspace/heptatorch-owner-bulk-formal-v3')
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(j):return (json.dumps(j,sort_keys=True,indent=2)+'\n').encode()
def main():
    before=(BASE/'CHECK_FORMAL_BULK_IO.template.py').read_bytes();text=before.decode();steps=[]
    def edit(old,new,count=1):
        nonlocal text
        need(text.count(old)==count,'exact preflight edit '+repr(old[:80]))
        for _ in range(count):
            at=text.index(old);prior=text.encode();text=text[:at]+new+text[at+len(old):]
            steps.append(dict(offset=at,before=pin(prior),after=pin(text.encode()),before_utf8=old,after_utf8=new))
    for old,new in [('current110_query_journal_bulk_io','current110_souget_fixed8'),('current110-query-journal-bulk-io','current110-souget-fixed8')]:edit(old,new,text.count(old))
    edit("'source82/tools/current_runtime/build.py'},'exact three source files')","'source82/tools/current_runtime/build.py','source82/tools/current_runtime/source/runtime.hepta','source82/tools/current_runtime/source/units/scan3920v1_00.hepta'},'exact five source files')")
    edit("after['source_counts']==before['source_counts']and after['expected_native_sha256']is None","before['source_counts']==dict(functions=4470,blocks=44441,instructions=210404,units_planned=64)and after['source_counts']==dict(functions=4470,blocks=44438,instructions=210456,units_planned=64)and after['expected_native_sha256']is None")
    edit("len(plan['operations'])==61,'all original58 plus exact3 whole source edits'","len(plan['operations'])==63,'all original58 plus exact5 full source edits'")
    edit("for n in('entry','supervisor','machine','gate'):\n  need(pydefs(pairs[n][0])==pydefs(pairs[n][1]),'all full original algorithms '+n)",'''# Reconstruct each complete aggregate/provider parent from the actual endpoint.
 relation=parse(raw['tools/current_runtime/current110_souget_fixed8/SOUGET_COMPLETE_FUNCTION_INVERSE.json'])
 obody,nbody=(relation[k]['whole_utf8'].encode()for k in('before','after'))
 need(pin(obody)=={'bytes':813,'sha256':'a8edf70b7ac20e2aff3d29f13c7a39859df14a2a640863ee302afc8feda1e1c4'}and pin(nbody)=={'bytes':3148,'sha256':'105cfe28855064e4aa5bcb9b93ef0067901f9a5cf338831822612dff1064d8a1'},'exact modeled so_uget replacement')
 so_relations=[]
 for step,n in zip(plan['operations'][61:],('source82/tools/current_runtime/source/runtime.hepta','source82/tools/current_runtime/source/units/scan3920v1_00.hepta')):
  value=(pp/n).read_bytes();at=step['offset'];need(step['path']==n and pin(value)==step['after']==after['files'][n]and value[at:at+len(nbody)]==nbody,'whole so_uget source endpoint')
  original=value[:at]+obody+value[at+len(nbody):]
  need(pin(original)==step['before']==before['files'][n]and original[:at]+nbody+original[at+len(obody):]==value,'entire original aggregate/provider restored')
  a,b=hia(original),hia(value);need(set(a)==set(b)and[name for name in a if a[name]!=b[name]]==[b'so_uget'],'all other complete HIA bodies unchanged')
  if n.endswith('/runtime.hepta'):need(len(a)==4470,'entire4470 aggregate')
  so_relations.append(dict(path=n,before=pin(original),after=pin(value),whole_reverse_and_forward=True))
 for n in('entry','supervisor','machine','gate'):
  candidate=pairs[n][1]
  if n in('machine','gate'):candidate=candidate.replace(b'44438',b'44441').replace(b'210456',b'210404')
  need(pydefs(pairs[n][0])==pydefs(candidate),'all full original algorithms with only exact derived count literals '+n)''')
    edit('changed3=changed,unchanged107=107','changed5=changed,unchanged105=105,so_uget_complete_source_relations=so_relations')
    raw=text.encode();ast.parse(raw.replace(b'__EXPECTED__',b'{}').replace(b'__ORIGINAL__',b'{}').replace(b'__INVERSE__',b'{}').replace(b'__PATHS__',b'{}'))
    rev=raw
    for step in reversed(steps):
        at=step['offset'];a=step['before_utf8'].encode();b=step['after_utf8'].encode();need(pin(rev)==step['after']and rev[at:at+len(b)]==b,'whole reverse preflight chain');rev=rev[:at]+a+rev[at+len(b):]
    need(rev==before,'whole original preflight restored')
    for name,b in [('CHECK_FORMAL_SOUGET.template.py',raw),('COMPLETE_PREFLIGHT_TEMPLATE_DERIVATION.json',enc(dict(before=dict(pin(before),whole_utf8=before.decode()),after=dict(pin(raw),whole_utf8=raw.decode()),steps=steps)))]:
        with (ROOT/name).open('xb')as f:f.write(b)
    print(json.dumps(dict(template=pin(raw),steps=len(steps)),sort_keys=True))
if __name__=='__main__':main()
