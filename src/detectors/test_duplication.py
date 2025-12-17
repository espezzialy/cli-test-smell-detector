"""Detector for Test Code Duplication smell."""

import ast
import logging
from typing import List, Any, Set
from difflib import SequenceMatcher

from ..core.detector import TestSmellDetector, TestSmell, Severity
from ..parsers.python_parser import PythonTestParser
from ..parsers.java_parser import JavaTestParser

logger = logging.getLogger(__name__)


class TestDuplicationDetector(TestSmellDetector):
    """
    Detects Test Code Duplication smell.
    
    Test Code Duplication occurs when similar code blocks appear in
    multiple test methods, especially in setup/teardown sections.
    """

    def detect(self, file_path: str, parsed_ast: Any) -> List[TestSmell]:
        """Detect Test Code Duplication in test file."""
        smells = []
        similarity_threshold = self.get_threshold('duplication_similarity_threshold', 0.8)
        
        # Handle Python files
        if isinstance(parsed_ast, ast.Module):
            smells.extend(self._detect_python(file_path, parsed_ast, similarity_threshold))
        # Handle Java files
        elif isinstance(parsed_ast, dict):
            smells.extend(self._detect_java(file_path, parsed_ast, similarity_threshold))
        
        return smells
    
    def _detect_python(self, file_path: str, tree: ast.Module, threshold: float) -> List[TestSmell]:
        """Detect in Python test files."""
        smells = []
        
        # Check setup/teardown duplication
        setup_teardown = PythonTestParser.get_setup_teardown_methods(tree)
        setup_methods = setup_teardown['setup']
        teardown_methods = setup_teardown['teardown']
        
        # Check for similar setup methods
        if len(setup_methods) > 1:
            duplicates = self._find_duplicates_python(setup_methods, threshold)
            for method1, method2, similarity in duplicates:
                smell = TestSmell(
                    type="Test Code Duplication",
                    file_path=file_path,
                    line_number=method1.lineno,
                    severity=Severity.MEDIUM,
                    description=f"Código duplicado detectado entre métodos de setup '{method1.name}' e '{method2.name}' (similaridade: {similarity:.0%}).",
                    suggestion="Extraia o código comum para um método de fixture reutilizável ou classe base.",
                    method_name=method1.name,
                    details={
                        'duplicate_with': method2.name,
                        'similarity': similarity,
                        'type': 'setup'
                    }
                )
                smells.append(smell)
        
        # Check for similar teardown methods
        if len(teardown_methods) > 1:
            duplicates = self._find_duplicates_python(teardown_methods, threshold)
            for method1, method2, similarity in duplicates:
                smell = TestSmell(
                    type="Test Code Duplication",
                    file_path=file_path,
                    line_number=method1.lineno,
                    severity=Severity.MEDIUM,
                    description=f"Código duplicado detectado entre métodos de teardown '{method1.name}' e '{method2.name}' (similaridade: {similarity:.0%}).",
                    suggestion="Extraia o código comum para um método de fixture reutilizável.",
                    method_name=method1.name,
                    details={
                        'duplicate_with': method2.name,
                        'similarity': similarity,
                        'type': 'teardown'
                    }
                )
                smells.append(smell)
        
        return smells
    
    def _detect_java(self, file_path: str, parsed_data: dict, threshold: float) -> List[TestSmell]:
        """Detect in Java test files."""
        smells = []
        
        # Check setup/teardown duplication
        setup_teardown = JavaTestParser.get_setup_teardown_methods(parsed_data)
        setup_methods = setup_teardown['setup']
        teardown_methods = setup_teardown['teardown']
        
        # Check for similar setup methods
        if len(setup_methods) > 1:
            duplicates = self._find_duplicates_java(setup_methods, threshold)
            for method1, method2, similarity in duplicates:
                smell = TestSmell(
                    type="Test Code Duplication",
                    file_path=file_path,
                    line_number=method1.line_number,
                    severity=Severity.MEDIUM,
                    description=f"Código duplicado detectado entre métodos de setup '{method1.name}' e '{method2.name}' (similaridade: {similarity:.0%}).",
                    suggestion="Extraia o código comum para um método @BeforeEach ou classe base.",
                    method_name=method1.name,
                    details={
                        'duplicate_with': method2.name,
                        'similarity': similarity,
                        'type': 'setup'
                    }
                )
                smells.append(smell)
        
        # Check for similar teardown methods
        if len(teardown_methods) > 1:
            duplicates = self._find_duplicates_java(teardown_methods, threshold)
            for method1, method2, similarity in duplicates:
                smell = TestSmell(
                    type="Test Code Duplication",
                    file_path=file_path,
                    line_number=method1.line_number,
                    severity=Severity.MEDIUM,
                    description=f"Código duplicado detectado entre métodos de teardown '{method1.name}' e '{method2.name}' (similaridade: {similarity:.0%}).",
                    suggestion="Extraia o código comum para um método @AfterEach.",
                    method_name=method1.name,
                    details={
                        'duplicate_with': method2.name,
                        'similarity': similarity,
                        'type': 'teardown'
                    }
                )
                smells.append(smell)
        
        return smells
    
    def _find_duplicates_python(self, methods: List[ast.FunctionDef], threshold: float) -> List[tuple]:
        """Find duplicate methods in Python."""
        duplicates = []
        checked_pairs: Set[tuple] = set()
        
        for i, method1 in enumerate(methods):
            for j, method2 in enumerate(methods[i+1:], start=i+1):
                pair = (method1.name, method2.name)
                if pair in checked_pairs:
                    continue
                
                checked_pairs.add(pair)
                
                # Get method bodies as strings
                body1 = ast.unparse(method1) if hasattr(ast, 'unparse') else str(method1.body)
                body2 = ast.unparse(method2) if hasattr(ast, 'unparse') else str(method2.body)
                
                similarity = self._calculate_similarity(body1, body2)
                
                if similarity >= threshold:
                    duplicates.append((method1, method2, similarity))
        
        return duplicates
    
    def _find_duplicates_java(self, methods: List, threshold: float) -> List[tuple]:
        """Find duplicate methods in Java."""
        duplicates = []
        checked_pairs: Set[tuple] = set()
        
        for i, method1 in enumerate(methods):
            for j, method2 in enumerate(methods[i+1:], start=i+1):
                pair = (method1.name, method2.name)
                if pair in checked_pairs:
                    continue
                
                checked_pairs.add(pair)
                
                similarity = self._calculate_similarity(method1.content, method2.content)
                
                if similarity >= threshold:
                    duplicates.append((method1, method2, similarity))
        
        return duplicates
    
    def _calculate_similarity(self, text1: str, text2: str) -> float:
        """Calculate similarity between two text strings."""
        # Normalize whitespace
        text1 = ' '.join(text1.split())
        text2 = ' '.join(text2.split())
        
        return SequenceMatcher(None, text1, text2).ratio()
