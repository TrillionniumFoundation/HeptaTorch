import gzip,hashlib,json,runpy,zlib
from pathlib import Path
R=Path(__file__).resolve().parent
p=R/'transport-source-v1/transport.py';source=p.read_bytes()
assert len(source)==8476 and hashlib.sha256(source).hexdigest()=='6c4eca801d7cb7a3efa9e31fcdc11f6b4e6159469d37c36287756ea224150385'
f=runpy.run_path(str(p))['verify_gzip'];rows=[]
payloads=[b'',bytes(range(256))*16384+b'full-stream-tail']
for i,plain in enumerate(payloads):
 compressed=gzip.compress(plain,mtime=0);pin=(len(plain),hashlib.sha256(plain).hexdigest())
 assert gzip.decompress(compressed)==plain
 answer=f(compressed,pin);assert answer['bytes']==pin[0] and answer['sha256']==pin[1]
 rows.append(dict(name='valid-%d'%i,accepted=True,raw_bytes=len(plain),gzip_bytes=len(compressed)))
plain=payloads[1];good=gzip.compress(plain,mtime=0);pin=(len(plain),hashlib.sha256(plain).hexdigest())
crc=bytearray(good);crc[-8]^=1
bad=[('truncated-header',good[:7],pin),('truncated-tail',good[:-1],pin),('CRC-mismatch',bytes(crc),pin),
 ('trailing-byte',good+b'\0',pin),('concatenated-member',good+gzip.compress(b'',mtime=0),pin),
 ('wrong-raw-length',good,(pin[0]-1,pin[1])),('wrong-raw-SHA',good,(pin[0],'0'*64))]
for name,data,expected in bad:
 rejected=False
 try:f(data,expected)
 except (ValueError,zlib.error):rejected=True
 assert rejected,name
 rows.append(dict(name=name,rejected=True))
assert p.read_bytes()==source
report=dict(schema='heptatorch.existing-A-binding-transport.decoder-controls.v1',status='PASS_SOURCE_AND_DETERMINISTIC_FILE_CONTROLS_ONLY',
 source=dict(bytes=len(source),sha256=hashlib.sha256(source).hexdigest()),positive=2,negative=7,rows=rows,
 actual_A_gzip_read=False,remote_transport_executed=False,archive_job_restarted=False,binding_executed=False,compiler_executed=False,HIA_executed=False,Torch_executed=False)
(R/'transport-source-v1/controls.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
print(json.dumps({k:report[k] for k in ('status','positive','negative')}))
