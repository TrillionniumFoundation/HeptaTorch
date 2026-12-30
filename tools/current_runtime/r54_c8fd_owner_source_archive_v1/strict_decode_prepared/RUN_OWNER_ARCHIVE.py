"""Strict archival decode and exact spec extraction; no model or native execution."""
import base64,codecs,hashlib,json,mmap,os,re,resource,signal,stat,sys,zlib
from pathlib import Path
READS={};READ_CALLS=0
def need(v,m):
 if not v:raise AssertionError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def ident(row):return {k:row[k]for k in("bytes","sha256")}
def enc(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def unique(pairs):
 result={}
 for k,v in pairs:
  need(k not in result,"unique JSON object keys");result[k]=v
 return result
def parse_small(raw):
 return json.loads(raw,object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in()).throw(ValueError(x)))
def create(root,name,raw):
 need(type(name)is str and "/"not in name and name not in(".",".."),"one output filename")
 p=root/name
 with p.open("xb")as f:f.write(raw);f.flush();os.fchmod(f.fileno(),0o400);os.fsync(f.fileno())
 need(p.read_bytes()==raw and p.lstat().st_nlink==1,"complete new output bytes")
 return dict(path=str(p),**pin(raw))
def file_pin(path):
 total=0;h=hashlib.sha256()
 with open(path,"rb")as f:
  for b in iter(lambda:f.read(65536),b""):total+=len(b);h.update(b)
 return dict(bytes=total,sha256=h.hexdigest())
def stable_read(r):
 global READ_CALLS
 need(type(r)is dict and all(k in r for k in("path","bytes","sha256")),"full source input")
 p=Path(r["path"]);need(p.is_absolute()and str(p)==r["path"]and ".."not in p.parts and type(r["bytes"])is int and r["bytes"]>=0,"absolute regular input")
 parent=os.open("/",os.O_RDONLY|os.O_DIRECTORY)
 try:
  for part in p.parts[1:-1]:
   child=os.open(part,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=parent);os.close(parent);parent=child
  fd=os.open(p.name,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK,dir_fd=parent)
  try:
   before=os.fstat(fd);need(stat.S_ISREG(before.st_mode)and before.st_nlink==1 and before.st_size==r["bytes"],"whole ordinary pinned input")
   with os.fdopen(fd,"rb",closefd=False)as f:b=f.read(r["bytes"]+1)
   after=os.fstat(fd);named=os.stat(p.name,dir_fd=parent,follow_symlinks=False)
   stamp=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink,s.st_mode,s.st_uid,s.st_gid)
   need(stamp(before)==stamp(after)==stamp(named)and pin(b)==ident(r),"whole stable input bytes and directory entry")
  finally:os.close(fd)
 finally:os.close(parent)
 prior=READS.get(r["path"]);rr=dict(path=r["path"],**pin(b))
 need(prior is None or prior["row"]==rr,"one immutable identity per physical input")
 READS[r["path"]]=dict(row=rr,calls=1 if prior is None else prior["calls"]+1);READ_CALLS+=1
 return b

