void VariableHooks::requires_grad_(
    const at::TensorBase& self,
    bool _requires_grad) const {
  TORCH_CHECK(
      self.is_leaf() || _requires_grad,
      autograd::utils::requires_grad_leaf_error(_requires_grad));
  self.set_requires_grad(_requires_grad);
}
