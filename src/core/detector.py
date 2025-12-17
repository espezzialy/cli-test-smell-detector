"""Base detector class for test smell detection."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Any, Optional
from enum import Enum


class Severity(Enum):
    """Severity levels for test smells."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class TestSmell:
    """Represents a detected test smell."""
    type: str  # Nome do test smell (ex: "Assertion Roulette")
    file_path: str  # Caminho do arquivo
    line_number: int  # Linha onde o smell foi detectado
    severity: Severity  # Severidade do smell
    description: str  # Descrição detalhada do problema
    suggestion: str  # Sugestão de correção
    method_name: Optional[str] = None  # Nome do método de teste
    details: Optional[dict] = None  # Detalhes adicionais

    def to_dict(self) -> dict:
        """Convert to dictionary representation."""
        return {
            'type': self.type,
            'file_path': self.file_path,
            'line_number': self.line_number,
            'severity': self.severity.value,
            'description': self.description,
            'suggestion': self.suggestion,
            'method_name': self.method_name,
            'details': self.details or {}
        }


class TestSmellDetector(ABC):
    """Abstract base class for all test smell detectors."""

    def __init__(self, config: dict):
        """
        Initialize detector with configuration.
        
        Args:
            config: Configuration dictionary with thresholds and settings
        """
        self.config = config
        self.name = self.__class__.__name__

    @abstractmethod
    def detect(self, file_path: str, parsed_ast: Any) -> List[TestSmell]:
        """
        Detect test smells in the given file.
        
        Args:
            file_path: Path to the test file
            parsed_ast: Parsed AST of the file
            
        Returns:
            List of detected TestSmell objects
        """
        pass

    def get_threshold(self, key: str, default: Any) -> Any:
        """Get configuration threshold value."""
        return self.config.get(key, default)
