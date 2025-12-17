"""Shared fixtures for test suite."""

import pytest
import tempfile
import shutil
from pathlib import Path


@pytest.fixture
def sample_python_test_code():
    """Sample Python test code with various test smells."""
    return """
import unittest
import pytest

class TestCalculator(unittest.TestCase):
    
    def test_multiple_assertions_no_messages(self):
        '''Test with Assertion Roulette smell.'''
        result = 2 + 2
        assert result == 4
        assert result > 0
        assert result < 10
        assert result != 5
        assert isinstance(result, int)
    
    def test_with_messages(self):
        '''Test with assertion messages - no smell.'''
        result = 2 + 2
        assert result == 4, "Addition failed"
        assert result > 0, "Result should be positive"
    
    @pytest.mark.skip(reason="Not implemented yet")
    def test_skipped_test(self):
        '''Ignored test smell.'''
        pass
    
    def test_short_test(self):
        '''Short test - no smell.'''
        assert 1 + 1 == 2
"""


@pytest.fixture
def sample_long_python_test():
    """Sample Python test code with Long Test smell."""
    return """
import unittest

class TestLongMethod(unittest.TestCase):
    
    def test_very_long_method(self):
        '''A very long test method.'''
        # Line 1
        x = 1
        # Line 2
        y = 2
        # Line 3
        z = 3
        # Line 4
        a = 4
        # Line 5
        b = 5
        # Line 6
        c = 6
        # Line 7
        d = 7
        # Line 8
        e = 8
        # Line 9
        f = 9
        # Line 10
        g = 10
        # Line 11
        assert x == 1
        # Line 12
        assert y == 2
        # Line 13
        assert z == 3
        # Line 14
        assert a == 4
        # Line 15
        assert b == 5
        # Line 16
        assert c == 6
        # Line 17
        assert d == 7
        # Line 18
        assert e == 8
        # Line 19
        assert f == 9
        # Line 20
        assert g == 10
        # Line 21
        result = x + y + z + a + b + c + d + e + f + g
        # Line 22
        assert result == 55
        # Line 23
        assert result > 0
        # Line 24
        assert result < 100
        # Line 25
        assert isinstance(result, int)
        # Line 26
        final = result * 2
        # Line 27
        assert final == 110
        # Line 28
        assert final > result
        # Line 29
        assert final < 200
        # Line 30
        more_stuff = final + 10
        # Line 31
        assert more_stuff == 120
        # Line 32
        even_more = more_stuff * 2
        # Line 33
        assert even_more == 240
        # Line 34
        last_one = even_more / 2
        # Line 35
        assert last_one == 120
        # Line 36
        another = last_one + 50
        # Line 37
        assert another == 170
        # Line 38
        yet_another = another * 3
        # Line 39
        assert yet_another == 510
        # Line 40
        final_result = yet_another / 10
        # Line 41
        assert final_result == 51
        # Line 42
        extra = final_result + 100
        # Line 43
        assert extra == 151
        # Line 44
        more = extra * 2
        # Line 45
        assert more == 302
        # Line 46
        last = more / 2
        # Line 47
        assert last == 151
        # Line 48
        end = last + 1
        # Line 49
        assert end == 152
        # Line 50
        done = end - 1
        # Line 51
        assert done == 151
        # Line 52
        complete = done * 1
        # Line 53
        assert complete == 151
        # Line 54
        finished = complete / 1
        # Line 55
        assert finished == 151
"""


@pytest.fixture
def sample_java_test_code():
    """Sample Java test code with various test smells."""
    return """
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.Disabled;
import static org.junit.jupiter.api.Assertions.*;

public class CalculatorTest {
    
    @Test
    public void testMultipleAssertionsNoMessages() {
        int result = 2 + 2;
        assertEquals(4, result);
        assertTrue(result > 0);
        assertTrue(result < 10);
        assertNotEquals(5, result);
    }
    
    @Test
    public void testWithMessages() {
        int result = 2 + 2;
        assertEquals(4, result, "Addition failed");
        assertTrue(result > 0, "Should be positive");
    }
    
    @Test
    @Disabled("Not implemented yet")
    public void testDisabledTest() {
        // This test is disabled
    }
    
    @Test
    public void testShortTest() {
        assertEquals(2, 1 + 1);
    }
}
"""


@pytest.fixture
def sample_config():
    """Sample configuration for tests."""
    return {
        'assertion_roulette_threshold': 3,
        'long_test_threshold': 50,
        'duplication_threshold': 0.8,
        'log_level': 'INFO'
    }


@pytest.fixture
def temp_test_project(tmp_path, sample_python_test_code):
    """Create a temporary test project structure."""
    # Create project structure
    project_dir = tmp_path / "test_project"
    tests_dir = project_dir / "tests"
    tests_dir.mkdir(parents=True)
    
    # Write test file
    test_file = tests_dir / "test_sample.py"
    test_file.write_text(sample_python_test_code)
    
    # Write another test file
    test_file2 = tests_dir / "test_another.py"
    test_file2.write_text("""
def test_simple():
    assert True
""")
    
    return project_dir


@pytest.fixture
def temp_java_project(tmp_path, sample_java_test_code):
    """Create a temporary Java test project structure."""
    project_dir = tmp_path / "java_project"
    tests_dir = project_dir / "src" / "test" / "java"
    tests_dir.mkdir(parents=True)
    
    # Write test file
    test_file = tests_dir / "CalculatorTest.java"
    test_file.write_text(sample_java_test_code)
    
    return project_dir


@pytest.fixture
def mock_test_smell():
    """Create a mock TestSmell object."""
    from src.core.detector import TestSmell, Severity
    
    return TestSmell(
        type="Test Smell Example",
        file_path="/path/to/test.py",
        line_number=10,
        severity=Severity.MEDIUM,
        description="This is a test smell",
        suggestion="Fix the test smell",
        method_name="test_example",
        details={'key': 'value'}
    )


@pytest.fixture
def sample_duplicate_code():
    """Sample Python test code with duplication."""
    return """
import unittest

class TestDuplication(unittest.TestCase):
    
    def setUp(self):
        self.connection = create_connection()
        self.database = initialize_database()
        self.user = create_test_user()
        self.config = load_config()
    
    def tearDown(self):
        self.connection.close()
        self.database.cleanup()
        self.user.delete()
        self.config.reset()
    
    def test_first(self):
        # Duplicate setup
        connection = create_connection()
        database = initialize_database()
        user = create_test_user()
        config = load_config()
        
        assert user is not None
        
        # Duplicate teardown
        connection.close()
        database.cleanup()
        user.delete()
        config.reset()
    
    def test_second(self):
        # Duplicate setup again
        connection = create_connection()
        database = initialize_database()
        user = create_test_user()
        config = load_config()
        
        assert database is not None
        
        # Duplicate teardown again
        connection.close()
        database.cleanup()
        user.delete()
        config.reset()
"""
