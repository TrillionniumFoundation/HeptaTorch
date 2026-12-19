#!/usr/bin/env python3
"""Derive an independent direct-public fourteen-field consumer from the complete wide8 package."""
import ast,hashlib,json,pathlib,re,shutil
ROOT=pathlib.Path('/run/heptatorch-wide8-full14-v1')
BASIS=pathlib.Path('/run/heptatorch-root-scalar65-recovery-v1/wide8-native-package-v1')
OUT=ROOT/'package-v4'
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def need(v,m):
 if not v:raise ValueError(m)
OUT.mkdir(parents=True,exist_ok=False);basis=OUT/'basis';basis.mkdir()
old={}
for p in sorted(BASIS.rglob('*')):
 if p.is_file():
  rel=p.relative_to(BASIS).as_posix();b=p.read_bytes();old[rel]=b.decode();q=basis/rel;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b);q.chmod(0o644)
need(len(old)==12,'whole twelve-source immutable basis')
lock=json.loads(old['source-lock.json'])
for x in lock['files']:need(pin(old[x['path']].encode())=={k:x[k]for k in ('bytes','sha256')},'complete basis source')
edits={}
def edit(name,before,after):
 text=current[name];need(text.count(before)==1,'unique complete edit '+name);current[name]=text.replace(before,after);edits.setdefault(name,[]).append({'before':before,'after':after})
def function(text,name,cls=None):
 tree=ast.parse(text);body=tree.body
 if cls:body=next(n for n in body if isinstance(n,ast.ClassDef)and n.name==cls).body
 n=next(n for n in body if isinstance(n,ast.FunctionDef)and n.name==name);lines=text.splitlines(keepends=True);return ''.join(lines[n.lineno-1:n.end_lineno])
current={name:old[name] for name in ['native.py','public_wire.py','reader.py','run_native.py','compare_component.py','cases.json','reference.py']}
# The complete numerical observer and frozen plan/reference are unchanged.
wire=current['public_wire.py']
old_fields="FIELDS=('dtype','element_size','shape','strides','numel','storage_bytes','storage_offset',\n        'version','requires_grad','is_leaf','retains_grad','logical_hex')"
edit('public_wire.py',old_fields,old_fields.replace('FIELDS=','BASIS_FIELDS=')+"\nFIELDS=BASIS_FIELDS+('is_view','storage_hex')")
old_packet="    wide=any(c[0] in (71,72,79) for c in commands)\n    need(not wide or len(commands)==1,'one versioned optimizer command')\n    body=(b'HTOPT065' if wide else b'HTORCH03')+Q([len(commands),end+len(data),int(wide)])+records+data\n"
new_packet="""    wide=any(c[0] in (71,72,79) for c in commands)
    inspect=any(c[0]==96 and len(c)>2 and c[2]==2 for c in commands)
    storage=any(c[0]==96 and len(c)>2 and c[2]==3 for c in commands)
    versioned=wide or inspect or storage
    need(not versioned or len(commands)==1,'one complete explicitly versioned public command')
    magic=b'HTOPT065' if wide else b'HTINSP01' if inspect else b'HTSTOR01' if storage else b'HTORCH03'
    body=magic+Q([len(commands),end+len(data),int(versioned)])+records+data
"""
edit('public_wire.py',old_packet,new_packet)
old_tensor=function(current['public_wire.py'],'tensor','Session')
new_tensor=old_tensor.replace("        self.snapshots+=1\n", """        inspected=self.one((96,token,2))
        need(inspected['value']==dtype and len(inspected['payload'])==40,'complete direct version1 inspection response')
        dtype2,width2,generation2,leaf2,is_view=struct.unpack('<5Q',inspected['payload'])
        need((dtype2,width2,generation2,leaf2)==(dtype,width,generation,leaf) and is_view in (0,1),
             'independent new inspection preserves all four original typed fields and exposes actual view flag')
        storage=self.one((96,token,3))
        need(storage['value']==storage_bytes and len(storage['payload'])==storage_bytes,
             'all actual initialized tensor-owned Storage bytes through the versioned public getter')
        self.snapshots+=1
""").replace("            retains_grad=bool(retained),logical_hex=data['payload'].hex())","            retains_grad=bool(retained),logical_hex=data['payload'].hex(),is_view=bool(is_view),storage_hex=storage['payload'].hex())")
edit('public_wire.py',old_tensor,new_tensor)
old_create=function(current['public_wire.py'],'create','Session')
new_create="""    def create(self,description,requires=None):
        shape=description['shape'];values=description['values'];dtype=description.get('dtype',0)
        need(dtype in (0,4) and len(shape)<=4 and math.prod(shape)==len(values),'finite explicit F32/F64 factory profile')
        raw=struct.pack('<'+('f' if dtype==0 else 'd')*len(values),*values)
        flag=int(description.get('requires',False) if requires is None else requires)
        need(flag in (0,1),'original ordinary requires_grad flag')
        # Match the observable factory contract using a real flat no-grad
        # literal, dense geometry alias, identity transpose view and leaf setter.
        cfg=Q([1,0,len(values),0,0,0,160,len(raw)])
        body=b'HTORCH03'+Q([1,160+len(raw),0])+Q([97,dtype,96,0,0,0,0,0])+cfg+raw
        row=self.issue(body,[97])[0];base=row['value']
        need(base>0 and not row['payload'],'real public flat literal base')
        reshaped=view=0
        try:
            stride=1;strides=[]
            for size in reversed(shape):strides.append(stride);stride*=max(1,size)
            strides.reverse();geometry=Q([dtype,len(shape),0,len(values),*shape,*strides])
            aliased=self.one((147,1,6,base,Payload(geometry),len(geometry)))
            reshaped=aliased['value'];need(reshaped>0 and reshaped!=base and not aliased['payload'],'distinct public dense geometry alias')
            viewed=self.one((159,1,1,reshaped,0,0))
            view=viewed['value'];need(view>0 and view not in (base,reshaped) and not viewed['payload'],'real public identity transpose view')
            enabled=self.one((90,view,flag))
            need(enabled['value']==view and not enabled['payload'],'public leaf requires_grad preserves the view handle')
        except BaseException:
            if view:self.one((41,view))
            raise
        finally:
            if reshaped:self.one((41,reshaped))
            self.one((41,base))
        return view"""
