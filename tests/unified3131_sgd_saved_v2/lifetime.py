"""Use the unchanged actual-reference live TensorImpl generation proof, including released constants."""
import binding
path=binding.ROOT/"tests/f64_inplace_ad_saved_v4/lifetime.py"
binding.read(path,"31157a076fb3605640703a466adcebb8ef90491e39a5d7e438e490160552b1bb")
original=binding.load(path,"unified3131_original_reference_live_generations")
plan,existing_reference_generation,finish=original.plan,original.existing_reference_generation,original.finish
