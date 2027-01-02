import pathlib,json,re,hashlib,resource,signal,time
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
t=time.monotonic();c=time.process_time()
p=pathlib.Path('/home/qq/HeptaTorch-work/root-a79-recovery-r68-v1/installed/package');r=p/'source82/tools/current_runtime/source/runtime.hepta'
b=r.read_bytes();assert hashlib.sha256(b).hexdigest()=='a79df63b3cced8f984d7b64284a66887917775521b783c0f1b6b2e82b547358a';s=b.decode();ms=list(re.finditer(r'^fn ([^ (]+)',s,re.M));defs={m.group(1):s[m.start():ms[i+1].start() if i+1<len(ms) else len(s)].strip()+'\n' for i,m in enumerate(ms)}
need=["normalization_cast_backward_r46_v1","normalization_cast_preflight_r46_v1","f64partial_dispose_r46_v1","scanad3845_copy","scanad3845_copy_into","scanad3845_allocate","scanad3845_accumulate","scanad3845_accumulate_fill","scanad3845_accumulate_leaf","r43_local_getw_scan3920v1_21","scanad3845_backward","scanad3845_execute","scanad3845_clear","rankn_clone_ad_backward","stridedretain60025_previous_backward","stridedretain60025_view_valid","half_view_direct_backward_selected_r47_v1"];units={}
for u in (p/'source82/tools/current_runtime/source/units').glob('*.hepta'):
 ub=u.read_bytes();us=ub.decode();matches=list(re.finditer(r'^fn ([^ (]+).*$',us,re.M));units[u.name]={'bytes':len(ub),'sha256':hashlib.sha256(ub).hexdigest(),'declarations':[m.group(0) for m in matches]}
print(json.dumps({'schema':'heptatorch.rankn-sum-backward.remote-complete-clones.v1','runtime':{'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()},'functions':{n:defs[n] for n in need if n in defs},'missing':[n for n in need if n not in defs],'units':units,'cpu_seconds':time.process_time()-c,'wall_seconds':time.monotonic()-t},sort_keys=True,indent=2))