edit('public_wire.py',old_create,new_create+'\n')
# Keep all original complete trace checks, add both new public observations.
r_fields='FIELDS=("dtype","element_size","shape","strides","numel","storage_bytes","storage_offset","version","requires_grad","is_leaf","retains_grad","logical_hex")\nFULL=FIELDS+("is_view","storage_hex")'
edit('reader.py',r_fields,r_fields.split('\n')[0].replace('FIELDS=','BASIS_FIELDS=')+'\nFIELDS=BASIS_FIELDS+("is_view","storage_hex")\nFULL=FIELDS')
before='''        wide=struct.unpack_from("<Q",body,32)[0] in (71,72,79) if len(body)>=40 else False
        need((magic,flags)==((b"HTOPT065",1) if wide else (b"HTORCH03",0)) and (not wide or count==1) and total==len(body) and 0<count and
'''
after='''        first=struct.unpack_from("<8Q",body,32) if len(body)>=96 else (0,)*8
        wide=first[0] in (71,72,79);inspect=first[0]==96 and first[2]==2;storage=first[0]==96 and first[2]==3
        versioned=wide or inspect or storage
        expected_magic=b"HTOPT065" if wide else b"HTINSP01" if inspect else b"HTSTOR01" if storage else b"HTORCH03"
        need((magic,flags)==(expected_magic,int(versioned)) and (not versioned or count==1) and
             (not (inspect or storage) or (len(body)==96 and first[3:]==(0,)*5)) and total==len(body) and 0<count and
'''
edit('reader.py',before,after)
bt=function(current['reader.py'],'tensor_frames')
at=bt.replace('def tensor_frames(metadata,data,token,identities):','def tensor_frames(metadata,data,inspection,storage_frame,token,identities):').replace('    """Recover the twelve exposed fields for this exact published Tensor."""','    """Recover every direct public field for this exact published Tensor."""')
at=at.replace('    return dict(dtype=dtype,element_size=width,shape=shape,strides=strides,numel=numel,storage_bytes=storage_bytes,', '''    need(inspection['commands']==[command_words((96,token,2))] and len(inspection['body'])==96,'exact direct inspection request')
    ivalue,iraw=inspection['responses'][0]
    need(ivalue==dtype and len(iraw)==40,'whole direct inspection response')
    dtype2,width2,generation2,leaf2,is_view=struct.unpack('<5Q',iraw)
    need((dtype2,width2,generation2,leaf2)==(dtype,width,generation,leaf) and is_view in (0,1),'new field from actual public inspection, all original fields equal')
    need(storage_frame['commands']==[command_words((96,token,3))] and len(storage_frame['body'])==96,'exact complete Storage query')
    svalue,sraw=storage_frame['responses'][0]
    need(svalue==storage_bytes and len(sraw)==storage_bytes,'every actual initialized Storage byte')
    return dict(dtype=dtype,element_size=width,shape=shape,strides=strides,numel=numel,storage_bytes=storage_bytes,''')
