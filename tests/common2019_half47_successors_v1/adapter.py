"""Add the six explicit old-control successors after the unchanged four arithmetic adapters."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"tests"))
from common2019_half47_successors_v1.cases import require
from common2019_half47_successors_v1.successors import CurrentSix
from common2019_half47_successors_v1.overlay import Overlay
def adapter_type(original_type,repository):
    repository=Path(repository).resolve(strict=True)
    class Adapter(original_type):
        def bind_package(self,inputs):
            digest=super().bind_package(inputs)
            inputs.bind(Path(__file__).resolve())
            require(hasattr(self,"half_div_successor"),"complete four prior arithmetic successor layers")
            self.current_six=CurrentSix(repository,inputs)
            self.half_div_successor=Overlay(self.half_div_successor,self.current_six)
            return digest
        def candidate_admission(self,directory,inputs):
            result=super().candidate_admission(directory,inputs)
            result.update(explicit_six_original_control_successors=self.current_six.proof,
                old239_original_request_bytes_and_recipe_unchanged=True,
                retained_original_refusals=145,prior_actual_arithmetic_successors=88,
                extra_sqrt_successors=2,extra_noAD_view_successors=4,
                half_dense_only_role_has_explicit_four_view_scope=True,
                historical_F64_view_PASS_not_transferred=True)
            return result
    return Adapter
