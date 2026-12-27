"""Discover existing native layout domains without modifying the selected clients."""
import argparse,hashlib,json,math,struct,sys,traceback
from pathlib import Path

def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def tree(p):return {q.relative_to(p).as_posix():pin(q.read_bytes()) for q in sorted(p.rglob('*.py'))}
def error(e):return {'type':type(e).__name__,'message':str(e),'status':getattr(e,'status',None)}
def words(dtype):
 if dtype in ('float16','bfloat16'):
  return struct.pack('<8H',*( [0,0x8000,0x3c00,0xbc00,0x7c00,0xfc00,0x7e55,0x7d15] if dtype=='float16' else [0,0x8000,0x3f80,0xbf80,0x7f80,0xff80,0x7fc5,0x7f85]))
 if dtype=='float32':return struct.pack('<8I',0,0x80000000,0x3f800000,0xbf800000,0x7f800000,0xff800000,0x7fc00055,0x7f800015)
 if dtype=='float64':return struct.pack('<8Q',0,1<<63,0x3ff0000000000000,0xbff0000000000000,0x7ff0000000000000,0xfff0000000000000,0x7ff8000000000055,0x7ff0000000000015)
 if dtype=='bool':return bytes([0,1,1,0,0,1,0,1])
 if dtype in ('uint8','int8'):return bytes([0,0xff,0x80,0x7f,1,0xfe,0x55,0xaa])
 if dtype in ('int16','int32','int64'):
  size={'int16':16,'int32':32,'int64':64}[dtype];fmt={16:'h',32:'i',64:'q'}[size]
  return struct.pack('<8'+fmt,0,-1,-(1<<(size-1)),(1<<(size-1))-1,1,-2,85,-86)
 if dtype.startswith('float8'):return bytes([0,0x80,1,0x7f,0xff,0x7e,0xfe,0x55])
 if dtype.startswith('complex'):
  component={'complex32':'float16','complex64':'float32','complex128':'float64'}[dtype]
  return words(component)*2
 raise ValueError(dtype)

def contiguous(shape,strides):
 if math.prod(shape)==0:return True
 span=1
 for size,stride in reversed(list(zip(shape,strides))):
  if size>1 and stride!=span:return False
  span*=max(size,1)
 return True

def main():
 p=argparse.ArgumentParser();p.add_argument('--client',type=Path,required=True);p.add_argument('--native',type=Path,required=True);p.add_argument('--native-sha256',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();sys.dont_write_bytecode=True
 a.client=a.client.resolve(strict=True);a.native=a.native.resolve(strict=True);before=tree(a.client);assert len(before)==14;npin=pin(a.native.read_bytes());assert npin['sha256']==a.native_sha256
 a.output.mkdir(parents=True,exist_ok=False);sys.path.insert(0,str(a.client));import heptatorch as ht
 rows=[]
 geometries=[('scalar',(),None),('rank1',(8,),None),('rank2',(2,4),None),('rank3',(1,2,4),None),('rank4',(1,2,1,4),None),('transpose',(2,4),'transpose'),('gap',(16,),'gap'),('overlap',(4,),'overlap'),('empty',(8,),'empty'),('rank5',(1,1,1,2,4),None),('rank64',(1,)*62+(2,4),None)]
 for dtype in ht.DType:
  dtype_name=dtype.name
  with ht.TensorSession(a.native,expected_sha256=a.native_sha256,trace_directory=a.output/dtype_name) as s:
   for label,shape,view in geometries:
    row={'dtype':dtype_name,'geometry':label,'input_shape':shape,'operations':{}};rows.append(row);objects=[]
    try:
     raw=words(dtype_name);width=dtype.itemsize;count=math.prod(shape);raw=(raw*((count+7)//8))[:count*width]
     x=s.from_bytes(raw,shape,dtype=dtype);objects.append(x)
     if view=='transpose':x=x.transpose(0,1);objects.append(x)
     elif view is not None:
      x=x.as_strided((0,4) if view=='empty' else (2,4),{'gap':(8,2),'overlap':(0,1),'empty':(17,2)}[view],0);objects.append(x)
     initial=x.to_bytes(),x.metadata();row.update(shape=x.shape,strides=x.stride(),requires_grad=x.requires_grad)
     ops=[('query',144,0),('clone_preserve',143,1),('contiguous',145,0)]
     if label=='rank4':ops += [('query_channels',144,2),('clone_channels',143,2),('contiguous_channels',145,2)]
     for name,opcode,mode in ops:
      result={'opcode':opcode,'mode':mode};row['operations'][name]=result
      try:
       wire=s.native.command(opcode,x._handle,mode)
       if opcode==144:
        assert wire.value in (0,1) and not wire.payload
        result.update(accepted=True,value=bool(wire.value))
        if mode==0:assert bool(wire.value)==contiguous(x.shape,x.stride()),'query differs from independent shape/stride predicate'
       else:
        y=s._wrap(wire)
        if y is x:s._release_owned_public_reference(y._handle,rankn=y._rankn)
        else:objects.append(y)
        ym=y.metadata();assert y.to_bytes()==initial[0],'copy changed raw payload bits'
        assert ym.shape==x.shape and ym.dtype is dtype
        if opcode==143:assert y is not x and ym.storage_id!=initial[1].storage_id
        result.update(accepted=True,raw_bytes_equal=True,identity=y is x,strides=ym.strides,requires_grad=ym.requires_grad,storage_independent=ym.storage_id!=initial[1].storage_id)
       assert (x.to_bytes(),x.metadata())==initial,'source changed'
       assert s.audit(),'ownership audit failed'
       result['valid']=True
      except Exception as e:result.update(valid=False,error=error(e))
     row['audit_before_release']=s.audit()
    except Exception as e:row['case_error']=error(e)
    finally:
     seen=set()
     for t in reversed(objects):
      if id(t) not in seen:
       seen.add(id(t))
       try:t.release()
       except Exception as e:row.setdefault('release_errors',[]).append(error(e))
     try:row['audit_after_release']=s.audit()
     except Exception as e:row['audit_after_release']=error(e)
   print(dtype_name,'completed',flush=True)
 assert tree(a.client)==before and pin(a.native.read_bytes())==npin
 result={'schema':'heptatorch.layout-discovery.r49.v1','status':'DISCOVERY_COMPLETE','native':npin,'client_files':before,'qualifier':pin(Path(__file__).read_bytes()),'cases':len(rows),'rows':rows,'clients_changed':False,'native_compiled':False,'workers':1}
 (a.output/'RESULT.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(json.dumps({'cases':len(rows),'output':str(a.output)}),flush=True)

if __name__=='__main__':main()
