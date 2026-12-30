#!/usr/bin/env python3
"""Full-command differential checks at declared original copy computation cuts."""
import ast
import copy
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import struct
from types import SimpleNamespace
from enum import Enum

HERE = Path(__file__).resolve().parent
ORIGINAL_MODEL = Path("/workspace/scratch/d5c0a953b5f8/r54-smallint-classify-v1/hia_model.py")
REPO = Path("/workspace/scratch/d5c0a953b5f8/r54-smallint-classify-v1/original-repo")
BASE = Path("/tmp/heptatorch-numeric-copy-entry-v1/candidate")
MASK = (1 << 64) - 1

def enc(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()

def pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}

def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value);return value

M=module(ORIGINAL_MODEL,"versioned_copy_cut_vm")
BEFORE=(HERE/"rankn_to_copy_command.before.hepta").read_text()
AFTER=(HERE/"rankn_to_copy_command.after.hepta").read_text()
CUTS=("cast_public_to_copy_r48_v1","rankn_to_copy_tensor")
class ComputeCut(Exception):
    def __init__(self,name,args):self.name=name;self.values=args

def command(text,version,requires,rank=0,dtype=0,target=0,mode=0,gradmode=0,changes=None,fail_read=None):
    words=[60018,version,1,0x101000003,target,mode,0,0]
    for at,value in (changes or {}).items():words[at]=value
    raw=b"HTORCH03"+struct.pack("<3Q",1,96,0)+struct.pack("<8Q",*words)
    state=bytearray(1024)
    table={0:0,8:4,4080:gradmode,512:rank,544:requires,1088:dtype}
    reads=[];writes=[];exposed=[]
    def observe(kind,at,value):
        reads.append({"kind":kind,"address":at,"value":value})
        if fail_read==len(reads):raise M.Trap("explicit injected external read trap")
        return value
    def getr(buffer,at):
        assert buffer is raw and 0<=at<=len(raw)-8
        return observe("request",at,struct.unpack_from("<Q",buffer,at)[0])
    def getw(buffer,at):
        assert buffer is state and at in table
        return observe("owner",at,table[at])
    def dptr(buffer,node):
        assert buffer is state and node==3
        return observe("dptr",node,512)
    def terror(buffer,code):
        assert buffer is state
        if table[0]==0:table[0]=code;writes.append({"scope":"transaction-working-owner-error-word","value":code})
        return 0
    def lookup(buffer,handle):
        assert buffer is state
        if handle!=0x101000003:terror(buffer,5);return 0
        return 3
    def selected(name):
        def apply(*args):
            assert args[0] is state
            exposed.append({"function":name,"args":list(args[1:])})
            raise ComputeCut(name,list(args[1:]))
        return apply
    def emit(buffer,output,at,result,payload):
        assert buffer is state and result==payload==0
        return at+32
    externals={"getr":getr,"dptr":dptr,
      "r43_local_getw_scan3920v1_23":getw,"rankn_lookup":lookup,
      "terror":terror,"rankn_to_copy_emit_response":emit,
      "cast_public_to_copy_r48_v1":selected("cast_public_to_copy_r48_v1"),
      "rankn_to_copy_tensor":selected("rankn_to_copy_tensor")}
    vm=M.VM({"rankn_to_copy_command":text},externals)
    try:
        value=vm.run("rankn_to_copy_command",[raw,bytearray(128),state,32,32,0])
        outcome={"kind":"return","value":value}
    except ComputeCut as cut:outcome={"kind":"unchanged_original_computation_cut","function":cut.name,"args":cut.values}
    except M.Trap as error:outcome={"kind":"trap","message":str(error)}
    return {"words":words,"outcome":outcome,"status":table[0],"reads":reads,"writes":writes,
            "calls":vm.calls,"helper_cuts":exposed,"instruction_steps":vm.steps}

def strip_gate_calls(row):
    calls=copy.deepcopy(row["calls"])
    positions=[i for i,x in enumerate(calls) if x["function"]=="rankn_lookup"]
    if positions and row["words"][1] in (1,2) and row["words"][3]==0x101000003:
        at=positions[-1]+1
        assert [c["function"] for c in calls[at:at+3]]==["getr","dptr","r43_local_getw_scan3920v1_23"]
        assert [c["args"][-1] for c in calls[at:at+3]]==[40,3,544]
        del calls[at:at+3]
    return calls

