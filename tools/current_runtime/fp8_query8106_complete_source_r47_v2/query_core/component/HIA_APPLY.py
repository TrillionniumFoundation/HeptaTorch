"""Apply the exact integral-gradient query function to a pinned aggregate or owner."""
import hashlib,json,pathlib
CONTAINERS={
 "owner":(508918,"e39c547049ee44a8d7cc67e349b75d1593fc3a94fcd1f588dcddd6f6e026177f"),
 "original11000d":(15647096,"4db0d65324fb6d9b81dee06743249f6a75f4f55537beaf9cb10ad471f439d7dd"),
 "repaired0ebe":(15647034,"3ccad0f1c527800c472b3d63b9400a5ca00af71eec9cdcf4249500f8f6cb9052")}
BEFORE=(4900,"1d5aeb04459b4501f151fda1999b4417676c93a688ebf164b8cec76c9df6c22c")
AFTER=(5234,"8cc0cbe12b95cb043ed2de0a1e07b0c64fa7dea4eb864bb58379d76b3ab9258b")
def pin(b):return(len(b),hashlib.sha256(b).hexdigest())
def function_pair(spec):
 old=spec["before"]["whole_utf8"].encode();new=spec["after"]["whole_utf8"].encode()
 if pin(old)!=BEFORE or pin(new)!=AFTER:raise ValueError("fixed complete function pair")
 if spec["function"]!="gradient_get_public" or len(spec["exact_edits"])!=1:raise ValueError("exact one function and one edit")
 e=spec["exact_edits"][0];a=e["before"].encode();b=e["after"].encode()
 if old.count(a)!=1 or new.count(b)!=1 or old.replace(a,b,1)!=new or new.replace(b,a,1)!=old:raise ValueError("full function forward inverse")
 return old,new
def apply(source,kind,spec):
 if kind not in CONTAINERS or not isinstance(source,bytes) or pin(source)!=CONTAINERS[kind]:raise ValueError("complete pinned source container required")
 old,new=function_pair(spec)
 if source.count(old)!=1:raise ValueError("one complete original function required")
 after=source.replace(old,new,1)
 if after.count(new)!=1 or after.replace(new,old,1)!=source:raise ValueError("complete source container inverse")
 return after
