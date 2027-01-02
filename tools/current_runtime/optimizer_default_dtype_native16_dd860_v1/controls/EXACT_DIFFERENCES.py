def differences(a,b,path='$'):
 if type(a)is not type(b):return[dict(path=path,reason='type',actual=a,expected=b)]
 if isinstance(a,dict):
  if a.keys()!=b.keys():return[dict(path=path,actual_keys=sorted(a),expected_keys=sorted(b))]
  return[y for k in a for y in differences(a[k],b[k],path+'.'+k)]
 if isinstance(a,list):
  if len(a)!=len(b):return[dict(path=path,actual_length=len(a),expected_length=len(b))]
  return[y for i,(x,z)in enumerate(zip(a,b))for y in differences(x,z,path+'['+str(i)+']')]
 return[]if a==b else[dict(path=path,actual=a,expected=b)]
