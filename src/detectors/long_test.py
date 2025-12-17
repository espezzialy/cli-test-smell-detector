"""Detector for Long Test smell."""

import ast
import logging
from typing import List, Any

from ..core.detector import TestSmellDetector, TestSmell, Severity
from ..parsers.python_parser import PythonTestParser
from ..parsers.java_parser import JavaTestParser

logger = logging.getLogger(__name__)


class LongTestDetector(TestSmellDetector):
    """
    Detects Long Test smell.
    
    Long Test occurs when a test method has too many lines of code,
    indicating that it might be testing too many things or has too
    much setup/teardown logic.
    """

    def detect(self, file_path: str, parsed_ast: Any) -> List[TestSmell]:
        """Detect Long Test in test file."""
        smells = []
        threshold = self.get_threshold('long_test_threshold', 50)
        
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
            line_count = PythonTestParser.count_lines(method)
            
            if line_count > threshold:
                severity = self._calculate_severity(line_count, threshold)
                
                smell = TestSmell(
                    type="Long Test",
                    file_path=file_path,
                    line_number=method.lineno,
                    severity=severity,
                    description=f"Método de teste '{method.name}' é muito longo com {line_count} linhas.",
                    suggestion="Considere dividir este teste em múltiplos testes menores, cada um focando em um aspecto específico. Extraia setup comum para métodos fixtures.",
                    method_name=method.name,
                    details={'line_count': line_count, 'threshold': threshold}
                )
                smells.append(smell)
                logger.debug(f"Found Long Test in {method.name}: {line_count} lines")
        
        return smells
    
    def _detect_java(self, file_path: str, parsed_data: dict, threshold: int) -> List[TestSmell]:
        """Detect in Java test files."""
        smells = []
        test_methods = JavaTestParser.get_test_methods(parsed_data)
        
        for method in test_methods:
            line_count = JavaTestParser.count_lines(method)
            
            if line_count > threshold:
                severity = self._calculate_severity(line_count, threshold)
                
                smell = TestSmell(
                    type="Long Test",
                    file_path=file_path,
                    line_number=method.line_number,
                    severity=severity,
                    description=f"Método de teste '{method.name}' é muito longo com {line_count} linhas.",
                    suggestion="Divida este teste em testes menores. Use @BeforeEach para setup comum.",
                    method_name=method.name,
                    details={'line_count': line_count, 'threshold': threshold}
                )
                smells.append(smell)
        
        return smells
    
    def _calculate_severity(self, line_count: int, threshold: int) -> Severity:
        """Calculate severity based on how much the threshold is exceeded."""
        ratio = line_count / threshold
        
        if ratio > 3:
            return Severity.CRITICAL
        elif ratio > 2:
            return Severity.HIGH
        elif ratio > 1.5:
            return Severity.MEDIUM
        else:
            return Severity.LOW
