"""Parser for Java test files."""

import re
import logging
from typing import Optional, List, Dict, Any
from pathlib import Path

logger = logging.getLogger(__name__)


class JavaTestMethod:
    """Represents a Java test method."""
    
    def __init__(self, name: str, line_number: int, content: str, annotations: List[str]):
        self.name = name
        self.line_number = line_number
        self.content = content
        self.annotations = annotations


class JavaTestParser:
    """Parser for Java test files using regex patterns."""
    
    # Regex patterns
    TEST_METHOD_PATTERN = r'@Test.*?\s+(public|private|protected)?\s+void\s+(\w+)\s*\([^)]*\)\s*\{'
    ANNOTATION_PATTERN = r'@(\w+)(?:\([^)]*\))?'
    ASSERTION_PATTERN = r'assert\w+\s*\('
    
    def parse_file(self, file_path: str) -> Optional[Dict[str, Any]]:
        """
        Parse a Java file and extract test information.
        
        Args:
            file_path: Path to the Java file
            
        Returns:
            Dictionary with parsed information or None if parsing fails
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            return {
                'content': content,
                'lines': content.split('\n'),
                'test_methods': self._extract_test_methods(content)
            }
            
        except Exception as e:
            logger.error(f"Error parsing {file_path}: {e}")
            return None
    
    def _extract_test_methods(self, content: str) -> List[JavaTestMethod]:
        """Extract test methods from Java content."""
        methods = []
        lines = content.split('\n')
        
        i = 0
        while i < len(lines):
            line = lines[i]
            
            # Check for @Test annotation
            if '@Test' in line or re.search(r'@Test', line):
                # Collect annotations
                annotations = []
                j = i
                while j < len(lines) and (
                    lines[j].strip().startswith('@') or 
                    lines[j].strip() == ''
                ):
                    if lines[j].strip().startswith('@'):
                        annotations.append(lines[j].strip())
                    j += 1
                
                # Find method definition
                method_line = j
                if method_line < len(lines):
                    method_match = re.search(
                        r'(public|private|protected)?\s+void\s+(\w+)\s*\(',
                        lines[method_line]
                    )
                    
                    if method_match:
                        method_name = method_match.group(2)
                        method_content = self._extract_method_body(lines, method_line)
                        
                        methods.append(JavaTestMethod(
                            name=method_name,
                            line_number=i + 1,
                            content=method_content,
                            annotations=annotations
                        ))
                
                i = j + 1
            else:
                i += 1
        
        return methods
    
    def _extract_method_body(self, lines: List[str], start_line: int) -> str:
        """Extract the body of a method."""
        body_lines = []
        brace_count = 0
        started = False
        
        for i in range(start_line, len(lines)):
            line = lines[i]
            
            if '{' in line:
                brace_count += line.count('{')
                started = True
            if '}' in line:
                brace_count -= line.count('}')
            
            if started:
                body_lines.append(line)
            
            if started and brace_count == 0:
                break
        
        return '\n'.join(body_lines)
    
    @staticmethod
    def get_test_methods(parsed_data: Dict[str, Any]) -> List[JavaTestMethod]:
        """Get test methods from parsed data."""
        return parsed_data.get('test_methods', [])
    
    @staticmethod
    def count_assertions(method: JavaTestMethod) -> int:
        """Count assertions in a Java test method."""
        return len(re.findall(JavaTestParser.ASSERTION_PATTERN, method.content))
    
    @staticmethod
    def count_lines(method: JavaTestMethod) -> int:
        """Count lines of code in a method."""
        lines = [l for l in method.content.split('\n') if l.strip() and not l.strip().startswith('//')]
        return len(lines)
    
    @staticmethod
    def is_ignored(method: JavaTestMethod) -> bool:
        """Check if test method is ignored."""
        ignore_annotations = ['@Ignore', '@Disabled', '@Disabled(', '@Ignore(']
        return any(any(ignore in ann for ignore in ignore_annotations) 
                   for ann in method.annotations)
    
    @staticmethod
    def has_assertion_messages(method: JavaTestMethod) -> bool:
        """Check if assertions have messages (simplified check)."""
        # Look for assertions with string literals (messages)
        assertions = re.findall(r'assert\w+\s*\(([^)]+)\)', method.content)
        
        messages_found = 0
        for assertion in assertions:
            # Check if has multiple arguments (likely includes message)
            if assertion.count(',') >= 1:
                messages_found += 1
        
        return messages_found > 0 if assertions else True
    
    @staticmethod
    def get_setup_teardown_methods(parsed_data: Dict[str, Any]) -> Dict[str, List[JavaTestMethod]]:
        """Extract setup and teardown methods."""
        content = parsed_data.get('content', '')
        lines = parsed_data.get('lines', [])
        
        setup_methods = []
        teardown_methods = []
        
        # Look for @BeforeEach, @BeforeAll, @AfterEach, @AfterAll
        for i, line in enumerate(lines):
            if '@BeforeEach' in line or '@BeforeAll' in line or '@Before' in line:
                # Find method name
                for j in range(i + 1, min(i + 5, len(lines))):
                    method_match = re.search(r'void\s+(\w+)\s*\(', lines[j])
                    if method_match:
                        method_name = method_match.group(1)
                        method_content = JavaTestParser._extract_method_body_static(lines, j)
                        setup_methods.append(JavaTestMethod(
                            name=method_name,
                            line_number=i + 1,
                            content=method_content,
                            annotations=[line.strip()]
                        ))
                        break
            
            elif '@AfterEach' in line or '@AfterAll' in line or '@After' in line:
                for j in range(i + 1, min(i + 5, len(lines))):
                    method_match = re.search(r'void\s+(\w+)\s*\(', lines[j])
                    if method_match:
                        method_name = method_match.group(1)
                        method_content = JavaTestParser._extract_method_body_static(lines, j)
                        teardown_methods.append(JavaTestMethod(
                            name=method_name,
                            line_number=i + 1,
                            content=method_content,
                            annotations=[line.strip()]
                        ))
                        break
        
        return {
            'setup': setup_methods,
            'teardown': teardown_methods
        }
    
    @staticmethod
    def _extract_method_body_static(lines: List[str], start_line: int) -> str:
        """Static version of extract_method_body."""
        body_lines = []
        brace_count = 0
        started = False
        
        for i in range(start_line, len(lines)):
            line = lines[i]
            
            if '{' in line:
                brace_count += line.count('{')
                started = True
            if '}' in line:
                brace_count -= line.count('}')
            
            if started:
                body_lines.append(line)
            
            if started and brace_count == 0:
                break
        
        return '\n'.join(body_lines)
