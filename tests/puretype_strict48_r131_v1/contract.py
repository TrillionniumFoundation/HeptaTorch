"""Source-owned comparison of complete ScalarType results and original wire bytes.

This module never computes promotion/cast mathematics. Expected outcomes are
read from the independently captured fixed Torch process, including full errors.
"""
import re,struct
OPS=("can_cast","promote_types")
OPCODES=(61100,61101)
ERROR_PATTERNS={
 257:r"Promotion from [A-Za-z0-9_]+ and [A-Za-z0-9_]+ is unsupported\.",
 258:r"promoteTypes with quantized numbers is not handled yet; figure out what the correct rules should be, offending types: [A-Za-z0-9_]+ [A-Za-z0-9_]+",
 259:r"Promotion for Float8 Types is not supported, attempted to promote [A-Za-z0-9_]+ and [A-Za-z0-9_]+",
 260:r"Promotion for uint16, uint32, uint64 types is not supported, attempted to promote [A-Za-z0-9_]+ and [A-Za-z0-9_]+",
 261:r'ix_a != -1 INTERNAL ASSERT FAILED at "/__w/pytorch/pytorch/c10/core/ScalarType\.cpp":103, please report a bug to PyTorch\. ',
 262:r'ix_b != -1 INTERNAL ASSERT FAILED at "/__w/pytorch/pytorch/c10/core/ScalarType\.cpp":105, please report a bug to PyTorch\. ',
}
def need(value,message):
 if not value:raise ValueError(message)
def diagnostic(exception):
 need(set(exception)=={"module","type","message"} and exception["module"]=="builtins" and exception["type"]=="RuntimeError","full fixed Torch exception class")
 matches=[code for code,pattern in ERROR_PATTERNS.items() if re.fullmatch(pattern,exception["message"])]
 need(len(matches)==1,"one complete source-declared diagnostic class")
 return matches[0]
def expected_matrix(reference):
 need(reference["operations"]==list(OPS) and reference["enum_values"]==list(range(48)) and reference["Undefined"]==47 and reference["NumOptions"]==48,"all and only native enum domain")
 need(reference["row_format"]==["operation_index","left","right","outcome_0_return_1_exception","returned_value_or_exception_index"],"exact actual matrix encoding")
 rows=reference["rows"];errors=reference["exceptions"];need(len(rows)==4608 and len(errors)==1697,"whole observed matrix and full error dictionary")
 diagnostics=[diagnostic(x) for x in errors];need(len({(x["module"],x["type"],x["message"]) for x in errors})==len(errors),"no collapsed or duplicate exception texts")
 output={};used=set()
 for index,row in enumerate(rows):
  need(type(row)is list and len(row)==5,"complete actual outcome row")
  oi,a,b,raised,value=row
  need([oi,a,b]==[index//2304,(index%2304)//48,index%48] and type(raised)is int and raised in (0,1),"all 4608 ordered identities exactly once")
  if raised:
   need(oi==1 and type(value)is int and 0<=value<len(errors),"actual promotion exception index");used.add(value);error=7;native_value=diagnostics[value]
  else:
   need(type(value)is bool if oi==0 else type(value)is int and 0<=value<47,"actual return type and domain");error=0;native_value=int(value)
  output[OPCODES[oi],a,b]=dict(opcode=OPCODES[oi],error=error,value=native_value,payload_hex="")
 need(used==set(range(len(errors))),"every full captured error is actually referenced")
 return output
def split_owner_stream(raw,magic):
 at=0;rows=[]
 while at<len(raw):
  need(at+16<=len(raw),"whole Owner envelope header");actual,size=struct.unpack_from("<8sQ",raw,at);at+=16
  need(actual==magic and 32<=size<=1<<20 and at+size<=len(raw),"whole Owner envelope size and magic")
  rows.append(raw[at:at+size]);at+=size
 need(at==len(raw),"whole Owner stream EOF");return rows
def response(raw):
 need(len(raw)>=32,"whole response header")
 magic,version,count,status=struct.unpack_from("<8s3Q",raw)
 need(magic==b"HTORSP03" and version==3,"whole response magic and version")
 if len(raw)==32:
  need(count==0,"empty or legacy refused frame has no records");return status,count,[]
 need(status in (0,7),"diagnostic record permitted only for new pure type refusal")
 at=32;rows=[]
 for i in range(count+bool(status)):
  need(at+32<=len(raw),"whole response record");opcode,error,value,length=struct.unpack_from("<4Q",raw,at);at+=32
  need(at+length<=len(raw),"whole response payload");payload=raw[at:at+length];at+=length
  need(error==(7 if status and i==count else 0),"exact successful prefix and final failure record")
  if opcode in OPCODES:need(length==0,"pure types have no tensor payload")
  if error:need(opcode in OPCODES and (value==0 or 257<=value<=263),"declared pure type failure diagnostic")
  rows.append(dict(opcode=opcode,error=error,value=value,payload_hex=payload.hex()))
 need(at==len(raw),"whole response EOF")
 return status,count,rows
def packet(words):
 need(all(type(x)is list and len(x)==8 and all(type(w)is int and 0<=w<1<<64 for w in x) for x in words),"literal u64 command words")
 return b"HTORCH03"+struct.pack("<3Q",len(words),32+64*len(words),0)+b"".join(struct.pack("<8Q",*x) for x in words)
def single_expected(expected,opcode,a,b):
 record=expected[opcode,a,b];status=record["error"]
 return status,0 if status else 1,[record]
def check_observation(observation,frame,expected,words):
 opcode,version,a,b,*pad=words
 need(version==1 and pad==[0]*4 and opcode in OPCODES and 0<=a<48 and 0<=b<48,"literal legal type signature")
 want=single_expected(expected,opcode,a,b)
 actual=(observation["status"],observation["header_record_count"],observation["records"])
 need(actual==(frame["status"],frame["header_record_count"],frame["records"]),"complete observation/raw response agreement")
 return actual==want,want
