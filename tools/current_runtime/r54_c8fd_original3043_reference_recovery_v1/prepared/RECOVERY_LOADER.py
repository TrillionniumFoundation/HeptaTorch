import hashlib,io,json,resource,signal,sys
resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(30)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
raw=sys.stdin.buffer.read(1048577)
assert pin(raw)=={"bytes":817942,"sha256":"cb73679ac785470c4aed6e0c2002ec1caf7ad8cc8405a6a72f9bbea3b9bbf0b5"},"entire fixed transport envelope"
p=json.loads(raw)
assert set(p)=={"controller_utf8","request_utf8"}
c=p["controller_utf8"].encode();r=p["request_utf8"].encode()
assert pin(c)=={"bytes":16308,"sha256":"e1d3e024482e92e8db0c5d7ef12550303374a2100bf402a98fef1a56a1638e15"} and pin(r)=={"bytes":800228,"sha256":"acffa5ef847aed4be940ed54100c5de6a130c7e67ed670418fe2410b1f77c4a3"},"whole fixed controller and request"
exec(compile(c,"RESTORE_EXACT_REFERENCE.py","exec"),{"__name__":"__main__","__file__":"RESTORE_EXACT_REFERENCE.py","CONTROLLER_BYTES":c,"REQUEST_BYTES":r})
