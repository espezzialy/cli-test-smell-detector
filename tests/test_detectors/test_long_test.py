"""Tests for Long Test detector."""

import ast
import pytest
from src.detectors.long_test import LongTestDetector
from src.core.detector import Severity


@pytest.mark.unit
class TestLongTestDetector:
    """Test suite for LongTestDetector."""
    
    def test_detector_initialization(self, sample_config):
        """Test detector initialization with config."""
        detector = LongTestDetector(sample_config)
        
        assert detector.config == sample_config
        assert detector.name == "LongTestDetector"
    
    def test_detect_long_python_test(self, sample_config, sample_long_python_test):
        """Test detection of long test methods in Python."""
        detector = LongTestDetector(sample_config)
        
        tree = ast.parse(sample_long_python_test)
        smells = detector.detect("test_long.py", tree)
        
        assert len(smells) == 1
        assert smells[0].type == "Long Test"
        assert smells[0].method_name == "test_very_long_method"
        assert smells[0].details['line_count'] > 50
        assert smells[0].details['threshold'] == 50
    
    def test_short_test_not_detected(self, sample_config):
        """Test that short tests are not detected."""
        detector = LongTestDetector(sample_config)
        
        code = """
def test_short():
    result = 2 + 2
    assert result == 4
"""
        tree = ast.parse(code)
        smells = detector.detect("test.py", tree)
        
        assert len(smells) == 0
    
    def test_configurable_threshold(self, sample_config):
        """Test that threshold is configurable."""
        # Set lower threshold
        config = sample_config.copy()
        config['long_test_threshold'] = 5
        detector = LongTestDetector(config)
        
        code = """
def test_medium():
    x = 1
    y = 2
    z = 3
    result = x + y + z
    assert result == 6
"""
        tree = ast.parse(code)
        smells = detector.detect("test.py", tree)
        
        assert len(smells) == 1
        assert smells[0].method_name == "test_medium"
    
    def test_severity_calculation_low(self, sample_config):
        """Test severity calculation for slightly over threshold."""
        config = sample_config.copy()
        config['long_test_threshold'] = 10
        detector = LongTestDetector(config)
        
        # Create a test with ~12 lines (1.2x threshold)
        lines = ["    x = 1"] * 12
        code = f"def test_example():\n" + "\n".join(lines)
        
        tree = ast.parse(code)
        smells = detector.detect("test.py", tree)
        
        assert len(smells) == 1
        assert smells[0].severity == Severity.LOW
    
    def test_severity_calculation_medium(self, sample_config):
        """Test severity calculation for moderately over threshold."""
        config = sample_config.copy()
        config['long_test_threshold'] = 10
        detector = LongTestDetector(config)
        
        # Create a test with ~18 lines (1.8x threshold)
        lines = ["    x = 1"] * 18
        code = f"def test_example():\n" + "\n".join(lines)
        
        tree = ast.parse(code)
        smells = detector.detect("test.py", tree)
        
        assert len(smells) == 1
        assert smells[0].severity == Severity.MEDIUM
    
    def test_severity_calculation_high(self, sample_config):
        """Test severity calculation for significantly over threshold."""
        config = sample_config.copy()
        config['long_test_threshold'] = 10
        detector = LongTestDetector(config)
        
        # Create a test with ~25 lines (2.5x threshold)
        lines = ["    x = 1"] * 25
        code = f"def test_example():\n" + "\n".join(lines)
        
        tree = ast.parse(code)
        smells = detector.detect("test.py", tree)
        
        assert len(smells) == 1
        assert smells[0].severity == Severity.HIGH
    
    def test_severity_calculation_critical(self, sample_config):
        """Test severity calculation for extremely over threshold."""
        config = sample_config.copy()
        config['long_test_threshold'] = 10
        detector = LongTestDetector(config)
        
        # Create a test with ~35 lines (3.5x threshold)
        lines = ["    x = 1"] * 35
        code = f"def test_example():\n" + "\n".join(lines)
        
        tree = ast.parse(code)
        smells = detector.detect("test.py", tree)
        
        assert len(smells) == 1
        assert smells[0].severity == Severity.CRITICAL
    
    def test_detect_java_long_test(self, sample_config):
        """Test detection in Java code."""
        detector = LongTestDetector(sample_config)
        
        from src.parsers.java_parser import JavaTestMethod
        
        # Create a long Java test method
        long_content = "\n".join([f"        int x{i} = {i};" for i in range(60)])
        
        parsed_data = {
            'content': long_content,
            'lines': long_content.split('\n'),
            'test_methods': [
                JavaTestMethod(
                    name='testLongMethod',
                    line_number=5,
                    content=long_content,
                    annotations=['@Test']
                )
            ]
        }
        
        smells = detector.detect("TestClass.java", parsed_data)
        
        assert len(smells) == 1
        assert smells[0].type == "Long Test"
        assert smells[0].method_name == "testLongMethod"
    
    def test_multiple_long_tests(self, sample_config):
        """Test detection of multiple long tests in one file."""
        config = sample_config.copy()
        config['long_test_threshold'] = 5
        detector = LongTestDetector(config)
        
        code = """
def test_first():
    x1 = 1
    x2 = 2
    x3 = 3
    x4 = 4
    x5 = 5
    assert x1 + x2 + x3 + x4 + x5 == 15

def test_second():
    y1 = 1
    y2 = 2
    y3 = 3
    y4 = 4
    y5 = 5
    assert y1 + y2 + y3 + y4 + y5 == 15

def test_short():
    assert True
"""
        tree = ast.parse(code)
        smells = detector.detect("test.py", tree)
        
        assert len(smells) == 2
        method_names = [s.method_name for s in smells]
        assert "test_first" in method_names
        assert "test_second" in method_names
        assert "test_short" not in method_names
    
    def test_exact_threshold_not_detected(self, sample_config):
        """Test that exactly at threshold is not detected."""
        config = sample_config.copy()
        config['long_test_threshold'] = 5
        detector = LongTestDetector(config)
        
        # Create exactly 5 lines
        code = """
def test_exact():
    x = 1
    y = 2
    z = 3
    assert x + y + z == 6
"""
        tree = ast.parse(code)
        smells = detector.detect("test.py", tree)
        
        # Should not be detected (only > threshold)
        assert len(smells) == 0