class StrictJSON:
 WS=re.compile(rb"[ \t\r\n]*")
 SPECIAL=re.compile(rb'["\\\x00-\x1f]')
 NUMBER=re.compile(rb"-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?")
 HEX=re.compile(rb"[0-9a-fA-F]{4}")
 def __init__(self,data):
  self.data=data;self.n=len(data);self.pos=0;self.counts=dict(objects=0,arrays=0,strings=0,numbers=0,literals=0)
  self.depth=0;self.captured={};self.spec_keys=None;self.spec_span=None
 def ws(self):self.pos=self.WS.match(self.data,self.pos).end()
 def string(self):
  start=self.pos;need(self.pos<self.n and self.data[self.pos]==34,"JSON string start");self.pos+=1
  while True:
   match=self.SPECIAL.search(self.data,self.pos);need(match is not None,"complete JSON string")
   self.pos=match.start();value=self.data[self.pos]
   if value==34:
    self.pos+=1;self.counts["strings"]+=1;return start,self.pos
   need(value==92,"unescaped control in JSON string");self.pos+=1
   need(self.pos<self.n,"complete JSON escape");escape=self.data[self.pos];self.pos+=1
   if escape in b'"\\/bfnrt':continue
   need(escape==117 and self.pos+4<=self.n and self.HEX.fullmatch(self.data[self.pos:self.pos+4]),"complete Unicode escape")
   scalar=int(self.data[self.pos:self.pos+4],16);self.pos+=4
   if 0xD800<=scalar<=0xDBFF:
    need(self.data[self.pos:self.pos+2]==b"\\u" and self.pos+6<=self.n and self.HEX.fullmatch(self.data[self.pos+2:self.pos+6]),"paired high surrogate")
    low=int(self.data[self.pos+2:self.pos+6],16);need(0xDC00<=low<=0xDFFF,"paired low surrogate");self.pos+=6
   else:need(not 0xDC00<=scalar<=0xDFFF,"no unpaired low surrogate")
 def value(self,path=(),depth=0):
  need(depth<=512,"bounded JSON nesting");self.depth=max(self.depth,depth);self.ws();start=self.pos
  need(start<self.n,"complete JSON value");c=self.data[start]
  if c==123:
   self.counts["objects"]+=1;self.pos+=1;self.ws();keys=set()
   if self.pos<self.n and self.data[self.pos]==125:self.pos+=1
   else:
    while True:
     self.ws();a,b=self.string();key=parse_small(self.data[a:b].decode("utf-8"))
     need(type(key)is str and key not in keys,"all JSON keys unique");keys.add(key);self.ws()
     need(self.pos<self.n and self.data[self.pos]==58,"JSON object colon");self.pos+=1
     self.value(path+(key,),depth+1);self.ws();need(self.pos<self.n,"complete JSON object")
     sep=self.data[self.pos];self.pos+=1
     if sep==125:break
     need(sep==44,"JSON object delimiter")
   if path==("current_spec",):self.spec_keys=keys;self.spec_span=[start,self.pos]
  elif c==91:
   self.counts["arrays"]+=1;self.pos+=1;self.ws();index=0
   if self.pos<self.n and self.data[self.pos]==93:self.pos+=1
   else:
    while True:
     self.value(path+(index,),depth+1);index+=1;self.ws();need(self.pos<self.n,"complete JSON array")
     sep=self.data[self.pos];self.pos+=1
     if sep==93:break
     need(sep==44,"JSON array delimiter")
  elif c==34:self.string()
  elif c in b"-0123456789":
   match=self.NUMBER.match(self.data,start);need(match is not None,"valid JSON number");self.pos=match.end();self.counts["numbers"]+=1
  else:
   tokens=[t for t in(b"true",b"false",b"null")if self.data[start:start+len(t)]==t]
   need(len(tokens)==1,"JSON literal");self.pos+=len(tokens[0]);self.counts["literals"]+=1
  if path in(("schema",),("current_spec","bytes"),("current_spec","sha256"),("current_spec","whole_utf8")):
   need(path not in self.captured,"one exact captured member");self.captured[path]=(start,self.pos)
 def run(self):
  self.value();self.ws();need(self.pos==self.n,"whole JSON including final whitespace")
  return dict(**self.counts,maximum_depth=self.depth,whole_bytes=self.n,duplicate_keys_rejected=True,number_lexemes_not_converted=True,whole_tree_constructed=False)
 def selected(self,path):
  need(path in self.captured,"required exact JSON member");a,b=self.captured[path]
  return parse_small(self.data[a:b].decode("utf-8"))
def parser_controls():
 valid=[b'{}',b'[]',b'{"a":[1,-0,1.25,1e-2,true,false,null]}',b'{"large":18446744073709551615}',b'{"text":"a\\n\\uD834\\uDD1E"}','{"text":"汉字"}'.encode()]
 invalid=[b'{"x":1,"x":2}',b'{}x',b'{"x" 1}',b'{"x":1,}',b'[1,]',b'[1 2]',b'01',b'1e',b'NaN',b'Infinity',b'"a\nb"',b'"\\q"',b'"\\uD800"',b'"\\uDC00"',b'{"x":[}']
 rows=[]
 for raw in valid:
  raw.decode("utf-8");summary=StrictJSON(raw).run();rows.append(dict(input=pin(raw),accepted=True,summary=summary))
 for raw in invalid:
  failure=None
  try:raw.decode("utf-8");StrictJSON(raw).run()
  except (AssertionError,ValueError,UnicodeError)as e:failure=type(e).__name__
  need(failure is not None,"every malformed JSON fixture rejected");rows.append(dict(input=pin(raw),accepted=False,error=failure))
 for raw in(b'"\xff"',b'"\xc0\xaf"',b'"\xed\xa0\x80"'):
  failure=None
  try:raw.decode("utf-8")
  except UnicodeError as e:failure=type(e).__name__
  need(failure is not None,"strict UTF-8 rejection");rows.append(dict(input=pin(raw),accepted=False,error=failure))
 return dict(valid=6,invalid_JSON=15,invalid_UTF8=3,complete_fixture_results=rows)

