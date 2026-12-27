"""Probe admitted leaf copies without assuming half-precision view autograd."""
import argparse,contextlib,hashlib,json,sys
from pathlib import Path

def error(exc):return {"type":type(exc).__name__,"status":getattr(exc,"status",None),"message":str(exc)}
def main():
 p=argparse.ArgumentParser();p.add_argument('--client',type=Path,required=True);p.add_argument('--native',type=Path,required=True);p.add_argument('--native-sha256',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 a.client=a.client.resolve(strict=True);a.native=a.native.resolve(strict=True);a.output.mkdir(parents=True,exist_ok=False);sys.dont_write_bytecode=True;sys.path.insert(0,str(a.client));import heptatorch as ht
 assert hashlib.sha256(a.native.read_bytes()).hexdigest()==a.native_sha256
 rows=[]
 for name in ('float16','bfloat16','float32','float64'):
  for transposed in (False,True):
   for disabled in (False,True):
    objects=[];row={'dtype':name,'transposed_before_enable':transposed,'no_grad':disabled,'operations':{}};rows.append(row)
    with ht.TensorSession(a.native,expected_sha256=a.native_sha256,trace_directory=a.output/(name+str(transposed)+str(disabled))) as s:
     try:
      dtype=getattr(ht,name);x=s.ones((2,2),dtype=dtype);objects.append(x)
      if transposed:x=x.transpose(0,1);objects.append(x)
      x.requires_grad_(True);row['source_requires']=x.requires_grad
      for opcode in (144,143,145):
       r={};row['operations'][str(opcode)]=r
       try:
        with ht.no_grad() if disabled else contextlib.nullcontext():
         wire=s.native.command(opcode,x._handle,1 if opcode==143 else 0)
         if opcode==144:r['query']=wire.value
         else:
          y=s._wrap(wire)
          if y is x:s._release_owned_public_reference(y._handle,rankn=y._rankn)
          else:objects.append(y)
          r.update(requires_grad=y.requires_grad,is_leaf=y.is_leaf,identity=y is x,bytes=y.to_bytes().hex())
          if not disabled and y is not x:
           seed=s.ones(y.shape,dtype=dtype);objects.append(seed)
           try:
            y.backward(seed,retain_graph=True);g=x.grad
            if g is not None:objects.append(g);r['grad_bytes']=g.to_bytes().hex()
            r['backward']='PASS';x.zero_grad()
           except Exception as e:r['backward_error']=error(e)
        r['accepted']=True
       except Exception as e:r['error']=error(e)
     except Exception as e:row['error']=error(e)
     finally:
      seen=set()
      for t in reversed(objects):
       if id(t) not in seen:
        seen.add(id(t))
        try:t.release()
        except Exception as e:row.setdefault('release_errors',[]).append(error(e))
      try:row['audit']=s.audit()
      except Exception as e:row['audit_error']=error(e)
 for dtype in ht.DType:
  row={'dtype':dtype.name,'kind':'default_clone'};rows.append(row)
  with ht.TensorSession(a.native,expected_sha256=a.native_sha256,trace_directory=a.output/(dtype.name+'default')) as s:
   objects=[]
   try:
    root=s.ones((2,3),dtype=dtype);objects.append(root);x=root.transpose(0,1);objects.append(x);y=x.clone();objects.append(y)
    row.update(source_strides=x.stride(),output_strides=y.stride(),raw_bytes_equal=x.to_bytes()==y.to_bytes())
   except Exception as e:row['error']=error(e)
   finally:
    for t in reversed(objects):t.release()
    row['audit']=s.audit()
 assert hashlib.sha256(a.native.read_bytes()).hexdigest()==a.native_sha256
 (a.output/'RESULT.json').write_text(json.dumps({'schema':'heptatorch.layout-grad-copy.r49.v1','status':'DISCOVERY_COMPLETE','rows':rows,'native_sha256':a.native_sha256,'probe_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'workers':1},indent=2,sort_keys=True)+'\n')
 print('completed',len(rows))
if __name__=='__main__':main()
