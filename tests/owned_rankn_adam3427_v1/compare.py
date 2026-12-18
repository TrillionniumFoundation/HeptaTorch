#!/usr/bin/env python3
"""Compare real rankn HIA optimizer trajectories with one completed fixed Torch process."""
import argparse,hashlib,importlib.util,json,math,os,signal,struct,traceback
from pathlib import Path
Q=lambda words:struct.pack('<'+'Q'*len(words),*words)
SOURCE={'bytes':11246732,'sha256':'c83684ffa80add4aeaa894b2fb1615324305bbc9c6daaf8206a6a7af9b7db0eb'}
NATIVE={'bytes':12660736,'sha256':'3d4e735a463a852a3d358c431de0e3337c1bf6befaf0621670d759e8681a6944'}
SOURCE_INDEX={'bytes':484,'sha256':'59fb4e7c37ae3354b87ea2967056c8b0414cca34bd76ba7475cc4a6cada5fdee'}
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def need(value,message):
    if not value:raise ValueError(message)
def val(bits):return struct.unpack('<f',struct.pack('<I',bits))[0]
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for n in ('binary','source','paired-report','protocol','reference','reference-source','output'):
        ap.add_argument('--'+n,type=Path,required=True)
    a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    client=a.protocol.parent.parent/'owned_sessions/client.py'
    original_path=a.reference/'actual-provenance/report.json'
    reference_path=a.reference/'actual-provenance/amsgrad-report.json'
    controller_path=a.reference/'report.json'
    index_path=a.reference_source/'source-index.json'
    cases_path=a.reference_source/'cases.json'
    paths=[Path(__file__).resolve(),a.binary,a.source,a.paired_report,a.protocol,client,original_path,reference_path,controller_path,index_path,cases_path]
    inputs={str(p.resolve()):pin(p.read_bytes()) for p in paths}
    need(pin(a.binary.read_bytes())==NATIVE and pin(a.source.read_bytes())==SOURCE,'exact paired candidate and HIA')
    need(pin(a.protocol.read_bytes())['sha256']=='5b99b0e508c2093fe830e509fffbb46b709f65e85b669ab6d79a32d425aa95ac'
         and pin(client.read_bytes())['sha256']=='dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b','complete original independent transport')
    paired=json.loads(a.paired_report.read_bytes())
    need(paired['status']=='PASS_COMPLETE_PAIRED_NATIVE_BUILD' and paired['native']==NATIVE and paired['source']==SOURCE
         and paired['complete_products_identical'] and paired['inputs_unchanged'] and paired['native_limits_unchanged'],'complete actual paired native build')
    original=json.loads(original_path.read_bytes());reference=json.loads(reference_path.read_bytes());fixed=json.loads(controller_path.read_bytes())
    index=json.loads(index_path.read_bytes());specs=json.loads(cases_path.read_bytes())
    need(pin(index_path.read_bytes())==SOURCE_INDEX,'exact pre-registered reference implementation')
    for n,want in index['files'].items():
        p=a.reference_source/n;need(pin(p.read_bytes())==want,'whole reference source '+n);inputs[str(p.resolve())]=want
    need(fixed['status']=='PASS_FIXED_TORCH_RANKN_ADAM_TRACES_AND_FULL_CUSTODY' and fixed['entire_before_after_custody_equal']
         and fixed['lock_released_before_native_join'] and fixed['all_inputs_unchanged'],'complete fixed custody before native join')
    need(reference['status']=='OBSERVED_FIXED_TORCH_RANKN_ADAM_TRACES' and reference['cases']==48 and reference['snapshots']==384,'complete declared rankn trajectories')
    need(original['status']=='PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES'
         and reference['actual_process']==original['actual_process']
         and original['actual_process']['pid']==fixed['process']['pid']
         and fixed['process']['exit_code']==0 and fixed['process']['stdout_EOF'] and fixed['process']['stderr_EOF']
         and fixed['process']['stderr_bytes']==0,'same actual original fixed Python, original eleven, and complete terminal')
    need(pin(reference_path.read_bytes())==fixed['actual_amsgrad_report']
         and pin(original_path.read_bytes())==fixed['actual_eleven_report']==reference['original_eleven_report']
         and pin(index_path.read_bytes())==fixed['source_manifest']==reference['source_manifest']
         and pin(cases_path.read_bytes())==reference['case_source'],'whole exact original reports and matrix')
    tolerance=specs['tolerance']
    need(tolerance=={'absolute':1e-6,'relative':1e-5,'nan_equal':True,'signed_zero_exact':True},'unchanged comparison threshold')
    module=importlib.util.spec_from_file_location('rankn_original_wire',a.protocol);W=importlib.util.module_from_spec(module);module.loader.exec_module(W)
    report={'schema':'heptatorch.owned-rankn-adam3427.native-comparison.v1','status':'RUNNING',
       'native':NATIVE,'source':SOURCE,'fixed_reference':pin(reference_path.read_bytes()),'fixed_controller':pin(controller_path.read_bytes()),
       'native_executed':False,'Torch_executed_here':False,'full_pytorch_rewrite_complete':False,'comparison_policy':tolerance,
       'metadata_fields':['shape','strides','numel','requires_grad','version','storage_offset','storage_bytes'],
       'full_rankn_header_words':14,'all_rankn_shape_and_stride_words_retained':True,
       'scalar_step_complete_header_words':16,'is_leaf_observed_here':False,'cases':[],'frames':0,'snapshots':0}
    def save():(a.output/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+'\n')
    def materialize(spec):
        raw=struct.pack('<'+'I'*len(spec['storage_bits']),*spec['storage_bits'])
        geo=Q([0,len(spec['shape']),spec['offset'],len(spec['storage_bits'])]+spec['shape']+spec['strides'])
        return (147,1,1,W.Payload(geo),len(geo),W.Payload(raw,4),len(raw))
    def snapshot(s,tid,scalar=False):
        if scalar:
            query,data=s.run([(13,tid),(10,tid)]);m=W.meta(query)
            need(m['rank']==0 and m['numel']==1 and len(data['payload'])==4,'real scalar step')
            return {'shape':[],'strides':[],'numel':1,'requires_grad':bool(m['requires_grad']),'version':m['version'],
              'storage_offset':m['storage_offset'],'storage_bytes':m['storage_bytes'],'storage_id':m['storage_id'],
              'version_id':m['version_id'],'bits':list(struct.unpack('<I',data['payload'])),
              'native_complete_header':list(struct.unpack('<16Q',query['payload']))}
        query,data=s.run([(202,1,2,tid),(202,1,3,tid)])
        need(len(query['payload'])>=112,'complete rankn header')
        header=list(struct.unpack('<14Q',query['payload'][:112]));rank=header[2];numel=header[3]
        need(header[0]==1 and header[1]==0 and 5<=rank<=64,'actual high-rank F32 metadata')
        need(len(query['payload'])==112+16*rank and len(data['payload'])==4*numel,'complete geometry and logical bytes')
        dims=list(struct.unpack('<'+'Q'*(2*rank),query['payload'][112:]))
        need(header[10]==0 and header[11]==0 and header[12]!=0 and header[13]==64+16*rank,'actual owned leaf/state geometry hold')
        return {'shape':dims[:rank],'strides':dims[rank:],'numel':numel,'requires_grad':bool(header[9]),'version':header[8],
          'storage_offset':header[4],'storage_bytes':4*header[5],'storage_id':header[6],'version_id':header[7],
          'bits':list(struct.unpack('<'+'I'*numel,data['payload'])),'native_complete_header':header}
    def compare(want,got,where,counters,mismatches):
        need(want['dtype']=='torch.float32' and want['device']=='cpu' and want['layout']=='torch.strided','actual Torch tensor domain')
        for key in report['metadata_fields']:
            counters['metadata']+=1
            if want[key]!=got[key]:mismatches.append({'where':where+'.'+key,'reference':want[key],'native':got[key]})
        if len(want['bits'])!=len(got['bits']):
            mismatches.append({'where':where+'.count','reference':len(want['bits']),'native':len(got['bits'])});return
        for i,(wb,gb) in enumerate(zip(want['bits'],got['bits'],strict=True)):
            counters['values']+=1;reason=None;x=val(wb);y=val(gb)
            if wb==gb:counters['bit_exact']+=1
            elif math.isnan(x) and math.isnan(y):counters['NaN_equivalent']+=1
            elif math.isnan(x) or math.isnan(y):reason='NaN category'
            elif math.isinf(x) or math.isinf(y):reason='infinity or infinity sign'
            elif x==0. and y==0.:reason='signed zero'
            else:
                error=abs(y-x);relative=error/abs(x) if x else error
                counters['max_absolute_error']=max(counters['max_absolute_error'],error)
                counters['max_relative_error']=max(counters['max_relative_error'],relative)
                if error<=tolerance['absolute']+tolerance['relative']*abs(x):counters['finite_within_tolerance']+=1
                else:reason='finite tolerance'
            if reason:mismatches.append({'where':where+'.bits['+str(i)+']','reason':reason,'reference_bits':wb,'native_bits':gb})
    rows=[];save()
    for wanted,expected_row in zip(specs['cases'],reference['rows'],strict=True):
        need(wanted==expected_row['spec'] and wanted['name']==expected_row['name'],'complete exact declared case')
        row={'name':wanted['name'],'status':'RUNNING','frames':0,'snapshots':0,'mismatches':[],
          'counters':{'metadata':0,'values':0,'bit_exact':0,'NaN_equivalent':0,'finite_within_tolerance':0,'max_absolute_error':0.,'max_relative_error':0.}}
        report['cases'].append(row);save();s=None
        try:
            s=W.Session(a.binary,directory=a.output/wanted['name'],address_limit=512<<20);report['native_executed']=True
            p=s.run([materialize(wanted['parameter'])])[0]['value'];s.run([(202,1,1,p)])
            options=wanted['options'];cfg=[W.bits(x) for x in (options['lr'],*options['betas'],options['eps'],options['weight_decay'])]+[int(options['amsgrad']),int(options['maximize']),0]
            group=Q([1,0]+[0]*8+[p]);opt=s.run([(71,1 if wanted['algorithm']=='Adam' else 2,W.Payload(Q(cfg)),W.Payload(Q([1])+group))])[0]['value']
            count=4 if options['amsgrad'] else 3;names=('step','exp_avg','exp_avg_sq','max_exp_avg_sq')[:count]
            actual_row={'name':wanted['name'],'spec':wanted,'wire_config_words':cfg,'cycles':[]}
            state_identity=None
            for i,(cycle,expected) in enumerate(zip(wanted['cycles'],expected_row['cycles'],strict=True)):
                action=cycle['action']
                if action=='none':s.run([(73,opt,1)])
                elif action=='zero_grad':s.run([(73,opt,0)])
                elif action=='assign':
                    gradient=s.run([materialize(cycle['gradient'])])[0]['value'];s.run([(92,p,gradient)])
                else:raise ValueError('undeclared action')
                s.run([(72,opt)])
                inventory=s.run([(76,opt,0,0)])[0];iv=struct.unpack('<'+'Q'*(len(inventory['payload'])//8),inventory['payload'])
                fields=[r['value'] for r in s.run([(77,opt,0,0,j) for j in range(1,count+1)])]
                state={}
                if any(fields):
                    need(all(fields) and len(set(fields+[p]))==count+1,'independent complete real state handles')
                    need(iv[1]==(30 if count==4 else 14) and len(iv)==(10 if count==4 else 8),'actual state mask and complete inventory')
                    state={name:snapshot(s,tid,name=='step') for name,tid in zip(names,fields,strict=True)}
                    identity=[(state[n]['storage_id'],state[n]['version_id']) for n in names]
                    need(len({x for x,y in identity})==count and len({y for x,y in identity})==count,'separate state storage/version counters')
                    if state_identity is not None:need(identity==state_identity,'persistent state identity across None and defined gradients')
                    state_identity=identity
                else:need(iv[1]==0 and len(iv)==8,'lazy state remains absent before defined gradient')
                parameter=snapshot(s,p)
                need(all(x['storage_id']!=parameter['storage_id'] and x['version_id']!=parameter['version_id'] for x in state.values()),'parameter does not alias moment storage or version')
                observed_gradient=None;gh=s.run([(91,p)])[0]['value']
                if gh:
                    observed_gradient=snapshot(s,gh);s.run([(202,1,4,gh)])
                actual={'index':i,'action':action,'gradient_is_None':gh==0,'parameter':parameter,'state':state,'observed_gradient':observed_gradient,
                  'native_state_inventory':list(iv)}
                actual_row['cycles'].append(actual)
                need(expected['index']==i and expected['action']==action and expected['gradient_is_None']==(gh==0),'same real gradient participation')
                where=wanted['name']+'['+str(i)+']';compare(expected['parameter'],parameter,where+'.parameter',row['counters'],row['mismatches'])
                if set(expected['state'])!=set(state):row['mismatches'].append({'where':where+'.state_keys','reference':list(expected['state']),'native':list(state)})
                for n in set(expected['state'])&set(state):compare(expected['state'][n],state[n],where+'.'+n,row['counters'],row['mismatches'])
                if gh:compare(expected['observed_gradient'],observed_gradient,where+'.gradient',row['counters'],row['mismatches'])
                row['snapshots']+=1
            s.run([(53,)]);s.finish();row.update(status='PASS' if not row['mismatches'] else 'FAIL_NUMERICAL_OR_METADATA',frames=s.frames,exit_code=s.exit_code,all_responses_before_stdin_EOF=True)
            report['frames']+=s.frames;report['snapshots']+=row['snapshots'];rows.append(actual_row)
        except BaseException:
            row.update(status='FAIL_EXECUTION',error=traceback.format_exc())
            if s is not None and s.poll() is None:
                os.kill(s.pid,signal.SIGKILL)
                try:s.finish(expected=-signal.SIGKILL)
                except BaseException:row['cleanup_error']=traceback.format_exc()
        save()
    raw=(json.dumps({'schema':'heptatorch.owned-rankn-adam3427.native-traces.v1','rows':rows},sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    (a.output/'native-traces.json').write_bytes(raw);report['native_traces']=pin(raw);report['input_files']=inputs
    need(all(pin(Path(p).read_bytes())==want for p,want in inputs.items()),'all complete inputs unchanged')
    report['all_inputs_unchanged']=True
    report['artifact_manifest']={str(p.relative_to(a.output)):pin(p.read_bytes()) for p in sorted(a.output.rglob('*')) if p.is_file() and p.name!='report.json'}
    report['mismatches']=sum(len(c['mismatches']) for c in report['cases']);report['cases_passed']=sum(c['status']=='PASS' for c in report['cases'])
    report['status']='PASS_FIXED_TORCH_RANKN_ADAM_NATIVE_COMPARISON' if report['cases_passed']==48 and report['snapshots']==384 else 'FAIL_FIXED_TORCH_RANKN_ADAM_NATIVE_COMPARISON'
    save();print(json.dumps({k:report[k] for k in ['status','cases_passed','snapshots','frames','mismatches']}),flush=True)
    return int(report['status']!='PASS_FIXED_TORCH_RANKN_ADAM_NATIVE_COMPARISON')
if __name__=='__main__':raise SystemExit(main())