at=at.replace('                retains_grad=bool(retains),logical_hex=payload.hex())','                retains_grad=bool(retains),logical_hex=payload.hex(),is_view=bool(is_view),storage_hex=sraw.hex())')
edit('reader.py',bt,at)
edit('reader.py',"    for opcode in (13,96,94,98):count[opcode]=snapshots\n", """    for opcode in (13,96,94,98):count[opcode]=snapshots
    count[96]+=2*snapshots
    count[147]+=count[97];count[159]+=count[97];count[90]+=count[97];count[41]+=2*count[97]
""")
bf=function(current['reader.py'],'factory','SavedAdamDefaultReader')
af="""    def factory(self,description):
        literal=literal_description(description);width=4 if literal['dtype']==0 else 8
        count=len(bytes.fromhex(literal['raw_hex']))//width
        base_literal=dict(literal,shape=[count],requires=0)
        frame=self.take([(97,literal['dtype'],96)],payload=True)
        base=literal_factory_frame(frame,base_literal)
        need(base not in self.owned,'new flat literal publication distinct from all held Tensors')
        self.keep(base);shape=literal['shape'];strides=[];step=1
        for size in reversed(shape):strides.append(step);step*=max(1,size)
        strides.reverse();geometry=wire_words([literal['dtype'],len(shape),0,count,*shape,*strides])
        alias=self.take([(147,1,6,base,96,len(geometry))],payload=True)
        need(len(alias['body'])==96+len(geometry) and alias['body'][96:]==geometry,'complete actual dense alias geometry over the literal base')
        shaped,payload=alias['responses'][0]
        need(shaped>0 and shaped!=base and shaped not in self.owned and not payload,'distinct actual geometry alias')
        self.keep(shaped)
        token,payload=self.one((159,1,1,shaped,0,0))
        need(token>0 and token not in self.owned and not payload,'distinct real public view')
        self.one((90,token,literal['requires']),value=token)
        self.drop(shaped);self.drop(base)
        self.factories.append(token);self.literal_descriptions[token]=literal
        return self.keep(token)"""
