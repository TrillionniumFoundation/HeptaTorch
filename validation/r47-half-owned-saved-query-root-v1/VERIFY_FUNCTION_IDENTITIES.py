import pathlib,json,hashlib,re,sys
q=json.loads(sys.argv[1]);p=pathlib.Path(q['source']['path']);raw=p.read_bytes();assert len(raw)==q['source']['bytes'] and hashlib.sha256(raw).hexdigest()==q['source']['sha256'];s=raw.decode();out=[]
for name,pin in q['functions'].items():
 m=re.search(r'^fn '+re.escape(name)+r'\([^\n]*entry\([^\n]*\)\n',s,re.M);assert m,name;e=s.index('\nend\n',m.start())+5;t=s[m.start():e].encode();actual={'bytes':len(t),'sha256':hashlib.sha256(t).hexdigest()};assert actual==pin,(name,actual,pin);out.append({'name':name,**actual})
print(json.dumps({'status':'PASS_PINNED_RUNTIME_COMPLETE_FUNCTION_IDENTITIES','source':q['source'],'functions':out,'native_executed':False,'source_gate_executed':False}))