def gate_suite(text=AFTER,keep=True):
    records=[]
    for requires in (1,0):
      for source_dtype in (0,4,5,6,7,8,13,14):
       for rank in (0,4,5,64):
        for target in (0,1,2,4,5,6,7,8,9,10,11,12,13,14,15,16,17):
         for mode in (0,1,2,3):
          for gradmode in (0,1):
            prior=command(BEFORE,1,requires,rank,source_dtype,target,mode,gradmode)
            current=command(text,requires+1,requires,rank,source_dtype,target,mode,gradmode)
            assert current["outcome"]==prior["outcome"] and current["status"]==prior["status"]==0
            assert current["writes"]==prior["writes"]==[]
            assert strip_gate_calls(current)==prior["calls"]
            if keep:records.append({"parameters":[requires,source_dtype,rank,target,mode,gradmode],
                 "original_outcome":prior["outcome"], "original_calls":pin(enc(prior["calls"])),
                 "current_original_calls":pin(enc(strip_gate_calls(current))),
                 "complete_original_trace_equal":True, "original_reads":len(prior["reads"]),
                 "current_reads":len(current["reads"]), "owner_writes":current["writes"]})
    refusals=[]
    for version,requires in ((1,1),(2,0),(1,2),(2,2),(1,MASK),(2,MASK)):
      for rank in (0,5,64):
       for target in (0,1,2,4,5,6):
        row=command(text,version,requires,rank,0,target)
        assert row["status"]==7 and row["helper_cuts"]==[]
        assert row["writes"]==[{"scope":"transaction-working-owner-error-word","value":7}]
        refusals.append(row)
    for version in (0,3,MASK):
      for requires in (0,1,MASK):
        row=command(text,version,requires)
        assert row["status"]==7 and len(row["reads"])==1 and not row["helper_cuts"]
        refusals.append(row)
    protocol=[]
    for version,requires in ((1,0),(2,1)):
      for field,bad in ((2,0),(2,2),(2,MASK),(4,3),(4,18),(4,MASK),(5,4),(5,MASK),(6,1),(7,1)):
        row=command(text,version,requires,changes={field:bad})
        prior=command(BEFORE,1,requires,changes={field:bad})
        assert row["status"]==prior["status"]==7 and row["outcome"]==prior["outcome"] and not row["helper_cuts"]
        assert row["calls"]==prior["calls"]
        protocol.append(row)
    actual=command(text,1,1,0,0,0,0,0)
    assert actual["status"]==7 and not actual["helper_cuts"]
    return {"original_computation_trace_pairs":records,"strict_version_refusals":refusals,
            "original_protocol_refusals":protocol,"actual_failing_wire_after_gate":actual}

def source_node(raw,name,parent=None):
    tree=ast.parse(raw)
    nodes=tree.body
    if parent is not None:nodes=next(n for n in nodes if isinstance(n,ast.ClassDef) and n.name==parent).body
    node=next(n for n in nodes if getattr(n,'name',None)==name)
    return node,ast.get_source_segment(raw,node)+'\n'

class TestNativeError(RuntimeError):
    def __init__(self,status):
        self.status=status
        super().__init__('modeled original native error '+str(status))

def client_environment(raw):
    import numbers
    env={'Enum':Enum,'struct':struct,'math':math,'numbers':numbers,'NativeError':TestNativeError}
    used={}
    for name in ('DType','memory_format','_flag','_dtype','_to_suggest_memory_format','_to_invalid_memory_format'):
        node,text=source_node(raw,name)
        exec(compile(ast.fix_missing_locations(ast.Module(body=[node],type_ignores=[])),'<complete original '+name+'>','exec'),env)
        used[name]=pin(text.encode())
    for value in env['DType']:
        if value.name!='bool':env[value.name]=value
    env['bool_dtype']=env['DType'].bool
    env['_FLOAT8_DTYPES']=tuple(v for v in env['DType'] if v.value>=14)
    formats={}
    for name in ('contiguous_format','preserve_format','channels_last','channels_last_3d'):
        value=object.__new__(env['memory_format']);env[name]=value;formats[value]=name
    env['_MEMORY_FORMAT_NAMES']=formats
    node,text=source_node(raw,'to','Tensor')
    exec(compile(ast.fix_missing_locations(ast.Module(body=[node],type_ignores=[])),'<complete Tensor.to>','exec'),env)
    used['Tensor.to']=pin(text.encode())
    return env,used

