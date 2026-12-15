#!/usr/bin/env python3
"""Twelve wire217 layout lifetimes, separate from the original four-case gate."""
from pathlib import Path
import argparse,hashlib,importlib.util,itertools,json,math,resource,struct,sys,traceback
HERE=Path(__file__).resolve().parent
SOURCE='c068b18d6ac8c921d5b596874ce5d4e85b27cee13084cb6b2655931f76e6ba26'
SOURCE_BYTES=6412437
ELF='97fa28c104a41353418fc58435fcba5f630fc156853e0863568caf54889c1349'
ELF_BYTES=7860224
FIXED4_GATE=(15340,'0dd1aa6efa5abd1902e7b5f673be8e15e91880f7a35aac29955ae71a2ae1420b')
PROJECTION=(3194,'fd20330d2f3145ec0e52a7af27836a248031aeefff86dd5e97d72b84138589d9')
READER_SUPPORT=(2671,'e46af51fec5730f84dc72e23d8fcf71fe38f2188e065c75c35973c87417ad191')
PLAN=(12697,'c2eadb3c079d77a37f6d4e4688349836daf9820d2eccd366c0eab15706619584')
REFERENCE=(420122,'284da2cbc29d2e281c077741d925f9e6156dffdf190fa7b2d85c43d39c3c60eb')
LABELS=['created','leaf','view-created','first-backward','first-gradient-held','repeat-backward','cleared-old-gradient-held','recreate-gradient','recreated-gradient-held','released-view','released-base','released-oldgrad','released-newgrad','released-seed']

def need(ok,message):
    if not ok:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def js(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def exact_module(path,name,pin,inputs=None):
    raw=inputs.read(path,dict(bytes=pin[0],sha256=pin[1])) if inputs else Path(path).read_bytes()
    need(len(raw)==pin[0] and sha(raw)==pin[1],('complete module',str(path)))
    spec=importlib.util.spec_from_file_location(name,path);result=importlib.util.module_from_spec(spec)
    sys.modules[name]=result;exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),result.__dict__)
    return result

