"""Frozen sum overload input population; no expected results or Node names."""
import json
FORMS=(
 "omitted","dim_none_keyword","dim_none_positional",
 "dim_empty_tuple_keyword","dim_empty_tuple_positional","dim_empty_list_keyword",
 "dim_all_tuple_keyword","dim_all_tuple_keepdim_true",
 "dim_none_keepdim_false","dim_none_keepdim_true",
 "dim_empty_tuple_keepdim_false","dim_empty_tuple_keepdim_true",
 "keepdim_false_only","keepdim_true_only",
 "dim_zero_keyword","dim_zero_keepdim_true",
)
def generate():
 return [{"id":"sum-overloads32-"+dtype+"-"+str(i+1).zfill(2),"dtype":dtype,
          "scenario":{"name":name},"values":[[1,2],[3,4]]}
         for dtype in ("float32","float64")for i,name in enumerate(FORMS)]
if __name__=="__main__":print(json.dumps(generate(),sort_keys=True,indent=2))