edit('reader.py',bf,af+'\n')
edit('reader.py',"        actual=tensor_frames(metadata,data,token,self.identities)\n", """        inspection=self.take([(96,token,2)])
        storage=self.take([(96,token,3)])
        actual=tensor_frames(metadata,data,inspection,storage,token,self.identities)
""")
# The original twelve-field plan stays byte-identical; only this successor's
# explicit observation contract becomes fourteen fields.
edit('compare_component.py'," assert tuple(plan['native_tensor_fields'])==C.FIELDS and set(plan['original_tensor_fields'])==set(C.FULL)\n"," assert tuple(plan['native_tensor_fields'])==C.BASIS_FIELDS and set(plan['original_tensor_fields'])==set(C.FULL)\n")
edit('compare_component.py'," assert len(snapshots)==1552 and total_fields==1552*12 and sum(r['frames'] for r in replays)==native['frames']\n"," assert len(snapshots)==1552 and total_fields==1552*14 and sum(r['frames'] for r in replays)==native['frames']\n")
edit('compare_component.py',"status='PASS_EXACT_FROZEN_PUBLIC12_FIELDS' if not diffs else 'FAIL_EXACT_PUBLIC12_FIELDS'","status='PASS_EXACT_FIXED_PUBLIC14_FIELDS' if not diffs else 'FAIL_EXACT_PUBLIC14_FIELDS'")
edit('compare_component.py',"schema='heptatorch.scalar65.wide8-exact-component.v1'","schema='heptatorch.scalar65.wide8-direct-public14.v1'")
edit('compare_component.py',"is_view_and_storage_hex_qualification=False,original14_qualified=False","is_view_and_storage_hex_qualification=not bool(diffs),direct_public_fields=14,old_owner_tables_qualified=False,original14_qualified=False")
before="   else:raise AssertionError('mutated ledger accepted')\n"
after=before+"""   for field,replacement in (('is_view',False),('storage_hex','00')):
    badrow=copy.deepcopy(nrow);badrow['initial']['parameters'][0]['parameter'][field]=replacement
    assert replacement!=nrow['initial']['parameters'][0]['parameter'][field]
    try:C.SavedAdamDefaultReader(frames,badrow,declared).run()
    except (ValueError,AssertionError):controls.append('changed_reported_'+field+'_rejected')
    else:raise AssertionError('mutated direct field accepted')
"""
edit('compare_component.py',before,after)
edit('run_native.py',"schema='heptatorch.scalar65.wide8-native-component.v1'","schema='heptatorch.scalar65.wide8-direct-public14-native.v1'")
# Full old files retained, complete forwards/reverses recorded.
records=[]
for name,body in current.items():
 (OUT/name).write_text(body);(OUT/name).chmod(0o644)
 if name in edits:
  forward=old[name]
  for e in edits[name]:need(forward.count(e['before'])==1,'unique forward');forward=forward.replace(e['before'],e['after'])
  reverse=body
  for e in reversed(edits[name]):need(reverse.count(e['after'])==1,'unique inverse');reverse=reverse.replace(e['after'],e['before'])
  need(forward==body and reverse==old[name],'whole forward/reverse '+name)
  records.append({'path':name,'basis_path':'basis/'+name,'before':pin(old[name].encode()),'after':pin(body.encode()),'edits':edits[name]})
(OUT/'derivation.json').write_text(json.dumps({'schema':'heptatorch.wide8-public14.whole-derivation.v1','files':records,'frozen_cases_unchanged':True,'reference_observer_unchanged':True,'native_observe_complete_body_unchanged':True,'whole_original_reader_kept':True},sort_keys=True,indent=2)+'\n')
need(current['native.py']==old['native.py'] and current['cases.json']==old['cases.json'] and current['reference.py']==old['reference.py'],'original observer, plan, reference all unchanged')
functions=json.loads((ROOT/'current-functions.json').read_text())
names=['rankn_command','rankn_create_from_wire','rankn_make_descriptor','rankn_views_command','rankn_views_tensor','to_view_root_retain','leaf_requires_grad','unifiedhalf2876_previous_leaf_requires_grad','f64ad_previous_leaf_requires_grad','view_previous_leaf_requires_grad','dtype_original_leaf_requires_grad','owned_sgd_command','f64ad_node_valid','publicinspect_typed_body_v1','publicinspect_frame_v1','publicstorage_copy_v1','publicstorage_frame_v1','entry','frame_valid']
source_record={'source':{'bytes':12243123,'sha256':'6b017e067262d460fd415c6475ba78f9ee10a88cfcbc3155277f2595001c3887'},'functions':{n:{'body':functions[n],**pin(functions[n].encode())}for n in names},'public_factory':'flat literal97 requires0 -> rankn147/version1/action6 dense geometry alias -> rankn159 identity transpose actual view -> leaf_requires_grad opcode90 -> public release41 geometry alias and flat base','inspection':'HTINSP01/version1 opcode96 query2','storage':'HTSTOR01/version1 opcode96 query3','no_arbitrary_address_input':True}
(OUT/'actual-public-source.json').write_text(json.dumps(source_record,sort_keys=True,indent=2)+'\n')
for name in ['public_wire.py','reader.py','run_native.py','compare_component.py','native.py','reference.py']:compile((OUT/name).read_bytes(),name,'exec')
print(json.dumps({'status':'PASS_WHOLE_CONSUMER_DERIVATION','output':str(OUT),'whole_inverses':len(records),'edit_counts':{k:len(v)for k,v in edits.items()},'unchanged_numeric_observer_bytes':len(current['native.py'].encode()),'actual_source_functions':len(names),'native_executed':False,'Torch_executed':False}))
