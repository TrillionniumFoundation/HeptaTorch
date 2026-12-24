import math,struct

def compare(expected,actual,path=()):
 diffs=[];maximum=0.0;count=0
 if isinstance(expected,dict):
  if not isinstance(actual,dict)or set(expected)!=set(actual):return [{"path":list(path),"expected_keys":sorted(expected),"actual_keys":sorted(actual)if isinstance(actual,dict)else str(type(actual))}],0.,0
  for key in expected:
   if key=="raw"and path and path[0]in tuple(P["numeric_observation_roots"]):
    dtype=expected["dtype"];fmt="f"if dtype=="torch.float32"else"d";a=bytes.fromhex(expected[key]);b=bytes.fromhex(actual[key])
    if len(a)!=len(b):diffs.append({"path":list(path)+[key],"expected_bytes":len(a),"actual_bytes":len(b)});continue
    size=struct.calcsize(fmt);left=struct.unpack("<"+str(len(a)//size)+fmt,a);right=struct.unpack("<"+str(len(b)//size)+fmt,b);tol=P["numerical_tolerances"][dtype]
    for i,(x,y)in enumerate(zip(left,right)):
     count+=1
     if math.isfinite(x)and math.isfinite(y):maximum=max(maximum,abs(x-y));ok=abs(x-y)<=tol["atol"]+tol["rtol"]*abs(x)
     else:ok=(math.isnan(x)and math.isnan(y))or x==y
     if not ok:diffs.append({"path":list(path)+[key,i],"expected":repr(x),"actual":repr(y)})
   else:
    ds,ma,co=compare(expected[key],actual[key],path+(key,));diffs+=ds;maximum=max(maximum,ma);count+=co
 elif isinstance(expected,list):
  if not isinstance(actual,list)or len(expected)!=len(actual):return[{"path":list(path),"expected":expected,"actual":actual}],0.,0
  for i,(x,y)in enumerate(zip(expected,actual)):
   ds,ma,co=compare(x,y,path+(i,));diffs+=ds;maximum=max(maximum,ma);count+=co
 elif expected!=actual:diffs.append({"path":list(path),"expected":expected,"actual":actual})
 return diffs,maximum,count
