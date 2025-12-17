"""Detector for Assertion Roulette test smell."""

import ast
import logging
from typing import List, Any

from ..core.detector import TestSmellDetector, TestSmell, Severity
from ..parsers.python_parser import PythonTestParser
from ..parsers.java_parser import JavaTestParser

logger = logging.getLogger(__name__)


class AssertionRouletteDetector(TestSmellDetector):
    """
    Detects Assertion Roulette smell.
    
    Assertion Roulette occurs when a test method has multiple assertions
    without descriptive messages, making it difficult to identify which
    assertion failed.
    """

    def detect(self, file_path: str, parsed_ast: Any) -> List[TestSmell]:
        """Detect Assertion Roulette in test file."""
        smells = []
        threshold = self.get_threshold('assertion_roulette_threshold', 3)
        
        # Handle Python files
        if isinstance(parsed_ast, ast.Module):
            smells.extend(self._detect_python(file_path, parsed_ast, threshold))
        # Handle Java files
        elif isinstance(parsed_ast, dict):
            smells.extend(self._detect_java(file_path, parsed_ast, threshold))
        
        return smells
    
    def _detect_python(self, file_path: str, tree: ast.Module, threshold: int) -> List[TestSmell]:
        """Detect in Python test files."""
        smells = []
        test_methods = PythonTestParser.get_test_methods(tree)
        
        for method in test_methods:
            assertion_count = PythonTestParser.count_assertions(method)
            has_messages = PythonTestParser.has_assertion_messages(method)
            
            if assertion_count > threshold and not has_messages:
                smell = TestSmell(
                    type="Assertion Roulette",
                    file_path=file_path,
                    line_number=method.lineno,
                    severity=Severity.MEDIUM,
                    description=f"Método de teste '{method.name}' tem {assertion_count} asserções sem mensagens descritivas.",
                    suggestion="Adicione mensagens descritivas às asserções para facilitar a identificação de falhas. Exemplo: assert x == y, 'X deveria ser igual a Y'",
                    method_name=method.name,
                    details={'assertion_count': assertion_count}
                )
                smells.append(smell)
                logger.debug(f"Found Assertion Roulette in {method.name}")
        
        return smells
    
    def _detect_java(self, file_path: str, parsed_data: dict, threshold: int) -> List[TestSmell]:
        """Detect in Java test files."""
        smells = []
        test_methods = JavaTestParser.get_test_methods(parsed_data)
        
        for method in test_methods:
            assertion_count = JavaTestParser.count_assertions(method)
            has_messages = JavaTestParser.has_assertion_messages(method)
            
            if assertion_count > threshold and not has_messages:
                smell = TestSmell(
                    type="Assertion Roulette",
                    file_path=file_path,
                    line_number=method.line_number,
                    severity=Severity.MEDIUM,
                    description=f"Método de teste '{method.name}' tem {assertion_count} asserções sem mensagens descritivas.",
                    suggestion="Adicione mensagens descritivas às asserções. Exemplo: assertEquals(expected, actual, 'Mensagem descritiva')",
                    method_name=method.name,
                    details={'assertion_count': assertion_count}
                )
                smells.append(smell)
        
        return smells
