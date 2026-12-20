import sys,resource,os,json
resource.setrlimit(resource.RLIMIT_AS,(256<<20,256<<20))
print(json.dumps({'diagnostic_address_space_limit_bytes':256<<20,'argv':sys.argv[1:],'native_or_Torch_executed':False}),flush=True)
os.execvp(sys.argv[1],sys.argv[1:])
