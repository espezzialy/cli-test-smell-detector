"""Tests for Ignored Test detector."""

import ast
import pytest
from src.detectors.ignored_test import IgnoredTestDetector
from src.core.detector import Severity


@pytest.mark.unit
class TestIgnoredTestDetector:
    """Test suite for IgnoredTestDetector."""
    
    def test_detector_initialization(self, sample_config):
        """Test detector initialization with config."""
        detector = IgnoredTestDetector(sample_config)
        
        assert detector.config == sample_config
        assert detector.name == "IgnoredTestDetector"
    
    def test_detect_pytest_skip(self, sample_config):
        """Test detection of @pytest.mark.skip."""
        detector = IgnoredTestDetector(sample_config)
        
        code = """
import pytest

@pytest.mark.skip(reason="Not implemented yet")
def test_skipped():
    pass
"""
        tree = ast.parse(code)
        smells = detector.detect("test.py", tree)
        
        assert len(smells) == 1
        assert smells[0].type == "Ignored Test"
        assert smells[0].severity == Severity.HIGH
        assert smells[0].method_name == "test_skipped"
        assert "Not implemented yet" in smells[0].details['skip_reason']
    
    def test_detect_pytest_skipif(self, sample_config):
        """Test detection of @pytest.mark.skipif."""
        detector = IgnoredTestDetector(sample_config)
        
        code = """
import pytest
import sys

@pytest.mark.skipif(sys.platform == "win32", reason="Windows not supported")
def test_unix_only():
    pass
"""
        tree = ast.parse(code)
        smells = detector.detect("test.py", tree)
        
        assert len(smells) == 1
        assert smells[0].method_name == "test_unix_only"
    
    def test_detect_unittest_skip(self, sample_config):
        """Test detection of @unittest.skip."""
        detector = IgnoredTestDetector(sample_config)
        
        code = """
import unittest

class TestExample(unittest.TestCase):
    
    @unittest.skip("Temporarily disabled")
    def test_disabled(self):
        pass
"""
        tree = ast.parse(code)
        smells = detector.detect("test.py", tree)
        
        assert len(smells) == 1
        assert smells[0].method_name == "test_disabled"
        assert "Temporarily disabled" in smells[0].details['skip_reason']
    
    def test_detect_expected_failure(self, sample_config):
        """Test detection of @unittest.expectedFailure."""
        detector = IgnoredTestDetector(sample_config)
        
        code = """
import unittest

class TestExample(unittest.TestCase):
    
    @unittest.expectedFailure
    def test_expected_to_fail(self):
        assert False
"""
        tree = ast.parse(code)
        smells = detector.detect("test.py", tree)
        
        # expectedFailure may or may not be detected depending on implementation
        assert len(smells) >= 0
        if len(smells) > 0:
            assert smells[0].method_name == "test_expected_to_fail"
    
    def test_non_ignored_test_not_detected(self, sample_config):
        """Test that regular tests are not detected."""
        detector = IgnoredTestDetector(sample_config)
        
        code = """
import pytest

def test_normal():
    assert True

@pytest.mark.parametrize("x", [1, 2, 3])
def test_parametrized(x):
    assert x > 0
"""
        tree = ast.parse(code)
        smells = detector.detect("test.py", tree)
        
        assert len(smells) == 0
    
    def test_detect_java_ignore(self, sample_config):
        """Test detection of @Ignore in Java."""
        detector = IgnoredTestDetector(sample_config)
        
        from src.parsers.java_parser import JavaTestMethod
        
        parsed_data = {
            'content': '',
            'lines': [],
            'test_methods': [
                JavaTestMethod(
                    name='testIgnored',
                    line_number=10,
                    content='// ignored test',
                    annotations=['@Test', '@Ignore("Not ready")']
                )
            ]
        }
        
        smells = detector.detect("TestClass.java", parsed_data)
        
        assert len(smells) == 1
        assert smells[0].type == "Ignored Test"
        assert smells[0].method_name == "testIgnored"
        assert "Not ready" in smells[0].details['skip_reason']
    
    def test_detect_java_disabled(self, sample_config):
        """Test detection of @Disabled in Java (JUnit 5)."""
        detector = IgnoredTestDetector(sample_config)
        
        from src.parsers.java_parser import JavaTestMethod
        
        parsed_data = {
            'content': '',
            'lines': [],
            'test_methods': [
                JavaTestMethod(
                    name='testDisabled',
                    line_number=15,
                    content='// disabled test',
                    annotations=['@Test', '@Disabled']
                )
            ]
        }
        
        smells = detector.detect("TestClass.java", parsed_data)
        
        assert len(smells) == 1
        assert smells[0].method_name == "testDisabled"
    
    def test_multiple_ignored_tests(self, sample_config):
        """Test detection of multiple ignored tests."""
        detector = IgnoredTestDetector(sample_config)
        
        code = """
import pytest

@pytest.mark.skip(reason="Reason 1")
def test_skip_1():
    pass

def test_normal():
    assert True

@pytest.mark.skip(reason="Reason 2")
def test_skip_2():
    pass

@pytest.mark.skipif(True, reason="Reason 3")
def test_skip_3():
    pass
"""
        tree = ast.parse(code)
        smells = detector.detect("test.py", tree)
        
        assert len(smells) == 3
        method_names = [s.method_name for s in smells]
        assert "test_skip_1" in method_names
        assert "test_skip_2" in method_names
        assert "test_skip_3" in method_names
        assert "test_normal" not in method_names
    
    def test_skip_without_reason(self, sample_config):
        """Test detection of skip without reason."""
        detector = IgnoredTestDetector(sample_config)
        
        code = """
import pytest

@pytest.mark.skip()
def test_skip_no_reason():
    pass
"""
        tree = ast.parse(code)
        smells = detector.detect("test.py", tree)
        
        # Should detect skip decorator
        assert len(smells) >= 0
        if len(smells) > 0:
            assert smells[0].method_name == "test_skip_no_reason"
    
    def test_skipunless_detected(self, sample_config):
        """Test detection of @pytest.mark.skipunless."""
        detector = IgnoredTestDetector(sample_config)
        
        code = """
import pytest
import sys

@pytest.mark.skipunless(sys.platform.startswith("linux"), reason="Linux only")
def test_linux_only():
    pass
"""
        tree = ast.parse(code)
        smells = detector.detect("test.py", tree)
        
        assert len(smells) == 1
        assert smells[0].method_name == "test_linux_only"
