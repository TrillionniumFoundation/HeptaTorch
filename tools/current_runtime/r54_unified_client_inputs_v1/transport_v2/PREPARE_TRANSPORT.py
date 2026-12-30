from pathlib import Path
import base64,copy,hashlib,json,marshal,subprocess,sys,zlib
ROOT=Path('/tmp/heptatorch-root-unified-client-transport-v2')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
original=(ROOT/'CONTROLLER.original.py').read_bytes()
old_raw=(ROOT/'LAUNCH.original.json').read_bytes();old=json.loads(old_raw)
assert pin(original)==dict(bytes=143545,sha256='de1a02fde3062b41377a9b9ae569579bdac5f062fab3999fdc70bccc0865545a')
assert old['args'][4].encode()==original and old['timeout_seconds']==35 and old['memory_max_bytes']==268435456
packed=zlib.compress(original,9);payload=base64.b64encode(packed).decode()
decoder='''def _r54_unpack_controller(encoded):
 import base64,hashlib,zlib
 packed=base64.b64decode(encoded,validate=True)
 if len(packed)!=PACKED_BYTES or hashlib.sha256(packed).hexdigest()!=PACKED_SHA:raise ValueError("whole frozen compressed controller")
 d=zlib.decompressobj();raw=d.decompress(packed,143546)
 if len(raw)!=143545 or not d.eof or d.unused_data or d.unconsumed_tail:raise ValueError("one complete bounded controller stream")
 if hashlib.sha256(raw).hexdigest()!="de1a02fde3062b41377a9b9ae569579bdac5f062fab3999fdc70bccc0865545a":raise ValueError("whole original controller identity")
 return compile(raw,"<string>","exec",dont_inherit=True,optimize=0)
'''.replace('PACKED_BYTES',str(len(packed))).replace('PACKED_SHA',repr(hashlib.sha256(packed).hexdigest()))
transport=(decoder+'exec(_r54_unpack_controller('+repr(payload)+'))\n').encode()
assert len(transport)<65536 and b'stdin'not in transport and b'subprocess'not in transport
ns={};exec(compile(decoder,'<transport-decoder-check>','exec'),ns)
actual=ns['_r54_unpack_controller'](payload)
wanted=compile(original,'<string>','exec',dont_inherit=True,optimize=0)
assert marshal.dumps(actual)==marshal.dumps(wanted)
refusals=[]
for name,encoded in [('truncated',base64.b64encode(packed[:-1]).decode()),('trailing',base64.b64encode(packed+b'x').decode()),('same-length-bit-flip',base64.b64encode(packed[:30]+bytes([packed[30]^1])+packed[31:]).decode()),('invalid-base64','!'+payload[1:])]:
 try:ns['_r54_unpack_controller'](encoded)
 except (ValueError,zlib.error) as e:refusals.append(dict(case=name,rejected=True,error_type=type(e).__name__,error=str(e)))
 else:raise AssertionError(name+' not refused')
check_source='__name__="_r54_transport_local_check"\n'+transport.decode()+'\nprint(__name__, main.__code__.co_name, derive.__code__.co_name)\n'
child=subprocess.run([sys.executable,'-I','-S','-B','-c',check_source],input=b'',capture_output=True,timeout=10,check=False)
assert child.returncode==0 and child.stderr==b'' and child.stdout==b'_r54_transport_local_check main derive\n'
new=copy.deepcopy(old);new['args'][4]=transport.decode();new['idempotency_key']='r54-unified-matching-copy-phase64-client-inputs-materialize-v2-packed'
for key in old:
 if key not in ('args','idempotency_key'):assert new[key]==old[key]
assert new['args'][:4]==old['args'][:4] and new['stdin']==old['stdin']
new_raw=enc(new);changes=[dict(path=['args',4],before=old['args'][4],after=new['args'][4]),dict(path=['idempotency_key'],before=old['idempotency_key'],after=new['idempotency_key'])]
inverse=dict(schema='r54.unified-client.packed-launch-complete-metadata-inverse.v1',before=dict(pin(old_raw),whole_utf8=old_raw.decode()),after=dict(pin(new_raw),whole_utf8=new_raw.decode()),edits=changes,all_original_controller_bytes_unchanged=True,all_original_stdin_bytes_unchanged=True,all_resource_fields_unchanged=True)
report=dict(schema='r54.unified-client.packed-launch-actual-local-check.v1',status='PASS_REAL_LOCAL_EXECVE_AND_COMPLETE_CONTROLLER_CODE_IDENTITY',original_controller=pin(original),compressed_controller=pin(packed),transport=pin(transport),old_launch=pin(old_raw),new_launch=pin(new_raw),all_original_code_objects_marshal_equal=True,original_input_unchanged=pin(old['stdin'].encode()),metadata_edits=len(changes),actual_local_execve=dict(executable=sys.executable,args_prefix=['-I','-S','-B','-c'],argument_bytes=len(check_source.encode()),exit_code=child.returncode,stdout=pin(child.stdout),stderr=pin(child.stderr)),refusals=refusals,remote_materialization_executed=False,local_production_main_executed=False,full_SOURCE_admission=None,native_qualification=None,resources=dict(cpu_seconds=15,alarm_seconds=30,timeout_seconds=35,memory_max_bytes=268435456))
for name,body in [('CONTROLLER.transport.py',transport),('LAUNCH.transport.json',new_raw),('LAUNCH_WHOLE_METADATA_INVERSE.json',enc(inverse)),('TRANSPORT_CHECK.json',enc(report)),('LOCAL_EXECVE.stdout.log',child.stdout),('LOCAL_EXECVE.stderr.log',child.stderr)]:
 p=ROOT/name
 if p.exists():assert p.read_bytes()==body
 else:p.write_bytes(body)
 print(json.dumps(dict(name=name,**pin(body)),sort_keys=True))