def client_call(env,dtype,requires,rank,rankn,target,format_name,copy_value=True,throw=None,extra=None):
    trace=[]
    class Gate:
        def __enter__(self):trace.append(['gate_enter']);return self
        def __exit__(self,*exc):trace.append(['gate_exit',None if exc[0] is None else exc[0].__name__])
    class Result:
        def release(self):trace.append(['release_result'])
        def metadata(self):trace.append(['result_metadata']);return metadata
        def _memory_format_copy(self,*args):trace.append(['post_copy',args[0],formats.get(args[1])]);return self
    result=Result();formats=env['_MEMORY_FORMAT_NAMES']
    metadata=SimpleNamespace(dtype=env['DType'](dtype),requires_grad=requires,
                             shape=tuple([1]*rank),strides=tuple([1]*rank))
    class Native:
        def command(self,*args):
            trace.append(['command',*args])
            if throw is not None:raise TestNativeError(throw)
            return {'value':17,'opcode':args[0]}
    class Session:
        _gate=Gate();native=Native()
        def _handle(self,value):trace.append(['handle']);return 0x101000003
        def _wrap(self,row,rankn):trace.append(['wrap',row,rankn]);return result
    class Tensor:
        _session=Session();_rankn=rankn
        def metadata(self):trace.append(['metadata']);return metadata
    env['Tensor']=Tensor
    env['_warn_storage_allocation']=lambda value:trace.append(['warn_allocation',value.value])
    env['_warn_transpose_once']=lambda *args:trace.append(['warning',*args])
    obj=Tensor()
    kwargs={'dtype':env['DType'](target),'copy':copy_value}
    if format_name is not None:kwargs['memory_format']=env[format_name]
    if extra:kwargs.update(extra)
    try:
        value=env['to'](obj,**kwargs)
        outcome={'return':'identity' if value is obj else 'wrapped' if value is result else 'unexpected'}
    except (RuntimeError,TypeError,ValueError) as exc:
        outcome={'exception':type(exc).__name__,'message':str(exc)}
    return {'parameters':[dtype,requires,rank,rankn,target,format_name,copy_value,throw],
            'trace':trace,'outcome':outcome}

def client_suite(raw=None):
    old=(HERE/'_tensor.before.py').read_text();new=raw or (HERE/'_tensor.after.py').read_text()
    before,used_before=client_environment(old);after,used_after=client_environment(new)
    rows=[];commands=0
    for dtype in (0,4,5,6,7,8,9,13,14):
     for req in (False,True):
      for rank,rankn in ((0,False),(4,False),(5,True),(64,True)):
       for target in (0,1,2,4,5,6,7,8,9,10,11,12,13,14,15,16,17):
        for fmt in (None,'preserve_format','contiguous_format','channels_last','channels_last_3d'):
         # These unchanged branches import the real grad-mode module and are outside
         # this public method's isolated fake-session boundary. Their bytes remain exact.
         if req and dtype in (7,8,13) and rank<=4 and fmt in ('channels_last','channels_last_3d'):continue
         a=client_call(before,dtype,req,rank,rankn,target,fmt)
         b=client_call(after,dtype,req,rank,rankn,target,fmt)
         expected=copy.deepcopy(a['trace'])
         for call in expected:
          if call[0]=='command' and call[1]==60018:
            assert call[2]==1;call[2]=2 if req else 1;commands+=1
         assert b['trace']==expected and b['outcome']==a['outcome']
         rows.append({'parameters':b['parameters'],'before_trace':pin(enc(a['trace'])),
                      'after_trace':pin(enc(b['trace'])),'expected_trace':pin(enc(expected)),
                      'outcome':b['outcome'],'one_metadata_read':sum(x[0]=='metadata' for x in b['trace'])==1})
    exceptions=[]
    for dtype in (0,4):
     for req in (False,True):
      for rank in (0,4,5,64):
       for fmt in ('channels_last','channels_last_3d'):
        for status in (1,7,9):
         a=client_call(before,dtype,req,rank,rank>4,4,fmt,throw=status)
         b=client_call(after,dtype,req,rank,rank>4,4,fmt,throw=status)
         expected=copy.deepcopy(a['trace'])
         for call in expected:
          if call[0]=='command' and call[1]==60018:call[2]=2 if req else 1
         assert b['trace']==expected and b['outcome']==a['outcome']
         exceptions.append(b)
    identities=[]
    for dtype in (0,4,5,6,7,8,9,13,14):
     for req in (False,True):
      a=client_call(before,dtype,req,5,True,dtype,None,False)
      b=client_call(after,dtype,req,5,True,dtype,None,False)
      assert a==b and b['outcome']=={'return':'identity'} and not any(x[0]=='command' for x in b['trace'])
      identities.append(b)
    return {'whole_method_before':used_before,'whole_method_after':used_after,
            'ordered_trace_pairs':rows,'versioned_calls':commands,'exception_traces':exceptions,
            'identity_traces':identities,
            'scope':'whole Tensor.to method; fake native/session/warning boundaries; complex inline grad-mode import excluded; no native numerical execution'}

