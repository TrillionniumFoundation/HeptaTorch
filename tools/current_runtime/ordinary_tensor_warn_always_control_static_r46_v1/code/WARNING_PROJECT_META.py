"""Project only four exact fixed-wheel C++ source-location suffixes; retain all raw records."""
import copy
EXACT_REFERENCE_TEXTS={
  "Converting a tensor with requires_grad=True to a scalar may lead to unexpected behavior.\nConsider using tensor.detach() first. (Triggered internally at /__w/pytorch/pytorch/torch/csrc/autograd/generated/python_variable_methods.cpp:820.)": "Converting a tensor with requires_grad=True to a scalar may lead to unexpected behavior.\nConsider using tensor.detach() first.",
  "Tensor.T is deprecated on 0-D tensors. This function is the identity in these cases. (Triggered internally at /__w/pytorch/pytorch/aten/src/ATen/native/TensorShape.cpp:4313.)": "Tensor.T is deprecated on 0-D tensors. This function is the identity in these cases.",
  "The use of `x.T` on tensors of dimension other than 2 to reverse their shape is deprecated and it will throw an error in a future release. Consider `x.mT` to transpose batches of matrices or `x.permute(*torch.arange(x.ndim - 1, -1, -1))` to reverse the dimensions of a tensor. (Triggered internally at /__w/pytorch/pytorch/aten/src/ATen/native/TensorShape.cpp:4306.)": "The use of `x.T` on tensors of dimension other than 2 to reverse their shape is deprecated and it will throw an error in a future release. Consider `x.mT` to transpose batches of matrices or `x.permute(*torch.arange(x.ndim - 1, -1, -1))` to reverse the dimensions of a tensor.",
  "Tensor.mT is deprecated on 0-D tensors. This function is the identity in these cases. (Triggered internally at /__w/pytorch/pytorch/aten/src/ATen/native/TensorShape.cpp:4366.)": "Tensor.mT is deprecated on 0-D tensors. This function is the identity in these cases."
}
def project_observation(value):
    result=copy.deepcopy(value)
    for item in result.get("warnings",[]):
        item["text"]=EXACT_REFERENCE_TEXTS.get(item["text"],item["text"])
    if result.get("exception",{}).get("type")=="UserWarning":
        item=result["exception"];item["text"]=EXACT_REFERENCE_TEXTS.get(item["text"],item["text"])
    if "stderr" in result:
        text=result["stderr"]
        for full,base in EXACT_REFERENCE_TEXTS.items():
            if text=="UserWarning: "+full+"\n":
                text="UserWarning: "+base+"\n";break
        result["stderr"]=text
    if result.get("last_warning",{}).get("exception_type")=="UserWarning":
        item=result["last_warning"];item["text"]=EXACT_REFERENCE_TEXTS.get(item["text"],item["text"])
    return result
