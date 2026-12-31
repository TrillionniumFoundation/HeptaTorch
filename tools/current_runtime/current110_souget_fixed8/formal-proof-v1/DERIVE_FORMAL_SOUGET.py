"""Compose the fixed so_uget body with the unchanged v10 Owner full-gate factory."""
import ast,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OLD=Path('/workspace/heptatorch-owner-bulk-formal-v3/PREPARE_FORMAL_QUERY_JOURNAL_BULK_IO.py')
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(j):return (json.dumps(j,sort_keys=True,indent=2)+'\n').encode()
def main():
    old=OLD.read_bytes();text=old.decode();steps=[]
    def edit(before,after,count=1):
        nonlocal text
        need(text.count(before)==count,'one exact factory derivation '+repr(before[:100]))
        for _ in range(count):
            at=text.index(before);prior=text.encode();text=text[:at]+after+text[at+len(before):]
            steps.append(dict(offset=len(prior[:at]),before=pin(prior),after=pin(text.encode()),before_utf8=before,after_utf8=after))
    edit("WORK=Path('/tmp/heptatorch-owner-bulk-formal-v3')","WORK=Path('/tmp/heptatorch-souget-formal-v1')")
    edit("out=WORK/'formal-v10'","out=WORK/'formal-combined'")
    edit("baseline=WORK/'baseline'","baseline=Path('/workspace/heptatorch-root-integer-classification-v2/canonical110')")
    oldname='current110_query_journal_bulk_io';newname='current110_souget_fixed8'
    edit(oldname,newname,text.count(oldname))
    edit('current110-query-journal-bulk-io','current110-souget-fixed8',text.count('current110-query-journal-bulk-io'))
    edit("source[ownpath]=owner;source[mp]=current['manifest'];source[bp]=current['builder']",'''so_root=Path('/workspace/heptatorch-souget-fixed8-v1')
 function_relation=(so_root/'COMPLETE_FUNCTION_INVERSE.json').read_bytes();function=json.loads(function_relation)
 prior_body=function['before']['whole_utf8'].encode();new_body=function['after']['whole_utf8'].encode()
 need(pin(prior_body)=={'bytes':813,'sha256':'a8edf70b7ac20e2aff3d29f13c7a39859df14a2a640863ee302afc8feda1e1c4'}
      and pin(new_body)=={'bytes':3148,'sha256':'105cfe28855064e4aa5bcb9b93ef0067901f9a5cf338831822612dff1064d8a1'},'exact previously modeled so_uget bodies')
 rt='source82/tools/current_runtime/source/runtime.hepta';up='source82/tools/current_runtime/source/units/scan3920v1_00.hepta'
 for logical in (rt,up):
  before=source[logical];need(before.count(prior_body)==1,'one exact so_uget definition in source')
  after=before.replace(prior_body,new_body);need(after.replace(new_body,prior_body)==before,'whole so_uget source inverse')
  before_functions,after_functions=funcs(before),funcs(after)
  need(set(before_functions)==set(after_functions)and[n for n in before_functions if before_functions[n]!=after_functions[n]]==[b'so_uget'],'all other whole HIA bodies preserved')
  source[logical]=after
 proven=json.loads((so_root/'COMPLETE110_SOURCE_RELATION.json').read_bytes())
 for logical in (rt,up):
  row=next(x for x in proven['files']if x['logical']==logical);need(pin(source[logical])==row['after'],'complete modeled source endpoint')
 nm=json.loads(current['manifest']);single=json.loads((so_root/'candidate/manifest.json').read_bytes())
 nm['name']='heptatorch-current110-v10-owner-souget-fixed8-v1';nm['runtime']=single['runtime']
 for row in nm['units']:
  if row['name']=='scan3920v1_00':row['sha256']=pin(source[up])['sha256']
 edit('manifest',current['manifest'],enc(nm))
 source[ownpath]=owner;source[mp]=current['manifest'];source[bp]=current['builder']''')
    edit("need(set(changed)=={ownpath,mp,bp},'only exact three physical source members')","need(set(changed)=={ownpath,mp,bp,rt,up},'only exact five physical source members')")
    edit("need(all(summary[k]==v for k,v in p['source_counts'].items()),'all original runtime counts')","need({k:summary[k]for k in p['source_counts']}==dict(functions=4470,blocks=44438,instructions=210456,units_planned=64),'recomputed full aggregate counts')")
    edit("np=copy.deepcopy(p);np['name']='isolated-owner-query-journal-v10-bulk-io-source110';","np=copy.deepcopy(p);np['source_counts']={k:summary[k]for k in p['source_counts']};np['name']='isolated-v10-owner-souget-fixed8-source110';")
    edit("original_runtime=pin(runtime),changed_files=changed,unchanged_files=107,source_relation=pin(relation)","original_runtime=p['files'][rt],candidate_runtime=pin(runtime),changed_files=changed,unchanged_files=105,source_relation=pin(relation),so_uget_complete_function_relation=pin(function_relation)")
    edit("for n in (ownpath,mp,bp):\n  a=(baseline/n).read_bytes();b=source[n]\n  plan['operations'].append(dict(path=n,offset=0,before=pin(a),after=pin(b),old_utf8=a.decode(),new_utf8=b.decode()))",'''for n in (ownpath,mp,bp,rt,up):
  a=(baseline/n).read_bytes();b=source[n]
  at=a.index(prior_body) if n in(rt,up)else 0
  old_piece=prior_body if n in(rt,up)else a;new_piece=new_body if n in(rt,up)else b
  need(a[:at]+new_piece+a[at+len(old_piece):]==b and b[:at]+old_piece+b[at+len(new_piece):]==a,'complete physical source transplant in both directions')
  plan['operations'].append(dict(path=n,offset=at,before=pin(a),after=pin(b),old_utf8=old_piece.decode(),new_utf8=new_piece.decode()))''')
    edit("for n in (ownpath,mp,bp):payload[PREFIX+'/'+n]=source[n]","for n in (ownpath,mp,bp,up):payload[PREFIX+'/'+n]=source[n]\n payload['tools/current_runtime/current110_souget_fixed8/SOUGET_COMPLETE_FUNCTION_INVERSE.json']=function_relation")
    edit("inspector=(baseline/p['stack_inspector']['path']).read_bytes()","inspector=(ROOT/'delivery/package/runtime/current110_query_journal_bulk_io'/p['stack_inspector']['path']).read_bytes()")
    edit("edit('supervisor','assert imported_calls==26562','assert imported_calls==26586')","edit('supervisor','assert imported_calls==26562','assert imported_calls==26586')\n edit('supervisor','44441','44438',2);edit('supervisor','210404','210456',2)")
    edit("ec['external_calls']=26586;assign('machine','EXPECTED_COUNTS',ec)","ec.update(external_calls=26586,blocks=44438,instructions=210456);assign('machine','EXPECTED_COUNTS',ec)\n edit('machine','44441','44438');edit('machine','210404','210456')")
    edit("need(defs(current['machine'])==defs(old['machine']),'all machine calculation functions retained')","need(defs(current['machine'].replace(b'44438',b'44441').replace(b'210456',b'210404'))==defs(old['machine']),'all machine algorithms retained except exact derived source counts')")
    edit("common['counts']['external_calls']=26586;assign('gate','CI_FIXED_COMMON',common)","common['counts'].update(external_calls=26586,blocks=44438,instructions=210456);assign('gate','CI_FIXED_COMMON',common)\n edit('gate','44441','44438');edit('gate','210404','210456')")
    edit("need(defs(current['gate'])==defs(old['gate']),'all complete admission functions unchanged')","need(defs(current['gate'].replace(b'44438',b'44441').replace(b'210456',b'210404'))==defs(old['gate']),'all complete admission algorithms retained except exact derived source counts')")
    edit('unchanged_source_files=107,original_runtime_unchanged=True','unchanged_source_files=105,original_runtime_unchanged=False')
    edit("wf['name']='Isolated Owner journal bulk IO full65 machine64 original3043'","wf['name']='Isolated v10 Owner and fixed-eight so_uget full65 machine64 original3043'")
    edit('query-journal-bulk-io-complete-original3043','souget-fixed8-complete-original3043')
    edit('heptatorch-query-journal-bulk-io','heptatorch-souget-fixed8',text.count('heptatorch-query-journal-bulk-io'))
    edit('Restore isolated110 with all canonical-to-v10-bulk-io whole inverses','Restore isolated110 with v10 Owner and complete so_uget inverses')
    raw=text.encode();ast.parse(raw);compile(raw,'PREPARE_FORMAL_SOUGET.py','exec')
    reverse=raw
    for step in reversed(steps):
        o=step['offset'];a=step['before_utf8'].encode();b=step['after_utf8'].encode();need(pin(reverse)==step['after']and reverse[o:o+len(b)]==b,'complete factory reverse source')
        reverse=reverse[:o]+a+reverse[o+len(b):];need(pin(reverse)==step['before'],'whole reverse factory digest')
    need(reverse==old,'whole original factory restored')
    for name,b in [('PREPARE_FORMAL_SOUGET_V3.py',raw),('COMPLETE_FACTORY_DERIVATION_V3.json',enc(dict(before=dict(pin(old),whole_utf8=old.decode()),after=dict(pin(raw),whole_utf8=raw.decode()),steps=steps)))]:
        p=ROOT/name
        with p.open('xb')as f:f.write(b)
    print(json.dumps(dict(status='PREPARED_COMPLETE_FACTORY_DERIVATION',factory=pin(raw),steps=len(steps)),sort_keys=True))
if __name__=='__main__':main()
