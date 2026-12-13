"""Bind a later selected native entry to this exact package's actual SOURCE job."""
from pathlib import Path
import base64,json,zlib

def need(value,message):
 if not value:raise ValueError('dense detach actual SOURCE binding: '+message)

def payload(root,c,expected,inputs,support):
 files={}
 for name,pin in c['local_inputs'].items():
  raw=support.pinned(inputs,root/name,pin)
  files[name]=dict(bytes=len(raw),sha256=support.sha(raw),mode=pin['mode'],text=raw.decode())
 raw=inputs.bind(root/'source-contract.json',expected)
 files['source-contract.json']=dict(bytes=len(raw),sha256=expected,mode=384,text=raw.decode())
 return dict(schema='heptatorch.default1445.dense-detach-source-install.v1',
  directory=c['package_directory'],output=c['source_output'],expected_contract_sha256=expected,files=files)

def request(root,c,expected,inputs,support):
 result=dict(c['source_request'])
 result['args']=['-I','-S','-B','-c',support.pinned(inputs,root/'install_source.py',c['local_inputs']['install_source.py']).decode()]
 raw=support.encoded(payload(root,c,expected,inputs,support));packed=zlib.compress(raw,9)
 envelope=dict(schema='heptatorch.default1445.dense-detach-source-zlib.v1',
  payload_bytes=len(raw),payload_sha256=support.sha(raw),compressed_bytes=len(packed),
  compressed_sha256=support.sha(packed),compressed_base64=base64.b64encode(packed).decode())
 result['stdin']=support.encoded(envelope).decode()
 need(len(raw)<=8388608 and len(result['stdin'].encode())<=1048576,
      'complete source payload and original H stdin limit')
 return result

def verify(root,c,expected,path,pin,inputs,support):
 need(str(Path(path))==c['source_authority_path'] and len(pin)==64,
      'one predeclared external actual SOURCE authority, explicit whole hash')
 capsule=json.loads(inputs.bind(path,pin))
 need(capsule['schema']=='heptatorch.default1445.dense-detach-source-authority.v1'
      and capsule['request']==request(root,c,expected,inputs,support),
      'complete exact original SOURCE request including every installed source byte')
 def sdk(value):
  need(value.get('isError')is False,'positive original SOURCE SDK envelope')
  items=[x['text']for x in value['content']if x['type']=='text']
  need(len(items)==1,'one complete original SDK JSON string');return json.loads(items[0])
 launch=sdk(capsule['launch_SDK']);terminal=sdk(capsule['terminal_SDK'])
 job=launch['job']['id']
 need(launch['job']['launch_state']=='launched'and launch['job']['launch_error']is None
      and launch['launch']['ok']is True and terminal['job_id']==job
      and terminal['state']=='succeeded'and terminal['exit_code']==0
      and terminal['timed_out']is terminal['cancelled']is False
      and terminal['output_complete']is terminal['output_durable']is True,
      'actual successful SOURCE process with complete original streams')
 for key in('host','executable','args','cwd','idempotency_key'):
  need(launch['job'][key]==capsule['request'][key],'exact original SOURCE launch '+key)
 need(launch['job']['env_keys']==[],'original SOURCE empty environment overlay')
 streams={name:bytearray()for name in('stdout','stderr')};last=None
 for wrapped in capsule['output_pages_SDK']:
  page=sdk(wrapped);need(page['job_id']==job,'same actual SOURCE output job')
  for name,data in streams.items():
   row=page[name];b=bytes.fromhex(row['bytes_hex'])
   need(b==row['text'].encode()and row['offset']==len(data)
        and row['next_offset']==len(data)+len(b)
        and row['size']==terminal['log_bytes'][name]['stored'],'whole exact terminal SOURCE pages')
   data.extend(b)
  last=page
 need(last is not None,'all original SOURCE output pages present')
 for name,data in streams.items():
  need(last[name]['eof']is True and len(data)==terminal['log_bytes'][name]['stored']==terminal['log_bytes'][name]['seen']
       and terminal['log_synced'][name]is True and terminal['log_truncated'][name]is False
       and terminal['log_errors'][name]is None,'complete durable SOURCE stream '+name)
 need(not streams['stderr'],'SOURCE original error stream empty')
 output=Path(c['source_output']);report_raw=inputs.bind(output/'report.json')
 need(report_raw==bytes(streams['stdout']),'actual SOURCE stdout equals the whole physical report')
 report=json.loads(report_raw)
 need(report['status']=='PASS_SOURCE_ONLY'and report['source_contract_sha256']==expected
      and report['candidate_source_sha256']==c['source_sha256']and report['candidate_native_sha256']==c['native_sha256']
      and report['families']==['half','f64']and report['native_executed']is report['Torch_executed']is False
      and report['compiler_executed']is False and report['all_inputs_unchanged']is True
      and report['source_controls']==c['source_control_counts'],
      'same exact new package, both original prepare gates and full declared control census')
 for relative,identity in report['outputs'].items():
  name=Path(relative);need(not name.is_absolute()and'..'not in name.parts,'safe exact SOURCE output role')
  support.pinned(inputs,output/name,identity)
 return dict(job_id=job,authority_sha256=pin,report_sha256=support.sha(report_raw),
             complete_original_SOURCE_H_verified=True,source_contract_sha256=expected,
             all_source_output_bytes_verified=True,qualification_transferred_from_old_candidate=False)
