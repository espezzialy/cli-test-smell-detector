"""Tests for Python parser."""

import ast
import pytest
import tempfile
from pathlib import Path
from src.parsers.python_parser import PythonTestParser


@pytest.mark.unit
class TestPythonTestParser:
    """Test suite for PythonTestParser."""
    
    def test_parser_initialization(self):
        """Test parser can be initialized."""
        parser = PythonTestParser()
        assert parser is not None
    
    def test_parse_valid_python_file(self, tmp_path):
        """Test parsing a valid Python file."""
        parser = PythonTestParser()
        
        # Create a temporary Python file
        test_file = tmp_path / "test_example.py"
        test_file.write_text("""
def test_example():
    assert True
""")
        
        tree = parser.parse_file(str(test_file))
        
        assert tree is not None
        assert isinstance(tree, ast.Module)
    
    def test_parse_file_with_syntax_error(self, tmp_path):
        """Test parsing a file with syntax errors."""
        parser = PythonTestParser()
        
        # Create a file with syntax error
        test_file = tmp_path / "test_bad.py"
        test_file.write_text("""
def test_bad(
    assert True
""")
        
        tree = parser.parse_file(str(test_file))
        
        assert tree is None
    
    def test_parse_nonexistent_file(self):
        """Test parsing a non-existent file."""
        parser = PythonTestParser()
        
        tree = parser.parse_file("/nonexistent/file.py")
        
        assert tree is None
    
    def test_get_test_methods_with_test_prefix(self):
        """Test extraction of methods with test_ prefix."""
        code = """
def test_example():
    pass

def test_another():
    pass

def helper_function():
    pass
"""
        tree = ast.parse(code)
        test_methods = PythonTestParser.get_test_methods(tree)
        
        assert len(test_methods) == 2
        method_names = [m.name for m in test_methods]
        assert "test_example" in method_names
        assert "test_another" in method_names
        assert "helper_function" not in method_names
    
    def test_get_test_methods_in_class(self):
        """Test extraction of test methods from test classes."""
        code = """
import unittest

class TestExample(unittest.TestCase):
    def test_method1(self):
        pass
    
    def test_method2(self):
        pass
    
    def helper(self):
        pass
"""
        tree = ast.parse(code)
        test_methods = PythonTestParser.get_test_methods(tree)
        
        assert len(test_methods) == 2
        method_names = [m.name for m in test_methods]
        assert "test_method1" in method_names
        assert "test_method2" in method_names
        assert "helper" not in method_names
    
    def test_get_test_methods_with_decorator(self):
        """Test extraction of methods with test decorators."""
        code = """
import pytest

@pytest.mark.parametrize("x", [1, 2, 3])
def test_parametrized(x):
    pass

@pytest.fixture
def my_fixture():
    pass
"""
        tree = ast.parse(code)
        test_methods = PythonTestParser.get_test_methods(tree)
        
        assert len(test_methods) == 1
        assert test_methods[0].name == "test_parametrized"
    
    def test_count_assertions_simple(self):
        """Test counting simple assert statements."""
        code = """
def test_example():
    assert True
    assert 1 == 1
    assert 2 > 1
"""
        tree = ast.parse(code)
        method = PythonTestParser.get_test_methods(tree)[0]
        count = PythonTestParser.count_assertions(method)
        
        assert count == 3
    
    def test_count_assertions_unittest_style(self):
        """Test counting unittest-style assertions."""
        code = """
import unittest

class TestExample(unittest.TestCase):
    def test_method(self):
        self.assertEqual(1, 1)
        self.assertTrue(True)
        self.assertFalse(False)
        self.assertIsNone(None)
"""
        tree = ast.parse(code)
        method = PythonTestParser.get_test_methods(tree)[0]
        count = PythonTestParser.count_assertions(method)
        
        assert count == 4
    
    def test_count_assertions_pytest_style(self):
        """Test counting pytest-style assertions."""
        code = """
import pytest

def test_example():
    assert 1 == 1
    pytest.raises(ValueError)
"""
        tree = ast.parse(code)
        method = PythonTestParser.get_test_methods(tree)[0]
        count = PythonTestParser.count_assertions(method)
        
        assert count >= 1  # At least the assert statement
    
    def test_count_lines(self):
        """Test counting lines of code in a function."""
        code = """
def test_example():
    x = 1
    y = 2
    z = 3
    result = x + y + z
    assert result == 6
"""
        tree = ast.parse(code)
        method = PythonTestParser.get_test_methods(tree)[0]
        line_count = PythonTestParser.count_lines(method)
        
        assert line_count >= 5  # Should count the lines
    
    def test_has_assertion_messages_with_messages(self):
        """Test detection of assertion messages."""
        code = """
def test_example():
    assert 1 == 1, "Should be equal"
    assert 2 > 1, "Two is greater"
"""
        tree = ast.parse(code)
        method = PythonTestParser.get_test_methods(tree)[0]
        has_messages = PythonTestParser.has_assertion_messages(method)
        
        assert has_messages is True
    
    def test_has_assertion_messages_without_messages(self):
        """Test detection when no assertion messages."""
        code = """
def test_example():
    assert 1 == 1
    assert 2 > 1
"""
        tree = ast.parse(code)
        method = PythonTestParser.get_test_methods(tree)[0]
        has_messages = PythonTestParser.has_assertion_messages(method)
        
        assert has_messages is False
    
    def test_is_ignored_with_skip_decorator(self):
        """Test detection of skip decorator."""
        code = """
import pytest

@pytest.mark.skip()
def test_skipped():
    pass
"""
        tree = ast.parse(code)
        method = PythonTestParser.get_test_methods(tree)[0]
        is_ignored = PythonTestParser.is_ignored(method)
        
        # Should detect skip decorator
        assert is_ignored is True
    
    def test_is_ignored_with_skipif_decorator(self):
        """Test detection of skipif decorator."""
        code = """
import pytest

@pytest.mark.skipif(True, reason="Always skip")
def test_skipped():
    pass
"""
        tree = ast.parse(code)
        method = PythonTestParser.get_test_methods(tree)[0]
        is_ignored = PythonTestParser.is_ignored(method)
        
        assert is_ignored is True
    
    def test_is_ignored_without_skip_decorator(self):
        """Test that regular tests are not marked as ignored."""
        code = """
def test_normal():
    pass
"""
        tree = ast.parse(code)
        method = PythonTestParser.get_test_methods(tree)[0]
        is_ignored = PythonTestParser.is_ignored(method)
        
        assert is_ignored is False
    
    def test_is_ignored_unittest_skip(self):
        """Test detection of unittest skip decorator."""
        code = """
import unittest

class TestExample(unittest.TestCase):
    @unittest.skip("reason")
    def test_skipped(self):
        pass
"""
        tree = ast.parse(code)
        method = PythonTestParser.get_test_methods(tree)[0]
        is_ignored = PythonTestParser.is_ignored(method)
        
        assert is_ignored is True
    
    def test_get_setup_teardown_methods(self):
        """Test extraction of setup and teardown methods."""
        code = """
import unittest

class TestExample(unittest.TestCase):
    def setUp(self):
        pass
    
    def tearDown(self):
        pass
    
    def test_method(self):
        pass
"""
        tree = ast.parse(code)
        setup_teardown = PythonTestParser.get_setup_teardown_methods(tree)
        
        assert len(setup_teardown['setup']) == 1
        assert len(setup_teardown['teardown']) == 1
        assert setup_teardown['setup'][0].name == 'setUp'
        assert setup_teardown['teardown'][0].name == 'tearDown'
    
    def test_get_setup_teardown_pytest_style(self):
        """Test extraction of pytest-style setup/teardown."""
        code = """
def setup_function():
    pass

def teardown_function():
    pass

def test_something():
    pass
"""
        tree = ast.parse(code)
        setup_teardown = PythonTestParser.get_setup_teardown_methods(tree)
        
        assert len(setup_teardown['setup']) == 1
        assert len(setup_teardown['teardown']) == 1
    
    def test_parse_file_encoding(self, tmp_path):
        """Test parsing file with UTF-8 encoding."""
        parser = PythonTestParser()
        
        # Create a file with UTF-8 content
        test_file = tmp_path / "test_encoding.py"
        test_file.write_text("""
def test_unicode():
    '''Teste com acentuação.'''
    assert "café" == "café"
""", encoding='utf-8')
        
        tree = parser.parse_file(str(test_file))
        
        assert tree is not None
        assert isinstance(tree, ast.Module)
    
    def test_empty_file(self, tmp_path):
        """Test parsing an empty file."""
        parser = PythonTestParser()
        
        test_file = tmp_path / "test_empty.py"
        test_file.write_text("")
        
        tree = parser.parse_file(str(test_file))
        
        assert tree is not None
        assert isinstance(tree, ast.Module)
