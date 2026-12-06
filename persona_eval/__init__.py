"""PersonaEval: side-by-side evaluation of personalized LLM responses."""
from .checks import check_response, find_overnarration
from .scoring import compare, score
from .agreement import cohens_kappa, percent_agreement

__all__ = ["check_response", "find_overnarration", "compare", "score",
           "cohens_kappa", "percent_agreement"]
__version__ = "0.1.0"
