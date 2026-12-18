import ast,hashlib,json
from pathlib import Path
root=Path(__file__).resolve().parent
before=(root/'timing-v1.py').read_bytes()
assert len(before)==8304 and hashlib.sha256(before).hexdigest()=='a44bfa1b57bcd8a2389bf26f4b46f626e8023178077fd51ec3d6b4f4d5f658b4'
source=before.decode(); edits=[]
start=source.index('    profiler.create_stats()\n')
end=source.index('    if not failed:\n',start)
old=source[start:end]
new='''    def code_record(code):
        if isinstance(code,str):return dict(kind='builtin',description=code)
        return dict(kind='python',filename=code.co_filename,first_line=code.co_firstlineno,
            function=code.co_name,qualified_name=code.co_qualname,actual_code_object_identity=id(code),
            bytecode_sha256=hashlib.sha256(code.co_code).hexdigest())
    entries=[]
    for index,entry in enumerate(profiler.getstats()):
        entries.append(dict(index=index,code=code_record(entry.code),callcount=entry.callcount,
            reccallcount=entry.reccallcount,totaltime=entry.totaltime,inlinetime=entry.inlinetime,
            calls=None if entry.calls is None else [dict(code=code_record(call.code),
                callcount=call.callcount,reccallcount=call.reccallcount,
                totaltime=call.totaltime,inlinetime=call.inlinetime) for call in entry.calls]))
    result['complete_call_timing_report']=save(out/'all-call-timings.json',
        dict(schema=PROGRAM+'.complete-cprofile-raw-entries',entries=entries,entry_count=len(entries),
             repeated_filename_and_line_code_objects_preserved=True,diagnostic_only=True,
             original_reader_result_not_replaced_by_profile=True))
    result['largest_cumulative_calls']=sorted(entries,key=lambda r:r['totaltime'],reverse=True)[:40]
    result['complete_addaudithook_builtin_entries']=[r for r in entries
        if r['code']['kind']=='builtin' and 'addaudithook' in r['code']['description']]
'''
for a,b in [("PROGRAM='heptatorch.noalias3485.unchanged-single-bind-timing.v1'","PROGRAM='heptatorch.noalias3485.unchanged-single-bind-timing.v2'"),(old,new)]:
    assert source.count(a)==1
    offset=source.index(a);edits.append(dict(offset=offset,before=a,after=b));source=source[:offset]+b+source[offset+len(a):]
after=source.encode();restore=source
for e in reversed(edits):
    assert restore[e['offset']:e['offset']+len(e['after'])]==e['after']
    restore=restore[:e['offset']]+e['before']+restore[e['offset']+len(e['after']):]
assert restore.encode()==before
compile(after,str(root/'timing-v2.py'),'exec')
left=ast.parse(before);right=ast.parse(after)
left_body={n.name:ast.dump(n,include_attributes=False) for n in left.body if isinstance(n,ast.FunctionDef)}
right_body={n.name:ast.dump(n,include_attributes=False) for n in right.body if isinstance(n,ast.FunctionDef)}
assert set(left_body)==set(right_body) and [k for k in left_body if left_body[k]!=right_body[k]]==['main']
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
proof=dict(schema='heptatorch.noalias3485.timing-program-complete-inverse.v1',original=pin(before),derived=pin(after),edits=edits,whole_inverse=True,unchanged_original_binder=True,unchanged_bind_call=True,original_program_v1_execution_started=False,all_raw_cprofile_code_objects_preserved=True,source_gate_or_native_executed=False)
with (root/'timing-v2.py').open('xb') as f:f.write(after)
with (root/'timing-v2-inverse.json').open('x') as f:json.dump(proof,f,sort_keys=True,indent=2);f.write('\n')
print(json.dumps(dict(status='PASS_TIMING_SOURCE_INVERSE_ONLY',program=pin(after),inverse=pin((root/'timing-v2-inverse.json').read_bytes())),sort_keys=True))
