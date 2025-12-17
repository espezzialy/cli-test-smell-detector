"""Parser for Python test files using AST."""

import ast
import logging
from typing import Optional, List, Dict, Any
from pathlib import Path

logger = logging.getLogger(__name__)


class PythonTestParser:
    """Parser for Python test files."""

    def parse_file(self, file_path: str) -> Optional[ast.Module]:
        """
        Parse a Python file and return its AST.
        
        Args:
            file_path: Path to the Python file
            
        Returns:
            AST Module or None if parsing fails
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            tree = ast.parse(content, filename=file_path)
            return tree
            
        except SyntaxError as e:
            logger.error(f"Syntax error in {file_path}: {e}")
            return None
        except Exception as e:
            logger.error(f"Error parsing {file_path}: {e}")
            return None
    
    @staticmethod
    def get_test_methods(tree: ast.Module) -> List[ast.FunctionDef]:
        """
        Extract test methods from AST.
        
        Args:
            tree: AST Module
            
        Returns:
            List of test method function definitions
        """
        test_methods = []
        
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                # Check if it's a test method
                if (node.name.startswith('test_') or 
                    PythonTestParser._has_test_decorator(node)):
                    test_methods.append(node)
        
        return test_methods
    
    @staticmethod
    def _has_test_decorator(node: ast.FunctionDef) -> bool:
        """Check if function has test-related decorator."""
        for decorator in node.decorator_list:
            if isinstance(decorator, ast.Name):
                if 'test' in decorator.id.lower():
                    return True
            elif isinstance(decorator, ast.Call):
                if isinstance(decorator.func, ast.Name):
                    if 'test' in decorator.func.id.lower():
                        return True
        return False
    
    @staticmethod
    def count_assertions(node: ast.FunctionDef) -> int:
        """Count assertion statements in a function."""
        count = 0
        for child in ast.walk(node):
            if isinstance(child, ast.Assert):
                count += 1
            elif isinstance(child, ast.Call):
                # Check for unittest/pytest assertions
                if isinstance(child.func, ast.Attribute):
                    if child.func.attr.startswith('assert'):
                        count += 1
                elif isinstance(child.func, ast.Name):
                    if child.func.id.startswith('assert'):
                        count += 1
        return count
    
    @staticmethod
    def count_lines(node: ast.FunctionDef) -> int:
        """Count lines of code in a function."""
        if hasattr(node, 'end_lineno') and hasattr(node, 'lineno'):
            return node.end_lineno - node.lineno + 1
        return 0
    
    @staticmethod
    def has_assertion_messages(node: ast.FunctionDef) -> bool:
        """Check if assertions have descriptive messages."""
        assertions_with_messages = 0
        total_assertions = 0
        
        for child in ast.walk(node):
            if isinstance(child, ast.Assert):
                total_assertions += 1
                if child.msg is not None:
                    assertions_with_messages += 1
            elif isinstance(child, ast.Call):
                if isinstance(child.func, ast.Attribute):
                    if child.func.attr.startswith('assert'):
                        total_assertions += 1
                        # Check if has message parameter
                        if len(child.args) > 1 or any(kw.arg == 'msg' for kw in child.keywords):
                            assertions_with_messages += 1
        
        return assertions_with_messages > 0 if total_assertions > 0 else True
    
    @staticmethod
    def is_ignored(node: ast.FunctionDef) -> bool:
        """Check if test is marked as ignored/skipped."""
        skip_decorators = ['skip', 'skipif', 'skipunless', 'expectedfailure']
        
        for decorator in node.decorator_list:
            if isinstance(decorator, ast.Name):
                if any(skip in decorator.id.lower() for skip in skip_decorators):
                    return True
            elif isinstance(decorator, ast.Call):
                if isinstance(decorator.func, ast.Attribute):
                    if any(skip in decorator.func.attr.lower() for skip in skip_decorators):
                        return True
                elif isinstance(decorator.func, ast.Name):
                    if any(skip in decorator.func.id.lower() for skip in skip_decorators):
                        return True
        
        return False
    
    @staticmethod
    def get_setup_teardown_methods(tree: ast.Module) -> Dict[str, List[ast.FunctionDef]]:
        """Extract setup and teardown methods."""
        setup_methods = []
        teardown_methods = []
        
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                name_lower = node.name.lower()
                if 'setup' in name_lower or node.name == 'setUp':
                    setup_methods.append(node)
                elif 'teardown' in name_lower or node.name == 'tearDown':
                    teardown_methods.append(node)
        
        return {
            'setup': setup_methods,
            'teardown': teardown_methods
        }
    
    @staticmethod
    def get_function_body_lines(node: ast.FunctionDef) -> List[str]:
        """Get the body lines of a function as strings."""
        # This is a simplified version - in real implementation
        # we would need to access the source code
        lines = []
        for child in node.body:
            if hasattr(child, 'lineno'):
                lines.append(f"line_{child.lineno}")
        return lines
