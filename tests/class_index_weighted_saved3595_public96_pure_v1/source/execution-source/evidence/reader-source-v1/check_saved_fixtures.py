#!/usr/bin/env python3
"""Check reader primitives against complete previously saved normal captures."""
import argparse,base64,collections,gzip,hashlib,importlib.util,json,struct,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
SOURCE=HERE.parent.parent/'source'
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--output',type=Path,required=True);args=ap.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated pure saved-fixture check')
    before={str(p):pin(p.read_bytes()) for p in (SOURCE/'compare.py',SOURCE/'native/public_wire.py',SOURCE/'cases.json',Path(__file__),HERE/'saved-public-fixtures-manifest.json',HERE/'saved-public-fixtures.json.gz.base64')}
    manifest=json.loads((HERE/'saved-public-fixtures-manifest.json').read_bytes())
    encoded=(HERE/'saved-public-fixtures.json.gz.base64').read_bytes();need(pin(encoded)==manifest['encoded'],'whole encoded saved fixture')
    packed=base64.b64decode(encoded.strip(),validate=True);need(pin(packed)==manifest['gzip'],'whole compressed saved fixture')
    raw=gzip.decompress(packed);need(pin(raw)==manifest['decoded'],'whole decoded original capture fixture')
    fixture=json.loads(raw);M=load(SOURCE/'compare.py','pure_saved_training_reader')
    cases=[];total=collections.Counter()
    for item in fixture['rows']:
        files={name:base64.b64decode(record['data_base64'],validate=True) for name,record in item['files'].items()}
        for name,data in files.items():need(pin(data)=={k:item['files'][name][k] for k in ('bytes','sha256')},'every complete original saved file')
        row=json.loads(files['report.json']);transport=json.loads(files['transport.json']);spec=item['spec']
        need(row['transport']==transport and row['name']==spec['name'] and row['status']=='PASS_PUBLIC_NATIVE_OBSERVATION','original complete actual observer row')
        need(transport['exit_code']==0 and transport['stdin_closed_normally'] and transport['stdout_EOF'] and transport['stderr_EOF'] and
             transport['native']==fixture['native'] and not files['stderr.bin'] and not files['stdout-after-eof.bin'],'original normal two-stream EOF')
        for name,key in (('requests.frames.bin','requests'),('responses.frames.bin','responses'),('stderr.bin','stderr'),('stdout-after-eof.bin','stdout_after_final_response')):
            need(pin(files[name])==transport[key],'complete original transport identities')
        ledger=json.loads(files['frames.json'])
        frames=M.decode_saved_frames(files['requests.frames.bin'],files['responses.frames.bin'],ledger,transport['pid'])
        descriptions=[]
        parameter=spec['parameters'][0]
        def literal(values,requires):
            return dict(dtype=0,shape=parameter['shape'],requires=int(requires),raw_hex=struct.pack('<'+'f'*len(values),*values).hex())
        descriptions.append(literal(parameter['values'],parameter['requires']))
        for cycle in spec['cycles']:
            if cycle['action']=='set':descriptions.append(literal(cycle['gradients'][0],False))
        factory_index=0;parameter_token=optimizer=None;gradient=0;default=0;entry_generation=None
        slots={};state_words=None;identities={};snapshots=[];checks=collections.Counter()
        options=spec['defaults'];mask=6|(8 if options['centered'] else 0)|(16 if options['momentum']>0 else 0)
        for index,frame in enumerate(frames):
            codes=[c[0] for c in frame['commands']]
            if codes==[13,96,94]:
                snapshots.append(M.tensor_frames(frame,frames[index+1],frame['commands'][0][1],identities));checks['snapshots']+=1
                continue
            if len(codes)!=1:raise ValueError('undeclared historical multi-command frame')
            command=frame['commands'][0];value,payload=frame['responses'][0];op=command[0]
            if op==97:
                need(factory_index<len(descriptions),'all expected historical literal factories')
                token=M.literal_factory_frame(frame,descriptions[factory_index]);factory_index+=1
                if parameter_token is None:parameter_token=token
                checks['literal_factories']+=1
            elif op==71:
                optimizer=M.optimizer_create_frame(frame,options,parameter_token);checks['optimizer_creates']+=1
            elif op==74:
                need(command==M.command_words((74,optimizer,0)),'actual historical group request')
                M.group_inventory_response((value,payload),options,parameter_token);checks['group_inventories']+=1
            elif op==75:
                need(command==M.command_words((75,optimizer,0,0)) and value==parameter_token and not payload,'actual historical parameter publication');checks['parameter_publications']+=1
            elif op==76:
                need(command==M.command_words((76,optimizer,0,0)) and len(payload)==80,'actual historical state request')
                actual_mask=struct.unpack('<10Q',payload)[1];need(actual_mask in (0,mask),'declared historical lazy-state masks')
                state_words=M.state_inventory_response((value,payload),actual_mask)
                if entry_generation is None:entry_generation=state_words[0]
                need(state_words[0]==entry_generation,'stable historical state-entry generation');checks['state_inventories']+=1
            elif op==77:
                field=command[4];need(command==M.command_words((77,optimizer,0,0,field)) and 1<=field<=4 and not payload,'actual historical state publication request')
                active=bool(state_words[1]&(1<<field));need(bool(value)==active,'actual historical optional state result')
                if active:
                    generation,publication=state_words[2*field:2*field+2]
                    need(publication in (0,value),'historical inventory and state publication agree')
                    need(field not in slots or slots[field]==(generation,value),'historical state identity persists')
                    slots[field]=(generation,value)
                checks['state_publications']+=1
            elif op==92:
                need(command[1]==parameter_token and not payload and value==1,'ordinary historical gradient assignment');gradient=command[2]
            elif op==73:
                need(command==M.command_words((73,optimizer,command[2])) and command[2] in (0,1) and value==1 and not payload,'ordinary historical zero_grad')
                if command[2]:gradient=0
            elif op==91:
                need(command==M.command_words((91,parameter_token)) and value==gradient and not payload,'actual historical gradient identity');checks['gradient_queries']+=1
            elif op==60080:
                need(command==M.command_words((60080,command[1])) and command[1] in (0,4) and value==1 and not payload,'actual historical dtype update');default=command[1];checks['dtype_updates']+=1
            elif op==60081:
                need(command==M.command_words((60081,)) and value==default and not payload,'actual historical dtype query');checks['dtype_queries']+=1
        need(factory_index==len(descriptions) and len(frames)==transport['frames']==row['frames'] and len(snapshots)==row['snapshots'],'complete historical frame and snapshot populations')
        declared=[]
        def visit(value):
            if isinstance(value,dict):
                if set(value)==set(M.FIELDS):declared.append(value)
                else:
                    for child in value.values():visit(child)
            elif isinstance(value,list):
                for child in value:visit(child)
        visit(row)
        canonical=lambda value:json.dumps(value,sort_keys=True,separators=(',',':'))
        need(collections.Counter(map(canonical,snapshots))==collections.Counter(map(canonical,declared)),
             'every original reported twelve-field snapshot reconstructed from saved actual bytes')
        checks['frames']=len(frames);total.update(checks);cases.append(dict(name=spec['name'],checks=dict(checks)))
    # Request-only controls exercise the production literal encoder and the independent
    # decoder for all frozen F32/I64 inputs. The publication value is a labelled stub;
    # these controls are not actual native observations or numerical results.
    W=load(SOURCE/'native/public_wire.py','pure_literal_packet_encoder');literal_controls=0
    class Capture:
        def issue(self,body,opcodes):
            need(opcodes==[97],'one literal factory request');self.body=body
            return [dict(value=1,payload=b'')]
    for case in json.loads((SOURCE/'cases.json').read_bytes())['cases']:
        for literal in [case['parameter'],case['target'],case['weight']]+[c['seed'] for c in case['cycles'] if c['action']=='ce']:
            capture=Capture();need(W.Session.create(capture,literal)==1,'request-only literal producer control')
            frame=dict(body=capture.body,commands=[struct.unpack_from('<8Q',capture.body,32)],responses=[(1,b'')])
            need(M.literal_factory_frame(frame,literal)==1,'independent exact literal decoder control');literal_controls+=1
    need(literal_controls==288 and M.AUDIT==dict(process_attempts=0,Torch_import_attempts=0),'all pure controls and no backend attempts')
    for path,want in before.items():need(pin(Path(path).read_bytes())==want,'all fixture and source inputs unchanged')
    report=dict(schema='heptatorch.saved-public-reader-fixture-check.v1',status='PASS_SAVED_NORMAL_PUBLIC_DECODER_PRIMITIVES_AND_LITERAL_REQUEST_CONTROLS',
                cases=cases,totals=dict(total),literal_request_controls=literal_controls,request_control_publications_are_stubs=True,
                inputs=before,audit=M.AUDIT,new_native_executed=False,new_Torch_executed=False,
                full_48_training_reader_executed=False,numerical_qualification=False,weighted_CE_training_qualification=False)
    with args.output.open('x') as f:f.write(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ('status','totals','literal_request_controls','audit','full_48_training_reader_executed','numerical_qualification')},sort_keys=True))
if __name__=='__main__':main()
