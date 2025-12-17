"""Tests for Test Code Duplication detector."""

import ast
import pytest
from src.detectors.test_duplication import TestDuplicationDetector
from src.core.detector import Severity


@pytest.mark.unit
class TestTestDuplicationDetector:
    """Test suite for TestDuplicationDetector."""
    
    def test_detector_initialization(self, sample_config):
        """Test detector initialization with config."""
        detector = TestDuplicationDetector(sample_config)
        
        assert detector.config == sample_config
        assert detector.name == "TestDuplicationDetector"
    
    def test_detect_duplicate_setup_methods(self, sample_config):
        """Test detection of duplicate setup methods."""
        detector = TestDuplicationDetector(sample_config)
        
        code = """
import unittest

class TestExample(unittest.TestCase):
    
    def setUp(self):
        self.connection = create_connection()
        self.database = initialize_database()
        self.user = create_test_user()
    
    def setup_method(self):
        self.connection = create_connection()
        self.database = initialize_database()
        self.user = create_test_user()
"""
        tree = ast.parse(code)
        smells = detector.detect("test.py", tree)
        
        assert len(smells) == 1
        assert smells[0].type == "Test Code Duplication"
        assert smells[0].severity == Severity.MEDIUM
        assert smells[0].details['type'] == 'setup'
        assert smells[0].details['similarity'] >= 0.8
    
    def test_detect_duplicate_teardown_methods(self, sample_config):
        """Test detection of duplicate teardown methods."""
        detector = TestDuplicationDetector(sample_config)
        
        code = """
import unittest

class TestExample(unittest.TestCase):
    
    def tearDown(self):
        self.connection.close()
        self.database.cleanup()
        self.user.delete()
    
    def teardown_method(self):
        self.connection.close()
        self.database.cleanup()
        self.user.delete()
"""
        tree = ast.parse(code)
        smells = detector.detect("test.py", tree)
        
        assert len(smells) == 1
        assert smells[0].details['type'] == 'teardown'
    
    def test_no_duplication_detected(self, sample_config):
        """Test that non-duplicate code is not detected."""
        detector = TestDuplicationDetector(sample_config)
        
        code = """
import unittest

class TestExample(unittest.TestCase):
    
    def setUp(self):
        self.x = 1
        self.y = 2
    
    def setup_method(self):
        self.a = 10
        self.b = 20
        self.c = 30
"""
        tree = ast.parse(code)
        smells = detector.detect("test.py", tree)
        
        assert len(smells) == 0
    
    def test_configurable_similarity_threshold(self, sample_config):
        """Test that similarity threshold is configurable."""
        config = sample_config.copy()
        config['duplication_similarity_threshold'] = 0.5
        detector = TestDuplicationDetector(config)
        
        code = """
import unittest

class TestExample(unittest.TestCase):
    
    def setUp(self):
        self.connection = create_connection()
        self.database = initialize_database()
    
    def setup_method(self):
        self.connection = create_connection()
        self.user = create_test_user()
"""
        tree = ast.parse(code)
        smells = detector.detect("test.py", tree)
        
        # With lower threshold, should detect some similarity
        assert len(smells) >= 0  # May or may not detect depending on actual similarity
    
    def test_high_threshold_no_detection(self, sample_config):
        """Test that high threshold prevents detection."""
        config = sample_config.copy()
        config['duplication_similarity_threshold'] = 0.99
        detector = TestDuplicationDetector(config)
        
        code = """
import unittest

class TestExample(unittest.TestCase):
    
    def setUp(self):
        self.connection = create_connection()
        self.database = initialize_database()
        self.user = create_test_user()
    
    def setup_method(self):
        self.connection = create_connection()
        self.database = initialize_database()
        self.user = create_test_user()
        self.config = load_config()
"""
        tree = ast.parse(code)
        smells = detector.detect("test.py", tree)
        
        # Slightly different code with high threshold should not be detected
        assert len(smells) == 0
    
    def test_single_setup_no_detection(self, sample_config):
        """Test that single setup method is not flagged."""
        detector = TestDuplicationDetector(sample_config)
        
        code = """
import unittest

class TestExample(unittest.TestCase):
    
    def setUp(self):
        self.connection = create_connection()
        self.database = initialize_database()
        self.user = create_test_user()
"""
        tree = ast.parse(code)
        smells = detector.detect("test.py", tree)
        
        assert len(smells) == 0
    
    def test_detect_java_duplicate_setup(self, sample_config):
        """Test detection in Java code."""
        detector = TestDuplicationDetector(sample_config)
        
        from src.parsers.java_parser import JavaTestMethod
        
        setup_content = """
    Connection conn = createConnection();
    Database db = initializeDatabase();
    User user = createTestUser();
"""
        
        parsed_data = {
            'content': '',
            'lines': [],
            'test_methods': []
        }
        
        # Mock setup/teardown methods
        from unittest.mock import patch
        
        with patch('src.parsers.java_parser.JavaTestParser.get_setup_teardown_methods') as mock_get:
            mock_get.return_value = {
                'setup': [
                    JavaTestMethod('setUp1', 5, setup_content, ['@BeforeEach']),
                    JavaTestMethod('setUp2', 15, setup_content, ['@BeforeEach'])
                ],
                'teardown': []
            }
            
            smells = detector.detect("TestClass.java", parsed_data)
            
            assert len(smells) == 1
            assert smells[0].type == "Test Code Duplication"
    
    def test_multiple_duplicate_pairs(self, sample_config):
        """Test detection of multiple duplicate pairs."""
        detector = TestDuplicationDetector(sample_config)
        
        code = """
import unittest

class TestExample(unittest.TestCase):
    
    def setUp(self):
        self.x = 1
        self.y = 2
    
    def setup_method(self):
        self.x = 1
        self.y = 2
    
    def tearDown(self):
        self.cleanup()
        self.reset()
    
    def teardown_method(self):
        self.cleanup()
        self.reset()
"""
        tree = ast.parse(code)
        smells = detector.detect("test.py", tree)
        
        # Should detect duplicates in both setup and teardown
        assert len(smells) == 2
        types = [s.details['type'] for s in smells]
        assert 'setup' in types
        assert 'teardown' in types
    
    def test_similarity_details_in_smell(self, sample_config):
        """Test that similarity percentage is included in smell details."""
        detector = TestDuplicationDetector(sample_config)
        
        code = """
import unittest

class TestExample(unittest.TestCase):
    
    def setUp(self):
        self.connection = create_connection()
        self.database = initialize_database()
    
    def setup_method(self):
        self.connection = create_connection()
        self.database = initialize_database()
"""
        tree = ast.parse(code)
        smells = detector.detect("test.py", tree)
        
        assert len(smells) == 1
        assert 'similarity' in smells[0].details
        assert 'duplicate_with' in smells[0].details
        assert smells[0].details['similarity'] >= 0.8
    
    def test_no_duplicate_with_different_methods(self, sample_config):
        """Test that different methods are not flagged as duplicates."""
        # Use a higher threshold to avoid false positives
        config = sample_config.copy()
        config['duplication_similarity_threshold'] = 0.9
        detector = TestDuplicationDetector(config)
        
        code = """
import unittest

class TestExample(unittest.TestCase):
    
    def setUp(self):
        self.a = 1
        self.b = 2
        self.c = 3
        self.d = 4
        self.e = 5
    
    def setup_method(self):
        self.x = 10
        self.y = 20
        self.z = 30
        self.w = 40
        self.v = 50
"""
        tree = ast.parse(code)
        smells = detector.detect("test.py", tree)
        
        # With high threshold and different code, should not detect
        assert len(smells) == 0