def trap_suite():
    records=[]
    for version,req in ((1,0),(2,1),(1,1),(2,0)):
      normal=command(AFTER,version,req)
      for at in range(1,len(normal['reads'])+1):
        failed=command(AFTER,version,req,fail_read=at)
        assert failed['outcome']['kind']=='trap' and failed['reads']==normal['reads'][:at]
        assert not failed['writes'] and not failed['helper_cuts']
        records.append({'version':version,'requires_grad':req,'trap_read':at,'full_trace':failed})
    # Earlier original read prefixes remain byte-for-byte equal up to the new gate.
    original=command(BEFORE,1,1)
    current=command(AFTER,2,1)
    gate_at=next(i for i,x in enumerate(current['calls']) if x['function']=='rankn_lookup')
    assert current['calls'][:gate_at+1]==original['calls'][:gate_at+1]
    return records

def mutation_suite():
    changes=[
      ('known_only_one','known:bool = bool.or(copy_v1_known,copy_v2_known)','known:bool = bool.and(copy_v1_known,copy_v2_known)',(2,1)),
      ('wrong_new_version','copy_v2:u64 = const() {"value":2}','copy_v2:u64 = const() {"value":3}',(2,1)),
      ('wrong_req_offset','cv_requires_offset:u64 = const() {"value":32}','cv_requires_offset:u64 = const() {"value":24}',(1,1)),
      ('wrong_version_offset','cv_eight:u64 = const() {"value":8}','cv_eight:u64 = const() {"value":16}',(2,1)),
      ('req_selector_sub','cv_required_version:u64 = int.add.wrap(cv_requires,cv_one)','cv_required_version:u64 = int.sub.wrap(cv_requires,cv_one)',(2,1)),
      ('inverted_selector','cv_selected:bool = compare.eq(cv_version,cv_required_version)','cv_selected:bool = compare.ne(cv_version,cv_required_version)',(1,1)),
      ('remove_req_in_selector','cv_required_version:u64 = int.add.wrap(cv_requires,cv_one)','cv_required_version:u64 = int.add.wrap(cv_one,cv_one)',(2,0)),
      ('wrong_refusal_code','error:u64 = const() {"value":7}','error:u64 = const() {"value":9}',(1,1)),
    ]
    result=[]
    for name,a,b,args in changes:
      assert AFTER.count(a)==1;mutant=AFTER.replace(a,b)
      rejected=False;observed=None
      try:
        observed=command(mutant,*args)
        expected=command(AFTER,*args)
        rejected=observed!=expected
      except (AssertionError,KeyError,ValueError) as exc:
        rejected=True;observed={'error':type(exc).__name__,'message':str(exc)}
      assert rejected
      result.append({'name':name,'before_utf8':a,'after_utf8':b,'complete_mutant_utf8':mutant,
                     'complete_mutant':pin(mutant.encode()),'case':list(args),'observed':observed,'rejected':True})
    return result

def main():
    gates=gate_suite();clients=client_suite();traps=trap_suite();mutants=mutation_suite()
    assert len(gates['original_computation_trace_pairs'])==8704 and len(gates['strict_version_refusals'])==117
    report={'schema':'heptatorch.r54.copy-entry.complete-local-checks.v1',
       'status':'PASS_EXPLICIT_LOCAL_SOURCE_CUTS_ONLY','source_before':pin(BEFORE.encode()),'source_after':pin(AFTER.encode()),
       'source_relation':pin((HERE/'COMPLETE110_RELATION.json').read_bytes()),
       'complete_command_controls':gates,'complete_public_to_controls':clients,'complete_read_trap_prefixes':traps,
       'complete_mutants':mutants,
       'boundaries':{'command':'whole command until one of the two preserved copy computation calls; original lookup/read/terror/emit modeled',
                     'owner_rollback':'not executed by this local command model; retained original transaction machinery must pass actual native refusal gate',
                     'public_to':clients['scope']},
       'qualification':{'native':None,'numerical':None,'owner_transaction':None,'source':None,'machine_stack':None}}
    raw=enc(report);(HERE/'COMPLETE_LOCAL_CHECKS.json').write_bytes(raw)
    import zlib
    compressed=zlib.compress(raw,9);(HERE/'COMPLETE_LOCAL_CHECKS.json.zlib').write_bytes(compressed)
    assert zlib.decompress(compressed)==raw
    print(json.dumps({'status':report['status'],'report':pin(raw),'compressed':pin(compressed),
       'command_trace_pairs':len(gates['original_computation_trace_pairs']),'version_refusals':len(gates['strict_version_refusals']),
       'protocol_refusals':len(gates['original_protocol_refusals']),'public_to_pairs':len(clients['ordered_trace_pairs']),
       'public_to_error_traces':len(clients['exception_traces']),'read_traps':len(traps),'mutants':len(mutants)},sort_keys=True))

if __name__=='__main__':main()


