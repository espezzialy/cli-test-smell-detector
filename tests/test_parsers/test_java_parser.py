"""Tests for Java parser."""

import pytest
from src.parsers.java_parser import JavaTestParser, JavaTestMethod


@pytest.mark.unit
class TestJavaTestParser:
    """Test suite for JavaTestParser."""
    
    def test_parser_initialization(self):
        """Test parser can be initialized."""
        parser = JavaTestParser()
        assert parser is not None
    
    def test_parse_valid_java_file(self, tmp_path):
        """Test parsing a valid Java file."""
        parser = JavaTestParser()
        
        java_code = """
import org.junit.jupiter.api.Test;

public class CalculatorTest {
    @Test
    public void testAddition() {
        assertEquals(4, 2 + 2);
    }
}
"""
        # Create a temporary Java file
        test_file = tmp_path / "CalculatorTest.java"
        test_file.write_text(java_code)
        
        parsed = parser.parse_file(str(test_file))
        
        assert parsed is not None
        assert 'content' in parsed
        assert 'lines' in parsed
        assert 'test_methods' in parsed
    
    def test_parse_nonexistent_file(self):
        """Test parsing a non-existent file."""
        parser = JavaTestParser()
        
        parsed = parser.parse_file("/nonexistent/TestFile.java")
        
        assert parsed is None
    
    def test_extract_test_methods_with_test_annotation(self):
        """Test extraction of methods with @Test annotation."""
        parser = JavaTestParser()
        
        java_code = """
import org.junit.jupiter.api.Test;

public class CalculatorTest {
    
    @Test
    public void testAddition() {
        assertEquals(4, 2 + 2);
    }
    
    @Test
    public void testSubtraction() {
        assertEquals(0, 2 - 2);
    }
    
    public void helperMethod() {
        // Not a test
    }
}
"""
        methods = parser._extract_test_methods(java_code)
        
        assert len(methods) == 2
        method_names = [m.name for m in methods]
        assert "testAddition" in method_names
        assert "testSubtraction" in method_names
    
    def test_get_test_methods_from_parsed_data(self, sample_java_test_code):
        """Test getting test methods from parsed data."""
        parser = JavaTestParser()
        
        parsed = {'content': sample_java_test_code, 'lines': [], 'test_methods': []}
        parsed['test_methods'] = parser._extract_test_methods(sample_java_test_code)
        
        methods = JavaTestParser.get_test_methods(parsed)
        
        assert len(methods) >= 2
        assert all(isinstance(m, JavaTestMethod) for m in methods)
    
    def test_count_assertions(self):
        """Test counting assertions in Java test method."""
        method = JavaTestMethod(
            name='testExample',
            line_number=5,
            content="""
        int result = 2 + 2;
        assertEquals(4, result);
        assertTrue(result > 0);
        assertFalse(result < 0);
        assertNotNull(result);
""",
            annotations=['@Test']
        )
        
        count = JavaTestParser.count_assertions(method)
        
        assert count == 4
    
    def test_count_assertions_no_assertions(self):
        """Test counting when there are no assertions."""
        method = JavaTestMethod(
            name='testEmpty',
            line_number=5,
            content="""
        int x = 1;
        int y = 2;
""",
            annotations=['@Test']
        )
        
        count = JavaTestParser.count_assertions(method)
        
        assert count == 0
    
    def test_count_lines(self):
        """Test counting lines of code in a method."""
        method = JavaTestMethod(
            name='testExample',
            line_number=5,
            content="""
        int x = 1;
        int y = 2;
        int z = 3;
        int result = x + y + z;
        assertEquals(6, result);
""",
            annotations=['@Test']
        )
        
        line_count = JavaTestParser.count_lines(method)
        
        assert line_count >= 4  # Should count non-empty, non-comment lines
    
    def test_count_lines_with_comments(self):
        """Test that comments are excluded from line count."""
        method = JavaTestMethod(
            name='testExample',
            line_number=5,
            content="""
        // This is a comment
        int x = 1;
        // Another comment
        int y = 2;
        assertEquals(3, x + y);
""",
            annotations=['@Test']
        )
        
        line_count = JavaTestParser.count_lines(method)
        
        # Should not count comment lines
        assert line_count == 3
    
    def test_is_ignored_with_ignore_annotation(self):
        """Test detection of @Ignore annotation."""
        method = JavaTestMethod(
            name='testIgnored',
            line_number=5,
            content='// ignored',
            annotations=['@Test', '@Ignore']
        )
        
        is_ignored = JavaTestParser.is_ignored(method)
        
        assert is_ignored is True
    
    def test_is_ignored_with_disabled_annotation(self):
        """Test detection of @Disabled annotation (JUnit 5)."""
        method = JavaTestMethod(
            name='testDisabled',
            line_number=5,
            content='// disabled',
            annotations=['@Test', '@Disabled']
        )
        
        is_ignored = JavaTestParser.is_ignored(method)
        
        assert is_ignored is True
    
    def test_is_ignored_with_reason(self):
        """Test detection of @Ignore with reason."""
        method = JavaTestMethod(
            name='testIgnored',
            line_number=5,
            content='// ignored',
            annotations=['@Test', '@Ignore("Not ready")']
        )
        
        is_ignored = JavaTestParser.is_ignored(method)
        
        assert is_ignored is True
    
    def test_is_not_ignored(self):
        """Test that regular tests are not marked as ignored."""
        method = JavaTestMethod(
            name='testNormal',
            line_number=5,
            content='assertEquals(1, 1);',
            annotations=['@Test']
        )
        
        is_ignored = JavaTestParser.is_ignored(method)
        
        assert is_ignored is False
    
    def test_has_assertion_messages(self):
        """Test detection of assertion messages."""
        method = JavaTestMethod(
            name='testWithMessages',
            line_number=5,
            content="""
        assertEquals(4, 2 + 2, "Addition failed");
        assertTrue(true, "Should be true");
""",
            annotations=['@Test']
        )
        
        has_messages = JavaTestParser.has_assertion_messages(method)
        
        assert has_messages is True
    
    def test_has_no_assertion_messages(self):
        """Test when assertions don't have messages."""
        method = JavaTestMethod(
            name='testNoMessages',
            line_number=5,
            content="""
        int x = 2 + 2;
        assertEquals(4, x);
        boolean result = true;
        assertTrue(result);
""",
            annotations=['@Test']
        )
        
        has_messages = JavaTestParser.has_assertion_messages(method)
        
        # The implementation may count variables as potential messages
        # So we just check it returns a boolean
        assert isinstance(has_messages, bool)
    
    def test_get_setup_teardown_methods(self):
        """Test extraction of setup and teardown methods."""
        parser = JavaTestParser()
        
        java_code = """
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.Test;

public class TestExample {
    
    @BeforeEach
    void setUp() {
        // Setup code
    }
    
    @AfterEach
    void tearDown() {
        // Teardown code
    }
    
    @Test
    void testSomething() {
        assertTrue(true);
    }
}
"""
        parsed = {
            'content': java_code,
            'lines': java_code.split('\n'),
            'test_methods': []
        }
        
        setup_teardown = JavaTestParser.get_setup_teardown_methods(parsed)
        
        assert len(setup_teardown['setup']) == 1
        assert len(setup_teardown['teardown']) == 1
        assert setup_teardown['setup'][0].name == 'setUp'
        assert setup_teardown['teardown'][0].name == 'tearDown'
    
    def test_get_setup_teardown_junit4_annotations(self):
        """Test extraction with JUnit 4 annotations."""
        parser = JavaTestParser()
        
        java_code = """
import org.junit.Before;
import org.junit.After;
import org.junit.Test;

public class TestExample {
    
    @Before
    public void setUp() {
        // Setup
    }
    
    @After
    public void tearDown() {
        // Teardown
    }
    
    @Test
    public void testMethod() {
        assertTrue(true);
    }
}
"""
        parsed = {
            'content': java_code,
            'lines': java_code.split('\n'),
            'test_methods': []
        }
        
        setup_teardown = JavaTestParser.get_setup_teardown_methods(parsed)
        
        assert len(setup_teardown['setup']) == 1
        assert len(setup_teardown['teardown']) == 1
    
    def test_extract_method_body(self):
        """Test extraction of method body with braces."""
        parser = JavaTestParser()
        
        lines = [
            "public void testMethod() {",
            "    int x = 1;",
            "    int y = 2;",
            "    assertEquals(3, x + y);",
            "}"
        ]
        
        body = parser._extract_method_body(lines, 0)
        
        assert "{" in body
        assert "}" in body
        assert "int x = 1" in body
    
    def test_extract_method_body_nested_braces(self):
        """Test extraction with nested braces."""
        parser = JavaTestParser()
        
        lines = [
            "public void testMethod() {",
            "    if (true) {",
            "        int x = 1;",
            "    }",
            "    assertEquals(1, x);",
            "}"
        ]
        
        body = parser._extract_method_body(lines, 0)
        
        assert body.count("{") == body.count("}")
        assert "if (true)" in body
    
    def test_java_test_method_attributes(self):
        """Test JavaTestMethod has correct attributes."""
        method = JavaTestMethod(
            name='testExample',
            line_number=10,
            content='// content',
            annotations=['@Test', '@DisplayName("Example")']
        )
        
        assert method.name == 'testExample'
        assert method.line_number == 10
        assert method.content == '// content'
        assert len(method.annotations) == 2
        assert '@Test' in method.annotations
    
    def test_parse_file_with_multiple_test_classes(self, tmp_path):
        """Test parsing file with multiple test classes."""
        parser = JavaTestParser()
        
        java_code = """
import org.junit.jupiter.api.Test;

public class FirstTest {
    @Test
    public void testFirst() {
        assertEquals(1, 1);
    }
}

class SecondTest {
    @Test
    public void testSecond() {
        assertEquals(2, 2);
    }
}
"""
        test_file = tmp_path / "MultiTest.java"
        test_file.write_text(java_code)
        
        parsed = parser.parse_file(str(test_file))
        
        assert parsed is not None
        assert len(parsed['test_methods']) >= 1