def construction(dtype,recipe):
    raw=bytes.fromhex(recipe['storage_hex'])
    need(len(raw)%2==0 and recipe['storage_offset']>=0,'exact typed input bytes')
    return dict(dtype=dtype,shape=list(recipe['shape']),strides=list(recipe['strides']),
                offset=recipe['storage_offset'],storage_elements=len(raw)//2,physical_hex=raw.hex())

def logical_values(dtype,recipe):
    raw=bytes.fromhex(recipe['storage_hex']);values=[]
    for coordinate in itertools.product(*(range(size)for size in recipe['shape'])):
        at=recipe['storage_offset']+sum(i*s for i,s in zip(coordinate,recipe['strides']))
        word=raw[2*at:2*at+2];need(len(word)==2,'whole raw logical input element')
        value=struct.unpack('<e',word)[0] if dtype==5 else struct.unpack('<f',b'\0\0'+word)[0]
        need(math.isfinite(value) and value==int(value),'fixed exact integer seed');values.append(int(value))
    return values

def contribution(recipe):
    base,view=recipe['base'],recipe['view'];result=[0]*math.prod(base['shape'])
    values=logical_values(recipe['dtype'],recipe['seed'])
    coordinates=list(itertools.product(*(range(size)for size in view['shape'])))
    need(len(values)==len(coordinates),'all seed/view elements')
    for point,value in zip(coordinates,values):
        target=view['storage_offset']+sum(i*s for i,s in zip(point,view['strides']))
        need(0<=target<len(result),'independent view-to-leaf address');result[target]+=value
    return result

def compare_case(projection,native,observed,recipe,fields):
    need(observed['status']=='captured' and observed['recipe']==recipe and observed['case_id']==recipe['case_id'],'entire successful official case')
    need([r['label']for r in observed['timeline']]==LABELS and [r['label']for r in native]==LABELS,'all fourteen actual checkpoints')
    differences=[];pairs=[];forward={'TensorImpl':{},'StorageImpl':{}};reverse={'TensorImpl':{},'StorageImpl':{}};snapshots=0
    def equal(path,left,right):
        if not projection.strict_equal(left,right):differences.append(dict(path=path,native=left,reference=right))
    def bind(kind,key,value,label,role):
        if key in forward[kind]:equal([label,role,kind,'stable'],forward[kind][key],value)
        else:forward[kind][key]=value
        if value in reverse[kind]:
            old=reverse[kind][value]
            equal([label,role,kind,'injective'],list(old)if isinstance(old,tuple)else old,list(key)if isinstance(key,tuple)else key)
        else:reverse[kind][value]=key
    for actual,reference in zip(native,observed['timeline']):
        label=actual['label'];equal([label,'roles'],sorted(actual['snapshots']),sorted(reference['snapshots']))
        for role in sorted(set(actual['snapshots'])&set(reference['snapshots'])):
            left,right=actual['snapshots'][role],reference['snapshots'][role]
            need(set(left)==set(right)==set(fields) and len(left)==17,'all original17 fields')
            for field in fields:equal([label,role,field],left[field],right[field])
            ident=actual['native_identities'][role];original=reference['tensor_identities'][role]
            bind('TensorImpl',tuple(ident['descriptor_identity']),original['tensor_impl'],label,role)
            bind('StorageImpl',ident['storage'],original['storage_impl'],label,role)
            pairs.append(dict(label=label,role=role,native=ident,reference=original));snapshots+=1
        equal([label,'relations'],actual['relations'],projection.canonical_relations(reference['relations']))
        target=reference['leaf_binding']
        equal([label,'leaf_present'],actual['leaf_binding']['leaf_present'],target['leaf_present'])
        equal([label,'gradient_is_none'],actual['leaf_binding']['gradient_is_none'],target['gradient_is_none'])
        equal([label,'same_tensor_roles'],actual['leaf_binding']['same_tensor_roles'],target['same_tensor_impl_roles'])
        equal([label,'view_edge'],actual['view_edge'],reference['view_edge'])
    equal(['observed_final_weak_liveness'],{name:False for name in observed['final_weak_liveness']},observed['final_weak_liveness'])
    need(snapshots==47 and observed['checkpoints']==14 and observed['snapshots']==47 and observed['fields']==799,'complete per-case reference denominator')
    return dict(status='PASS_STRICT_REFERENCE17'if not differences else'FAIL_STRICT_REFERENCE17',differences=differences,
        checkpoints=14,snapshots=snapshots,fields=17*snapshots,complete_identity_pairs=pairs,
        reference_call_returns=observed['call_returns'],
        reference_weak_liveness=[dict(label=r['label'],values=r['weak_liveness'])for r in observed['timeline']],
        reference_final_weak_liveness=observed['final_weak_liveness'],
        reference_python_alias_roles=[dict(label=r['label'],same_python_roles=r['leaf_binding']['same_python_roles'])for r in observed['timeline']],
        native_identity_not_claimed_as_Python_wrapper_identity=True,detach_clone_branch='NOT_INSTRUMENTED',
        Version_and_stride_policy='DIRECT_ACTUAL_EQUALITY_NO_NORMALIZATION')

def case_type(gate,projection):
    class BoundaryCase(gate.Check):
        def __init__(self,native,arena,audit,wire,observer,binary,out,recipe,reference,fields):
            super().__init__(native,arena,audit,wire,observer,binary,out,recipe['dtype'],'fixed12')
            self.recipe=recipe;self.reference=reference;self.fields=fields
            self.public_roles=set();self.timeline=[];self.known_identities={}

        def record(self,label):
            physical=gate.Check.observe(self,label)
            roles={name:physical[name]for name in self.public_roles}
            if self.grad_binding is not None:roles['bound_grad']=physical[self.grad_binding]
            images={name:projection.snapshot(row)for name,row in roles.items()}
            need(all(set(row)==set(self.fields) and len(row)==17 for row in images.values()),'complete actual17 fields')
            identities={name:dict(descriptor_identity=[row['node'],row['incarnation']],token=row['token'],
                storage=row['storage'],version_handle=row['version_handle'],geometry_hold=row['geometry_hold'])
                for name,row in roles.items()}
            for name,row in physical.items():self.known_identities[name]=(row['node'],row['incarnation'])
            active={(row['node'],row['incarnation'])for row in physical.values()}
            bound=None if self.grad_binding is None else physical[self.grad_binding]
            names=[] if bound is None else sorted(name for name,row in roles.items()
                if projection.tensor_key(row)==projection.tensor_key(bound))
            base=roles.get('base');view=roles.get('view')
            matches=base is not None and view is not None and (view['descriptor'][80],view['descriptor'][81])==projection.tensor_key(base)
            last=self.snapshots[-1]
            result=dict(label=label,frame=last['frame'],snapshots=images,relations=projection.relations(roles),
                native_identities=identities,leaf_binding=dict(leaf_present=base is not None,
                    gradient_is_none=bound is None,same_tensor_roles=names),
                view_edge=dict(view_present=view is not None,has_base=view is not None and bool(view['descriptor'][83]),
                    base_is_leaf=matches,base_impl_is_leaf=matches),
                actual_descriptor_liveness={name:identity in active for name,identity in self.known_identities.items()},
                owner_sha256=last['owner_sha256'],owner_length=last['owner_length'],
                complete_eight_table_audit=last['audit'])
            self.timeline.append(result)
            return physical

        def setup(self):
            initial=self.run.owner('initial-native-owner',True)
            need(initial['pointer']==initial['length']==0 and initial['bytes']==b'','fresh unmaterialized native Owner')
            base,seed=self.recipe['base'],self.recipe['seed']
            b,s=self.call('create-base-and-seed',[self.run.create(construction(self.dtype,base)),self.run.create(construction(self.dtype,seed))])
            self.add('base',b['value'],logical_values(self.dtype,base),shape=base['shape'],strides=base['strides'])
            self.add('seed',s['value'],logical_values(self.dtype,seed),shape=seed['shape'],strides=seed['strides'])
            self.public_roles.update(('base','seed'));self.record('created')
            enabled,=self.call('enable-real-leaf202',[(202,1,1,b['value'],0,0,0,0)])
            need(enabled['value']==b['value'] and not enabled['payload'],'same actual enabled leaf')
            self.expected['base']['kind']='base';self.record('leaf')
            view=self.recipe['view']
            geometry=self.native.geometry(dict(dtype=self.dtype,shape=view['shape'],strides=view['strides'],
                offset=view['storage_offset'],storage_elements=len(bytes.fromhex(base['storage_hex']))//2))
            result,=self.call('create-view211',[(211,1,1,b['value'],self.wire.Payload(geometry),len(geometry),0,0)])
            self.add('view',result['value'],[0]*math.prod(view['shape']),shape=view['shape'],strides=view['strides'],kind='view')
            self.public_roles.add('view');self.record('view-created')

        def backward_boundary(self,label,gradient):
            answer,=self.call(label,[(217,1,1,self.handles['view'],self.handles['seed'],0,0,0)])
            need(answer['value']==1 and not answer['payload'],'actual automatic backward acknowledgment')
            memory=self.observer.Memory(self.run.owner(label+'-binding',True)['bytes'])
            leaf=memory.node(self.nodes['base']);node=memory.node(leaf[48]);values=contribution(self.recipe)
            if gradient not in self.nodes:
                self.nodes[gradient]=leaf[48];self.handles[gradient]=node[24]
                strides=self.recipe['base']['strides'] if self.recipe['view_kind']=='nonempty' else [4,4,2,2,1]
                self.expected[gradient]=dict(values=values,shape=list(self.recipe['base']['shape']),
                    strides=list(strides),version=1,kind='noAD',public=False)
            else:
                need(leaf[48]==self.nodes[gradient] and leaf[49]==node[40],'same full gradient UID on repeat')
                expected=self.expected[gradient];expected['values']=[a+b for a,b in zip(expected['values'],values)];expected['version']+=1
            self.grad_binding=gradient;self.record(label)

        def hold_gradient(self,name,label):
            result,=self.call(label,[(217,1,2,self.handles['base'],0,0,0,0)])
            need(result['value'] and not result['payload'],'real leaf.grad public acquire')
            self.handles[name]=result['value'];self.expected[name]['public']=True
            self.public_roles.add(name);return self.record(label)

        def execute(self):
            self.setup();self.backward_boundary('first-backward','oldgrad')
            old=self.hold_gradient('oldgrad','first-gradient-held')['oldgrad']
            self.backward_boundary('repeat-backward','oldgrad')
            cleared,=self.call('clear-gradient217',[(217,1,3,self.handles['base'],0,0,0,0)])
            need(cleared['value']==1 and not cleared['payload'],'real leaf.grad=None acknowledgment')
            self.grad_binding=None;self.record('cleared-old-gradient-held')
            self.backward_boundary('recreate-gradient','newgrad')
            new=self.hold_gradient('newgrad','recreated-gradient-held')['newgrad']
            need((new['node'],new['incarnation'])!=(old['node'],old['incarnation']) and
                new['storage']!=old['storage'] and new['version_handle']!=old['version_handle'],
                'held old gradient and recreated gradient have distinct real Tensor/Storage/Version')
            for name in ('view','base','oldgrad','newgrad','seed'):
                self.drop(name,211 if name in ('view','base') else 147)
                self.public_roles.remove(name)
                if name=='base':self.grad_binding=None
                self.record('released-'+name)
            need(not self.nodes and not self.public_roles,'all roles released with final complete eight-table audit')
            self.run.finish()
            need(len(self.run.frames)==14 and len(self.run.owners)==49 and len(self.snapshots)==14,
                'fixed per-case complete frames/Owners/checkpoints')
            compared=compare_case(projection,self.timeline,self.reference,self.recipe,self.fields)
            return dict(status='PASS_BOUNDARY_NATIVE_AND_REFERENCE' if not compared['differences'] else 'FAIL_BOUNDARY_REFERENCE',
                case_id=self.recipe['case_id'],dtype=self.dtype,layout=self.recipe['layout'],view_kind=self.recipe['view_kind'],
                recipe=self.recipe,frames=len(self.run.frames),owners=len(self.run.owners),snapshots=self.snapshots,
                timeline=self.timeline,comparison=compared,child_exit=self.run.session.exit_code,
                final_all_roles_reclaimed=True,original_four_qualification_replaced=False)
    return BoundaryCase

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--build',type=Path,required=True);parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated bound native gate')
    need(isinstance(ELF,str) and len(ELF)==64 and all(c in '0123456789abcdef'for c in ELF)
         and ELF!='1b57d050cdac42c4269357bafed662062467c5c4c474b88e5dbfc7634c635824'
         and type(ELF_BYTES)is int and 0<ELF_BYTES<=8<<20 and FIXED4_GATE is not None,
         'new exact cold ELF and fixed4 source must be frozen before execution')
    resource.setrlimit(resource.RLIMIT_AS,(1536<<20,1536<<20))
    resource.setrlimit(resource.RLIMIT_CPU,(900,900));resource.setrlimit(resource.RLIMIT_FSIZE,(64<<20,64<<20))
    reader=exact_module(HERE/'reader_support.py','boundary12_original_read_support',READER_SUPPORT)
    inputs=reader.Inputs();package=HERE.parent.resolve(strict=True);build=args.build.resolve(strict=True)
    binary=build/'heptatorch';output=args.output.resolve()
    need(not output.exists() and not output.is_symlink() and output.parent.resolve(strict=True)==output.parent
         and not output.is_relative_to(package) and not output.is_relative_to(build),'fresh separate canonical output')
    source_names={p for p in package.rglob('*')if p.is_file() and p.suffix in ('.py','.json','.jsonl') and '__pycache__'not in p.parts}
    for path in sorted(source_names):inputs.read(path)
    report=inputs.json(build/'build.json')
    source=inputs.read(build/'runtime.hepta',dict(bytes=SOURCE_BYTES,sha256=SOURCE))
    inputs.read(binary,dict(bytes=ELF_BYTES,sha256=ELF))
    need(report['status']=='PASS_NATIVE_BUILD_ONLY' and report['source_sha256']==SOURCE
         and report['native_sha256']==ELF and report['native_bytes']==ELF_BYTES
         and report['functions']==2044 and not report['objects_reused'] and report['all_inputs_unchanged'],
         'same complete new own-cold source and ELF')
    gate=exact_module(package/'fixed4/qualify.py','boundary12_exact_finite_gate',FIXED4_GATE,inputs)
    need(gate.SOURCE==SOURCE and gate.ELF==ELF and gate.ELF_BYTES==ELF_BYTES,'both independent gates bind the same new candidate')
    projection=exact_module(HERE/'projection.py','boundary12_unchanged_projection',PROJECTION,inputs)
    plan=inputs.json(HERE/'fixed-layout-boundary-plan.json',dict(bytes=PLAN[0],sha256=PLAN[1]))
    raw_reference=inputs.read(HERE/'actual-reference12.jsonl',dict(bytes=REFERENCE[0],sha256=REFERENCE[1]))
    reference=[json.loads(line)for line in raw_reference.splitlines()]
    specs=plan['cases'];fields=plan['snapshot_fields']
    need(len(specs)==len(reference)==plan['declared_cases']==12 and len(set(fields))==17,'full original12 and original17 fields')
    expected=[(dtype,layout,view)for dtype in (5,6)for layout in ('canonical','zero-singleton','positive-singleton')for view in ('nonempty','empty')]
    need([(r['dtype'],r['layout'],r['view_kind'])for r in specs]==expected and [r['case_id']for r in specs]==list(range(12)),'whole ordered fixed12 plan')
    for i,(recipe,observed)in enumerate(zip(specs,reference)):
        need(observed['recipe']==recipe and observed['case_id']==i and observed['status']=='captured'
             and observed['detach_clone_branch']=='NOT_INSTRUMENTED','whole actual original reference row')
    native,arena,audit,wire,observer=gate.framework();Case=case_type(gate,projection)
    output.mkdir(exist_ok=False);cases=[]
    try:
        for recipe,observed in zip(specs,reference):
            folder=output/('case-'+format(recipe['case_id'],'02d'))
            check=Case(native,arena,audit,wire,observer,binary,folder,recipe,observed,fields)
            try:result=check.execute()
            except BaseException:
                check.run.save()
                with (folder/'failure.json').open('xb')as stream:
                    stream.write(js(dict(traceback=traceback.format_exc(),snapshots=check.snapshots,
                        timeline=check.timeline,recipe=recipe,source_sha256=SOURCE,native_sha256=ELF)))
                check.run.failure();raise
            with (folder/'case-report.json').open('xb')as stream:stream.write(js(result))
            cases.append(result)
            print(json.dumps({key:result[key]for key in ('status','case_id','dtype','layout','view_kind','frames','owners','child_exit')},sort_keys=True),flush=True)
        counts=dict(cases=len(cases),frames=sum(r['frames']for r in cases),owners=sum(r['owners']for r in cases),
            checkpoints=sum(len(r['timeline'])for r in cases),snapshots=sum(r['comparison']['snapshots']for r in cases),
            fields=sum(r['comparison']['fields']for r in cases))
        need(counts==dict(cases=12,frames=168,owners=588,checkpoints=168,snapshots=564,fields=9588),'separate full12 actual denominators')
        need(source_names=={p for p in package.rglob('*')if p.is_file() and p.suffix in ('.py','.json','.jsonl') and '__pycache__'not in p.parts},'complete source population unchanged')
        ledger=inputs.recheck();differences=sum(len(r['comparison']['differences'])for r in cases)
        final=dict(schema='heptatorch.typed-autograd217.layout-boundary-native.v1',
            status='PASS_BOUNDARY12_NATIVE_AND_REFERENCE'if not differences else'FAIL_BOUNDARY12_REFERENCE',
            counts=counts,differences=differences,source_sha256=SOURCE,native_sha256=ELF,native_bytes=ELF_BYTES,
            cases=cases,original17_fields=fields,reference_jsonl=dict(bytes=REFERENCE[0],sha256=REFERENCE[1]),
            original_four_qualification_replaced=False,Torch_executed=False,H_executed=False,general_DAG_qualified=False,
            source_inputs={str(p.relative_to(package)):{key:ledger[str(p.resolve())][key]for key in ('bytes','sha256')}for p in sorted(source_names)},
            all_complete_inputs_rechecked=True,original_all8table_audit_retained=True)
        reader.dump(output/'input-ledger.json',ledger);reader.dump(output/'report.json',final)
        print(json.dumps(dict(status=final['status'],counts=counts,differences=differences),sort_keys=True),flush=True)
        return 0 if not differences else 1
    except BaseException as error:
        failure=dict(status='FAIL_BOUNDARY12_NATIVE',completed_cases=len(cases),error_type=type(error).__name__,
            error=str(error),traceback=traceback.format_exc(),source_sha256=SOURCE,native_sha256=ELF,
            partial_evidence_preserved=True,automatic_retry=False)
        try:inputs.recheck();failure['inputs_rechecked']=True
        except BaseException as recheck:failure['input_recheck_error']=dict(type=type(recheck).__name__,message=str(recheck))
        reader.dump(output/'failure.json',failure);raise

if __name__=='__main__':
    raise SystemExit(main())
