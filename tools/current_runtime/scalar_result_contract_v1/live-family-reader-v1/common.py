"""Full-byte input, archive and proof custody for the independent live reader."""
import gzip,hashlib,io,json,os,stat,struct,zipfile,zlib
from pathlib import Path,PurePosixPath

def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def gitsha(raw):return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
def document(raw):
 def pairs(rows):
  out={}
  for key,value in rows:need(key not in out,'duplicate JSON key');out[key]=value
  return out
 def invalid(value):raise ValueError('nonfinite JSON '+value)
 return json.loads(raw,object_pairs_hook=pairs,parse_constant=invalid)
def read(path,want=None):
 before=path.lstat();need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,'ordinary whole input '+str(path));raw=path.read_bytes();after=path.lstat()
 fields=('st_dev','st_ino','st_size','st_mtime_ns','st_ctime_ns')
 need(tuple(getattr(before,k)for k in fields)==tuple(getattr(after,k)for k in fields)and len(raw)==before.st_size,'complete stable EOF '+str(path))
 if want is not None:need(pin(raw)==want,'whole fixed content '+str(path))
 return raw
def save(path,value):
 raw=(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
 with path.open('xb')as stream:stream.write(raw);stream.flush();os.fsync(stream.fileno())
 need(read(path)==raw,'whole written JSON inverse');return pin(raw)
def member_name(name):
 p=PurePosixPath(name);need(name==str(p)and not p.is_absolute()and '..'not in p.parts and '\\'not in name and name and not name.endswith('/'),'canonical contained archive file');return name
def ungzip(raw,maximum=268435456):
 decoder=zlib.decompressobj(31);decoded=decoder.decompress(raw,maximum+1)
 need(len(decoded)<=maximum and not decoder.unconsumed_tail,'bounded full gzip output');decoded+=decoder.flush()
 need(len(decoded)<=maximum and decoder.eof and not decoder.unused_data,'one complete gzip member CRC/EOF');return decoded

class Capsule:
 def __init__(self,path):
  self.path=path;raw=read(path);need(len(raw)<=12*1024*1024,'original complete live archive12MiB cap');self.pin=pin(raw);self.archive=zipfile.ZipFile(io.BytesIO(raw));self.census={};total=0
  for info in self.archive.infolist():
   name=member_name(info.filename);need(name not in self.census and not stat.S_ISLNK(info.external_attr>>16),'unique ordinary complete ZIP member')
   total+=info.file_size;need(total<=268435456,'complete decoded original admission ceiling256MiB')
   body=self.archive.read(info);need(len(body)==info.file_size,'full ZIP member CRC and EOF')
   self.census[name]={'path':name,**pin(body),'git_blob_sha':gitsha(body),'CRC32':info.CRC,'compressed_bytes':info.compress_size}
  self.decoded_bytes=total;self.used=set()
 def get(self,name,want=None):
  member_name(name);need(name in self.census,'existing complete capsule member '+name);body=self.archive.read(name);need(pin(body)=={k:self.census[name][k]for k in('bytes','sha256')},'repeat whole ZIP content')
  if want is not None:need(pin(body)==want,'fixed complete capsule source '+name)
  self.used.add(name);return body
 def json(self,name):return document(self.get(name))
 def verify_unchanged(self):need(pin(read(self.path))==self.pin,'whole capsule stable after complete review')

class Proof:
 def __init__(self,path):
  self.path=path;self.raw=path.open('xb');self.stream=gzip.GzipFile(fileobj=self.raw,mode='wb',compresslevel=9,mtime=0);self.digest=hashlib.sha256();self.rows=0;self.bytes=0
 def add(self,kind,value):
  row=(json.dumps({'kind':kind,'value':value},sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode();self.stream.write(row);self.digest.update(row);self.rows+=1;self.bytes+=len(row)
 def finish(self):
  self.stream.close();self.raw.flush();os.fsync(self.raw.fileno());self.raw.close();compressed=read(self.path);digest=hashlib.sha256();rows=0;size=0
  with gzip.GzipFile(fileobj=io.BytesIO(compressed))as stream:
   for line in stream:document(line);digest.update(line);rows+=1;size+=len(line)
  need((rows,size,digest.hexdigest())==(self.rows,self.bytes,self.digest.hexdigest()),'every complete proof row full gzip/JSON/SHA/EOF inverse')
  return {'gzip':pin(compressed),'rows':rows,'decoded_bytes':size,'decoded_sha256':digest.hexdigest(),'all_rows_full_readback':True}

def packet(commands):return struct.pack('<8s3Q',b'HTORCH03',len(commands),32+64*len(commands),0)+b''.join(struct.pack('<8Q',*c)for c in commands)
def default_word(dtype):return 0 if dtype==6 else 4 if dtype==7 else 1397882880+dtype
def default(raw):
 need(len(raw)>=4080,'actual accessible Owner default word');word=struct.unpack_from('<Q',raw,4072)[0]
 if word==0:return 6
 if word==4:return 7
 dtype=word-1397882880;need(0<=dtype<48 and dtype not in(6,7),'canonical actual full Owner default');return dtype
def mode(raw):return None if not raw else struct.unpack_from('<Q',raw,4088)[0]
def request(raw):
 need(len(raw)>=32,'whole request header');magic,count,size,padding=struct.unpack_from('<8s3Q',raw)
 valid=magic==b'HTORCH03'and size==len(raw)and padding==0 and count<=(len(raw)-32)//64
 return {'valid':valid,'count':count,'commands':[list(struct.unpack_from('<8Q',raw,32+64*i))for i in range(count)]if valid else None}
def response(raw,q):
 need(len(raw)>=32,'whole response header');magic,version,count,status=struct.unpack_from('<8s3Q',raw)
 need(magic==b'HTORSP03'and version==3 and status in(0,4,7,100),'whole response identity/status');commands=q['commands']
 if not q['valid']:need(status==100 and count==0 and len(raw)==32,'entire malformed-frame refusal');return status,count,[]
 if status in(4,100)or(status==7 and len(raw)==32):need(count==0 and len(raw)==32,'entire early refusal without partial records');return status,count,[]
 total=count+(status==7);need(total<=len(commands)and(status!=0 or total==len(commands)),'whole success or one terminal diagnostic prefix');at=32;rows=[]
 for index in range(total):
  need(at+32<=len(raw),'whole response record header');op,error,value,size=struct.unpack_from('<4Q',raw,at);at+=32;need(at+size<=len(raw),'whole response payload extent')
  need(op==commands[index][0]and error==(7 if status==7 and index==count else 0),'actual request/response opcode and error order')
  if error:need(61100<=op<=61104 and size==0,'source-defined terminal type diagnostic')
  rows.append({'opcode':op,'error':error,'value':value,'payload':raw[at:at+size].hex()});at+=size
 need(at==len(raw),'entire response payload EOF');return status,count,rows
