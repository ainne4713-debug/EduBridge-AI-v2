from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class SolveResult:
    success: bool
    answer: List[str]
    steps: List[str]
    verified: bool = False
    warning: Optional[str] = None
    recommended_topics: List[str] = field(default_factory=list)
    error: Optional[str] = None


class BaseSolver(ABC):
    @abstractmethod
    def can_solve(self, question: str, subtype: str) -> bool:
        ...

    @abstractmethod
    def solve(self, question: str, student_level: str) -> SolveResult:
        ...