def decode_one(root,item):
 compressed=stable_read(item["compressed"]);expected=item["decoded"]
 need(len(compressed)>=6 and compressed[0]&15==8 and compressed[0]>>4<=7 and ((compressed[0]<<8)|compressed[1])%31==0 and not compressed[1]&32,"ordinary single zlib member header")
 trailer=int.from_bytes(compressed[-4:],"big");decoder=zlib.decompressobj();utf8=codecs.getincrementaldecoder("utf-8")("strict")
 total=0;digest=hashlib.sha256();adler=1;path=root/(item["id"]+".decoded.json")
 with path.open("xb")as target:
  for offset in range(0,len(compressed),65536):
   pending=compressed[offset:offset+65536]
   while True:
    bound=min(65536,expected["bytes"]-total+1);need(bound>0,"strict decoded extent bound")
    out=decoder.decompress(pending,bound);pending=decoder.unconsumed_tail
    need(not decoder.unused_data,"no trailing or concatenated zlib member")
    total+=len(out);need(total<=expected["bytes"],"no decoded byte beyond fixed extent")
    digest.update(out);adler=zlib.adler32(out,adler);utf8.decode(out,final=False);target.write(out)
    if pending:continue
    if len(out)==bound and not decoder.eof:pending=b"";continue
    break
  need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,"complete unique zlib EOF")
  utf8.decode(b"",final=True);target.flush();os.fchmod(target.fileno(),0o400);os.fsync(target.fileno())
 need(dict(bytes=total,sha256=digest.hexdigest())==expected and adler==trailer,"whole decoded SHA-256, length and Adler32")
 del compressed,decoder,utf8
 with path.open("rb")as f:
  with mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)as data:
   scanner=StrictJSON(data);syntax=scanner.run()
   need(scanner.selected(("schema",))==item["schema"],"exact whole source relation schema")
   need(scanner.spec_keys=={"bytes","sha256","whole_utf8"},"exact three-field complete current spec")
   spec_text=scanner.selected(("current_spec","whole_utf8"));need(type(spec_text)is str,"complete original spec string")
   spec_raw=spec_text.encode("utf-8");del spec_text
   need(type(scanner.selected(("current_spec","bytes")))is int and dict(bytes=scanner.selected(("current_spec","bytes")),sha256=scanner.selected(("current_spec","sha256")))==pin(spec_raw)==ident(item["spec"]),"entire extracted spec identity")
   span=scanner.spec_span;token_span=list(scanner.captured[("current_spec","whole_utf8")]);del scanner
 need(stable_read(item["spec"])==spec_raw,"complete extracted spec equals actual existing source spec bytes")
 spec_output=create(root,item["id"]+".spec.json",spec_raw)
 compressed_spec=zlib.compress(spec_raw,1);inverse=zlib.decompressobj();restored=inverse.decompress(compressed_spec)
 need(inverse.eof and not inverse.unused_data and not inverse.unconsumed_tail and restored==spec_raw,"whole spec transport compression inverse")
 del inverse,restored
 spec_compressed_output=create(root,item["id"]+".spec.json.zlib",compressed_spec)
 part_count=(len(compressed_spec)+262143)//262144;parts=[]
 for index in range(part_count):
  off=index*262144;part=compressed_spec[off:off+262144]
  document=dict(schema="r54.c8fd.owner-source-extracted-spec-exact-part.v1",original_source_relation=item["compressed"],original_spec=item["spec"],decoded=pin(spec_raw),compressed=pin(compressed_spec),part_index=index,part_count=part_count,offset=off,**pin(part),encoding="base64",data_base64=base64.b64encode(part).decode("ascii"))
  row=create(root,item["id"]+".spec.part"+str(index).zfill(3)+".json",enc(document));parts.append(row)
 del compressed_spec,spec_raw
 need(file_pin(path)==expected,"independent complete decoded-file readback")
 return dict(id=item["id"],source_compressed=item["compressed"],decoded=dict(path=str(path),**expected),zlib=dict(single_complete_member=True,header_checked=True,Adler32=adler,trailer_Adler32=trailer,no_tail=True,decoded_limit=expected["bytes"]),strict_UTF8=True,JSON=syntax,source_schema=item["schema"],entire_current_spec_object_span=span,entire_current_spec_string_token_span=token_span,original_spec=item["spec"],extracted_spec=spec_output,extracted_spec_compressed=spec_compressed_output,exact_spec_parts=parts,exact_spec_part_count=part_count,complete_existing_spec_bytes_equal=True,whole_spec_transport_inverse=True)

resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(30)
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"unoptimized isolated archival verifier")
raw_request=sys.stdin.buffer.read(1048577);need(len(sys.argv)==2 and hashlib.sha256(raw_request).hexdigest()==sys.argv[1],"whole fixed request bytes")
q=parse_small(raw_request);need(q["schema"]=="r54.c8fd.two-owner-source-strict-decode-request.v1","exact archival request schema")
need(q["resource"]==dict(cpu_seconds=15,alarm_seconds=30,outer_timeout_seconds=35,memory_max_bytes=536870912),"fixed archival resource budget")
index_raw=q["source_index"]["whole_utf8"].encode();need(pin(index_raw)=={k:q["source_index"][k]for k in("bytes","sha256")}==dict(bytes=21530,sha256="0cf60c17156a557a82940313fafe39bac5d5c2b1a93bfc7333c9d44a755ee738"),"entire actual Core result index")
need(hashlib.sha1(b"blob "+str(len(index_raw)).encode()+b"\0"+index_raw).hexdigest()==q["source_index"]["git_blob"]=="e7fa9791f28c0a3836ee1b9799a40ef3370aa8a4","exact original Core result Git identity")
index=parse_small(index_raw);owner=index["owner"]
wanted=[
 dict(id="prior_e09_owner_source",compressed=owner["prior_e09_source_spec_relation"]["compressed"],decoded=owner["prior_e09_source_spec_relation"]["decoded"],spec=owner["prior_e09_effective_spec"],schema="r47.getw32-fp8.complete-owner-source-spec-relation.v1"),
 dict(id="current_owner130_source",compressed=owner["source_spec_relation"]["compressed"],decoded=owner["source_spec_relation"]["decoded"],spec=owner["effective_spec"],schema="r54.c8fd.current130-owner-complete-source-relation.v1")]
need(q["artifacts"]==wanted and len(wanted)==2,"exact two whole SOURCE Owner relation records")
root=Path(q["output"]);expected_root=Path("/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-source-v5-owner-relations-strict-readback-v1")
need(root==expected_root and root.is_absolute()and not any(p.is_symlink()for p in(root,*root.parents))and not os.path.lexists(root),"fresh ordinary archival output")
controls=parser_controls();root.mkdir(mode=0o700)
request_row=create(root,"REQUEST.json",raw_request);control_row=create(root,"JSON_UTF8_CONTROLS.json",enc(controls))
results=[]
for item in wanted:results.append(decode_one(root,item))
expected_inputs=[item[key]for item in wanted for key in("compressed","spec")]
need(len(READS)==4 and READ_CALLS==4 and all(READS[r["path"]]["calls"]==1 for r in expected_inputs),"all four complete first input reads")
for row in expected_inputs:stable_read(row)
need(READ_CALLS==8 and all(READS[r["path"]]["calls"]==2 for r in expected_inputs),"all four complete independent final input reads")
output_rows=[request_row,control_row]
for result in results:
 output_rows.extend([result["decoded"],result["extracted_spec"],result["extracted_spec_compressed"],*result["exact_spec_parts"]])
for row in output_rows:need(file_pin(row["path"])==ident(row),"complete final archival output readback")
report=dict(schema="r54.c8fd.two-owner-source-strict-decode-actual.v1",status="PASS_BOTH_COMPLETE_ZLIB_UTF8_JSON_AND_EXACT_EXISTING_SPECS",request=request_row,parser_controls=control_row,complete_source_index={k:q["source_index"][k]for k in("bytes","sha256","git_blob")},results=results,complete_inputs=sorted(READS.values(),key=lambda x:x["row"]["path"]),complete_input_read_calls=READ_CALLS,complete_final_outputs=output_rows,resource=q["resource"],whole_relation_JSON_tree_constructed=False,whole_relation_number_lexemes_reserialized=False,only_selected_spec_string_decoded=True,SOURCE_or_model_repeated=False,compiler_or_linker_or_native_executed=False,qualification_scope="archival original bytes, strict JSON structure, exact extracted source specs only")
report_raw=enc(report);report_row=create(root,"REPORT.json",report_raw)
need({p.name for p in root.iterdir()}=={Path(r["path"]).name for r in output_rows}|{"REPORT.json"},"closed complete archival directory")
need(file_pin(report_row["path"])==ident(report_row),"whole report readback")
fd=os.open(str(root),os.O_RDONLY|os.O_DIRECTORY)
try:os.fsync(fd)
finally:os.close(fd)
signal.alarm(0);print(json.dumps(dict(status=report["status"],report=report_row,artifacts=2,compressed_bytes=sum(x["compressed"]["bytes"]for x in wanted),decoded_bytes=sum(x["decoded"]["bytes"]for x in wanted),spec_bytes=sum(x["spec"]["bytes"]for x in wanted),complete_input_read_calls=READ_CALLS),sort_keys=True),flush=True)
