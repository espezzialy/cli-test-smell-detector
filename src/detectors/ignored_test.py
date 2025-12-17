"""Detector for Ignored Test smell."""

import ast
import logging
from typing import List, Any

from ..core.detector import TestSmellDetector, TestSmell, Severity
from ..parsers.python_parser import PythonTestParser
from ..parsers.java_parser import JavaTestParser

logger = logging.getLogger(__name__)


class IgnoredTestDetector(TestSmellDetector):
    """
    Detects Ignored Test smell.
    
    Ignored Test occurs when a test is marked to be skipped/ignored,
    which might indicate incomplete or problematic tests that need attention.
    """

    def detect(self, file_path: str, parsed_ast: Any) -> List[TestSmell]:
        """Detect Ignored Test in test file."""
        smells = []
        
        # Handle Python files
        if isinstance(parsed_ast, ast.Module):
            smells.extend(self._detect_python(file_path, parsed_ast))
        # Handle Java files
        elif isinstance(parsed_ast, dict):
            smells.extend(self._detect_java(file_path, parsed_ast))
        
        return smells
    
    def _detect_python(self, file_path: str, tree: ast.Module) -> List[TestSmell]:
        """Detect in Python test files."""
        smells = []
        test_methods = PythonTestParser.get_test_methods(tree)
        
        for method in test_methods:
            if PythonTestParser.is_ignored(method):
                # Try to extract reason from decorator
                reason = self._extract_skip_reason_python(method)
                
                smell = TestSmell(
                    type="Ignored Test",
                    file_path=file_path,
                    line_number=method.lineno,
                    severity=Severity.HIGH,
                    description=f"Método de teste '{method.name}' está marcado para ser ignorado/pulado.{' Razão: ' + reason if reason else ''}",
                    suggestion="Investigue por que este teste está sendo ignorado. Corrija o teste ou remova-o se não for mais necessário.",
                    method_name=method.name,
                    details={'skip_reason': reason}
                )
                smells.append(smell)
                logger.debug(f"Found Ignored Test: {method.name}")
        
        return smells
    
    def _detect_java(self, file_path: str, parsed_data: dict) -> List[TestSmell]:
        """Detect in Java test files."""
        smells = []
        test_methods = JavaTestParser.get_test_methods(parsed_data)
        
        for method in test_methods:
            if JavaTestParser.is_ignored(method):
                reason = self._extract_skip_reason_java(method)
                
                smell = TestSmell(
                    type="Ignored Test",
                    file_path=file_path,
                    line_number=method.line_number,
                    severity=Severity.HIGH,
                    description=f"Método de teste '{method.name}' está marcado como @Ignore ou @Disabled.{' Razão: ' + reason if reason else ''}",
                    suggestion="Investigue e corrija este teste, ou remova-o se não for mais necessário.",
                    method_name=method.name,
                    details={'skip_reason': reason}
                )
                smells.append(smell)
        
        return smells
    
    def _extract_skip_reason_python(self, method: ast.FunctionDef) -> str:
        """Extract skip reason from Python decorator."""
        for decorator in method.decorator_list:
            if isinstance(decorator, ast.Call):
                # Check for string arguments (reason)
                for arg in decorator.args:
                    if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                        return arg.value
                # Check for reason keyword argument
                for keyword in decorator.keywords:
                    if keyword.arg == 'reason' and isinstance(keyword.value, ast.Constant):
                        return keyword.value.value
        return ""
    
    def _extract_skip_reason_java(self, method) -> str:
        """Extract skip reason from Java annotation."""
        import re
        for annotation in method.annotations:
            # Look for reason in annotation
            match = re.search(r'["\']([^"\']*)["\']', annotation)
            if match:
                return match.group(1)
        return ""
