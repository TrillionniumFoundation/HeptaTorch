#!/usr/bin/env python3
"""New public HIA 220/229 observations against retained actual Torch results."""
import argparse,gc,gzip,hashlib,importlib.util,json,os,re,resource,signal,struct,time,traceback,zlib
from pathlib import Path
ROOT=Path("/workspace/library-files/heptatorch-execution-cp175/empty-fixtures")
MAX_STEPS=20000000
def need(ok,message):
    if not ok:raise AssertionError(message)
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def enc(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def source(raw,expected_count):
    result={m[1].decode():m[0].decode() for m in re.finditer(rb'^fn (\w+)\([^\n]*\) -> [\s\S]*?^end\n',raw,re.M)}
    need(len(result)==expected_count,'exact complete source definition population')
    return result
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument('--case',type=int,choices=range(6),required=True)
    ap.add_argument('--output',type=Path,required=True)
    a=ap.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
    os.nice(max(0,19-os.nice(0)))
    signal.signal(signal.SIGALRM,lambda *_:(_ for _ in ()).throw(TimeoutError('original120 second worker wall')))
    signal.alarm(120);began=time.monotonic();cpu=time.process_time()
    a.output.mkdir(parents=True,exist_ok=False)
    report={'schema':'heptatorch.empty-leaf-gradient-layout.new-public-observation.v3','case':a.case,'status':'RUNNING',
      'native_executed':False,'Torch_reexecuted':False,'Owner_transaction_host_executed':False,
      'aggregate_cgroup_qualified':False,'full_SOURCE_admission':None,'Core_grant':False,
      'old_lost_execution_identity_inherited':False,
      'resource_plan':{'CPU_seconds':90,'alarm_seconds':120,'AS_bytes':2147483648,'nice':19,'VM_steps':MAX_STEPS},
      'files':[],'frames':[],'snapshots':{},'comparisons':[],'baseline_mismatches':[]}
    watched={};called={'original':set(),'candidate':set()}
    def fixed(path,expected=None):
        raw=path.read_bytes();observed=pin(raw)
        if expected is not None:need(observed==expected,'fixed whole input '+str(path))
        watched[str(path)]={'pin':observed,'stat':list((lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns))(path.stat()))}
        return raw
    def emit(name,raw,pack=True):
        data=gzip.compress(raw,compresslevel=6,mtime=0) if pack else raw
        if pack:need(gzip.decompress(data)==raw,'whole compressed output')
        target=a.output/name;target.parent.mkdir(parents=True,exist_ok=True)
        with target.open('xb') as stream:stream.write(data)
        need(target.read_bytes()==data,'complete output readback')
        row={'path':name,**pin(data)}
        if pack:row['decoded']=pin(raw)
        report['files'].append(row)
        return row
    def trace(m,kind,label,result,error=None):
        called[kind].update(m.calls)
        value={'label':label,'result':result,'exception':error,'steps':m.steps,'calls':dict(m.calls),
          'blocks':[[f,b,n] for (f,b),n in sorted(m.blocks.items())],'returns':m.returns,'stores':m.stores}
        return emit(label+'.trace.json.gz',enc(value))
    def frame(texts,kind,initial,request,label):
        owner=bytearray(initial);wire=bytearray(request);reply=bytearray(256);scratch=bytearray(5056)
        before=[bytes(x) for x in (owner,wire,reply,scratch)]
        m=VM.VM(texts,maximum_steps=MAX_STEPS);result=None;error=None
        try:result=m.run('entry',[wire,reply,owner,scratch])
        except Exception as e:error={'type':type(e).__name__,'message':str(e),'hia_stack':getattr(e,'hia_stack',None)}
        after=[bytes(x) for x in (owner,wire,reply,scratch)]
        for role,b,c in zip(('trial-owner','request','reply','scratch'),before,after):
            emit(label+'.'+role+'.before.gz',b);emit(label+'.'+role+'.after.gz',c)
        need(before[1]==after[1] and before[3]==after[3],'request and scratch unchanged')
        tr=trace(m,kind,label,result,error)
        row={'label':label,'result':result,'exception':error,'reply_words':list(struct.unpack_from('<8Q',reply)),
          'status':struct.unpack_from('<8Q',reply)[3],'source_status':struct.unpack_from('<Q',owner)[0],
          'steps':m.steps,'calls':dict(m.calls),'all_before':[pin(x) for x in before],
          'all_after':[pin(x) for x in after],'trace':tr}
        report['frames'].append(row)
        print(json.dumps({'case':a.case,'frame':label,'status':row['status'],'elapsed_seconds':time.monotonic()-began}),flush=True)
        del m;gc.collect()
        return owner,row,after
    def snapshot(owner,label):
        before=bytes(owner);m=VM.VM(candidate,maximum_steps=MAX_STEPS)
        gradient=m.run('gradient_binding',[owner,1])
        nodes={'base':1,'view':2,'seed':3}
        if gradient:nodes['gradient']=gradient
        data={'gradient_node':gradient,'tensors':{}}
        for role,node in nodes.items():
            d=m.run('dptr',[owner,node]);rank=m.run('getw',[owner,d])
            count=m.run('getw',[owner,d+8]);dtype=m.run('getw',[owner,d+576])
            need(rank==fixture['rank'] and dtype in (5,6),'expected fixture rank/dtype')
            shape_base=m.run('rankn_shape_base',[owner,node]);stride_base=m.run('rankn_stride_base',[owner,node])
            shape=[m.run('getw',[owner,shape_base+8*i]) for i in range(rank)]
            stride=[m.run('getw',[owner,stride_base+8*i]) for i in range(rank)]
            data['tensors'][role]={'rank':rank,'numel':count,'dtype':{5:'torch.float16',6:'torch.bfloat16'}[dtype],
              'shape':shape,'stride':stride,'version':m.run('tversion',[owner,node])}
        need(before==bytes(owner) and not m.stores,'complete metadata source reads unchanged')
        trace(m,'candidate',label,data);report['snapshots'][label]=data
        del m;gc.collect()
        return data
    def compare(actual,expected,stage,baseline=False):
        mismatch=[]
        for role,tensor in actual['tensors'].items():
            for key,value in tensor.items():
                row={'field':stage+'/'+role+'/'+key,'actual':value,'expected':expected[role][key],'equal':value==expected[role][key]}
                if not baseline:report['comparisons'].append(row)
                if not row['equal']:mismatch.append(row)
        if baseline:report['baseline_mismatches'].extend(mismatch)
        else:need(not mismatch,'actual Torch metadata differs '+str(mismatch))
        return mismatch
    try:
        baseline_raw=fixed(Path("/workspace/scratch/d5c0a953b5f8/heptatorch-local-cp175/original-artifact-18382311829/candidate-preparation/package/source82/tools/current_runtime/source/runtime.hepta"),
          {'bytes':15674964,'sha256':'6e6f5e92532f2b72526d09a9d60b9f11d1323ba1d2bb311ebe482f14aa40defd'})
        candidate_raw=fixed(Path("/workspace/library-files/heptatorch-execution-cp175/precision/final96-on-c9a-complete113-v1/package/source82/tools/current_runtime/source/runtime.hepta"),
          {'bytes':15733074,'sha256':'af72a8f9e8ce33239852cba3a1bc1c41428a5e4c12f1349006a90b51807de129'})
        original=source(baseline_raw,4483);candidate=source(candidate_raw,4524)
        current=baseline_raw
        for name,file,identity in [('te220_tensor','EXPECTED_EMPTY_LEAF.hepta',{"bytes":1970,"sha256":"cbf15ae173b3fa691eb6252be83e09c72362189cef0fd8951af45daf46ea1779"}),('u1524_rankn_where_promoted_dtype','EXPECTED_WHERE.hepta',{"bytes":4975,"sha256":"ab109d24881e438fe74dd0dd01b55fc02b48bc4d4272b4f547a956fc20d442c4"})]:
            before=original[name].encode();after=fixed(ROOT/file,identity)
            need(current.count(before)==1,'one complete original public function')
            current=current.replace(before,after,1)
        relation_raw=fixed(Path('/workspace/scratch/d5c0a953b5f8/heptatorch-local-cp175/root-frozen/tools/current_runtime/core_compaction_v1/dead-parameters/COMPLETE_SOURCE_RELATION.json'),
          {"bytes":1480020,"sha256":"6e18632c0363c3dc01e36912ddee67add10c7e1b27c6d767c3500a7d2cb5bb81"})
        relation=json.loads(relation_raw);changes=relation['functions']
        need(len(changes)==12 and len({r['function'] for r in changes})==12,'exact12 complete dead-parameter bodies')
        need(pin(current)=={k:relation['runtime_before'][k] for k in ('bytes','sha256')},'whole original two-fix aggregate')
        for row in changes:
            before=row['complete_before_utf8'].encode();after=row['complete_after_utf8'].encode()
            need(pin(before)==row['before'] and pin(after)==row['after'] and current.count(before)==1,'complete dead-parameter before and after')
            current=current.replace(before,after,1)
        need(pin(current)=={'bytes':15672403,'sha256':'9d0b0b335f20ba5f73a14cf16938fec50582d5eaa99d5337a7affd85903b2208'},'exact whole9d0b aggregate')
        packed=fixed(Path('/workspace/library-files/heptatorch-execution-cp175/core-pure-scalars-v1/COMPLETE_SOURCE_RELATION.json.zlib'),
          {'bytes':240273,'sha256':'ca56b850890bc324dc7bddab4f49b4c75c4c3f95bbaef7c5cbb1538fba20c7c6'})
        z=zlib.decompressobj();decoded=z.decompress(packed,2312391)+z.flush()
        need(z.eof and not z.unconsumed_tail and not z.unused_data and pin(decoded)=={'bytes':2312390,'sha256':'dc43ae7ed24780b59ba04a0e6692bd811641397bec8e348e4ff1a10d46dc64a6'},'whole fixed scalar proof')
        scalar=json.loads(decoded);need(len(scalar['functions'])==85 and sum(r['removed_operations'] for r in scalar['functions'])==263,'exact85 scalar body population')
        for row in scalar['functions']:
            before=row['complete_before_utf8'].encode();after=row['complete_after_utf8'].encode()
            need(pin(before)==row['before'] and pin(after)==row['after'] and current.count(before)==1,'complete scalar before and after')
            current=current.replace(before,after,1)
        need(pin(current)=={'bytes':15662283,'sha256':'c9a069aa59f8e35ea53b35b52b5584ee9af95ad9125b4c5c5997bfc195c6ef2b'},'exact whole c9a aggregate')
        sgd_raw=fixed(Path('/workspace/library-files/heptatorch-execution-cp175/precision/final96-on-c9a-complete113-v1/evidence/COMPLETE_SOURCE_PROFILE_INVERSES.json'),
          {'bytes':780067,'sha256':'675a6daa70dd9d7bafd49df17c2f2372a09a07dd6aa7feb033ad6db16edee81f'})
        sgd=json.loads(sgd_raw);need(len(sgd['runtime']['edits'])==9 and len(sgd['new41_physically_exported_names'])==41,'complete8 plus41 final SGD relation')
        for i,e in enumerate(sgd['runtime']['edits']):
            before=e['full_before'].encode();after=e['full_after'].encode();offset=e['offset']
            need(type(offset)is int and 0<=offset<=len(current) and current[offset:offset+len(before)]==before,'whole literal SGD offset inverse')
            need((i<8 and e['kind']=='whole_retained_function_replace' and before) or (i==8 and e['kind']=='whole41_helpers_append' and not before and offset==len(current)),'only exact final function edits')
            current=current[:offset]+after+current[offset+len(before):]
        need(current==candidate_raw,'whole composed final aggregate byte equality')
        need(set(original)<=set(candidate) and len(set(candidate)-set(original))==41,'all original functions retained with exact41 additions')
        report['complete_composition']={'original_public_fixes':2,'dead_parameter_functions':12,'total_scalar_functions':85,'total_scalar_operations_removed':263,'final_SGD_replacements':8,'new_functions':41,'whole_aggregate_equal':True}
        del current,decoded,scalar,sgd,sgd_raw,relation_raw,relation,changes
        vm_path=ROOT/'ORIGINAL_SOURCE_VM.py'
        vm_raw=fixed(vm_path,{'bytes':7092,'sha256':'35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c'})
        spec=importlib.util.spec_from_file_location('_original_complete_hia_vm',vm_path)
        VM=importlib.util.module_from_spec(spec);spec.loader.exec_module(VM)
        folder=ROOT/'restored'/('case-%02d'%a.case)
        census=json.loads(fixed(folder/'CENSUS.json'));members={r['path']:r for r in census['members']}
        def member(name,packed=False):
            row=members[name];raw=fixed(folder/'restored'/name,{k:row[k] for k in ('bytes','sha256')})
            return gzip.decompress(raw) if packed else raw
        roots=json.loads(member('result/linked-source/COMPLETE_TWO_ROOT_CLOSURE.json'))
        need(set(roots)=={'round_f16','round_bf16'},'exact two original HIA roots')
        rng=fixed(Path("/workspace/scratch/d5c0a953b5f8/heptatorch-local-cp175/original-artifact-18382311829/candidate-preparation/package/source82/tools/current_runtime/source/units/rng03.hepta"),
          {'bytes':23515,'sha256':'7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865'})
        for n,body in roots.items():
            need(n not in original and rng.count(body.encode())==1 and '"function":' not in body,'original complete linked HIA root')
            original[n]=body;candidate[n]=body
        need(len(original)==4485 and len(candidate)==4526,'exact original and final populations plus original two roots')
        old_report=json.loads(member('result/REPORT.json'));fixture=old_report['fixture_spec']
        reference_raw=fixed(ROOT/'ORIGINAL_TORCH_REFERENCE.json',
          {'bytes':109137,'sha256':'b5346e169f5edaaca603d00225aef6c429a8fbef95f728e9b52e454e61b43afc'})
        reference=json.loads(reference_raw)['cases'][a.case]
        need(reference['index']==a.case and reference['exact_fixture_spec']==fixture,'same actual Torch fixture')
        initial=member('result/public220-CP151.trial-owner.before.gz',True)
        request220=member('result/public220-CP151.request.before.gz',True)
        request229=member('result/public229-zero-stride-candidate.request.before.gz',True)
        need(struct.unpack('<12Q',request220)[4]==220 and struct.unpack('<12Q',request229)[4]==229,'original exact public records')
        report['fixture']=fixture;report['source_before']=pin(baseline_raw);report['source_after']=pin(candidate_raw)
        report['fixed_actual_Torch_reference']=pin(reference_raw)
        initial_snapshot=snapshot(bytearray(initial),'initial')
        need(initial_snapshot['gradient_node']==0,'undefined original gradient')
        compare(initial_snapshot,reference['before_backward'],'before_backward')
        ob,obrow,_=frame(original,'original',initial,request220,'original-backward')
        need(obrow['exception'] is None and obrow['status']==0,'original backward succeeds')
        oldb=snapshot(ob,'original-after-backward')
        compare(oldb,reference['after_backward'],'after_backward',True)
        osgd,osrow,_=frame(original,'original',ob,request229,'original-sgd')
        need(osrow['exception'] is None and osrow['status']==0,'original SGD succeeds')
        olds=snapshot(osgd,'original-after-sgd')
        compare(olds,reference['after_sgd'],'after_sgd',True)
        need([r['field'] for r in report['baseline_mismatches']]==['after_backward/gradient/stride','after_sgd/gradient/stride'],'exact original two stride mismatches')
        nb,nbrow,_=frame(candidate,'candidate',initial,request220,'candidate-backward')
        need(nbrow['exception'] is None and nbrow['status']==0,'new public backward succeeds')
        newb=snapshot(nb,'candidate-after-backward')
        compare(newb,reference['after_backward'],'after_backward')
        repeated,reprow,_=frame(candidate,'candidate',nb,request220,'candidate-repeat-backward')
        need(reprow['exception'] is None and reprow['status']==0,'repeat backward succeeds')
        repeat=snapshot(repeated,'candidate-after-repeat')
        need(repeat['gradient_node']==newb['gradient_node'],'repeat retains gradient identity')
        expected_repeat=json.loads(json.dumps(newb))
        expected_repeat['tensors']['gradient']['version']+=1
        need(repeat==expected_repeat,'repeat only advances gradient version')
        nsgd,nsrow,_=frame(candidate,'candidate',nb,request229,'candidate-sgd')
        need(nsrow['exception'] is None and nsrow['status']==0,'new public SGD succeeds')
        news=snapshot(nsgd,'candidate-after-sgd')
        compare(news,reference['after_sgd'],'after_sgd')
        need(news['gradient_node']==newb['gradient_node'],'SGD retains gradient identity')
        invalid=bytearray(request220)
        struct.pack_into('<Q',invalid,48,18446744073709551615)
        io,irow,ibuffers=frame(original,'original',initial,invalid,'original-invalid-seed')
        no,nrow,nbuffers=frame(candidate,'candidate',initial,invalid,'candidate-invalid-seed')
        need(irow['exception'] is None and nrow['exception'] is None and irow['status']!=0,'real invalid seed refusal')
        need(ibuffers==nbuffers and irow['result']==nrow['result'] and irow['calls']==nrow['calls'],'entire invalid-frame old/new observations equal')
        need(not ({'leaflayout2849_allocate','te_output'} & set(nrow['calls'])),'invalid seed reaches no allocator')
        need(len(report['comparisons'])==66 and all(r['equal'] for r in report['comparisons']),'all66 actual reference comparisons')
        need(all(n in original for n in called['original']) and all(n in candidate for n in called['candidate']),'all executed bodies supplied; no host cuts')
        closure={'original':{n:original[n] for n in sorted(called['original'])},
                 'candidate':{n:candidate[n] for n in sorted(called['candidate'])}}
        emit('COMPLETE_EXECUTED_SOURCE_CLOSURES.json.gz',enc(closure))
        report['complete_source_closures']={k:len(v) for k,v in closure.items()}
        for name,row in watched.items():
            path=Path(name);s=path.stat()
            need(pin(path.read_bytes())==row['pin'] and [s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns]==row['stat'],'every actual input unchanged')
        report['status']='PASS_SEVEN_PUBLIC_FRAMES_ALL66_TORCH_METADATA_AND_EXACT_REFUSAL'
        code=0
    except BaseException as error:
        report['status']='FAIL';report['error']={'type':type(error).__name__,'message':str(error),'traceback':traceback.format_exc()}
        code=1
    finally:
        signal.alarm(0);report['elapsed_seconds']=time.monotonic()-began
        report['cpu_seconds']=time.process_time()-cpu
        report['maximum_rss_KiB']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        report['actual_input_observations']=watched
        report['observed_limits']={'CPU':list(resource.getrlimit(resource.RLIMIT_CPU)),'AS':list(resource.getrlimit(resource.RLIMIT_AS)),'nice':os.nice(0)}
        report['program']=pin(Path(__file__).read_bytes())
        report['observed_resource_within_original_limits']=report['cpu_seconds']<=90 and report['elapsed_seconds']<=120
        if not report['observed_resource_within_original_limits']:
            report['status']='FAIL_OBSERVED_ORIGINAL_RESOURCE_BOUND';code=1
        raw=enc(report);(a.output/'REPORT.json').write_bytes(raw)
        print(json.dumps({'case':a.case,'status':report['status'],'report':pin(raw),'elapsed_seconds':report['elapsed_seconds'],'cpu_seconds':report['cpu_seconds']},sort_keys=True),flush=True)
    return code
if __name__=='__main__':raise SystemExit(main())

