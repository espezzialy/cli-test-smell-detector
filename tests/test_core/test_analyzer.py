"""Tests for TestSmellAnalyzer."""

import pytest
from pathlib import Path
from src.core.analyzer import TestSmellAnalyzer
from src.core.detector import TestSmell, Severity


@pytest.mark.unit
class TestTestSmellAnalyzer:
    """Test suite for TestSmellAnalyzer."""
    
    def test_analyzer_initialization_python(self, sample_config):
        """Test analyzer initialization for Python."""
        analyzer = TestSmellAnalyzer(sample_config, language="python")
        
        assert analyzer.config == sample_config
        assert analyzer.language == "python"
        assert analyzer.parser is not None
        assert len(analyzer.detectors) == 4
    
    def test_analyzer_initialization_java(self, sample_config):
        """Test analyzer initialization for Java."""
        analyzer = TestSmellAnalyzer(sample_config, language="java")
        
        assert analyzer.language == "java"
        assert analyzer.parser is not None
    
    def test_analyzer_initialization_unsupported_language(self, sample_config):
        """Test that unsupported language raises error."""
        with pytest.raises(ValueError, match="Unsupported language"):
            TestSmellAnalyzer(sample_config, language="ruby")
    
    def test_discover_test_files_python(self, temp_test_project, sample_config):
        """Test discovery of Python test files."""
        analyzer = TestSmellAnalyzer(sample_config, language="python")
        
        test_files = analyzer.discover_test_files(str(temp_test_project))
        
        assert len(test_files) >= 2
        assert all(f.endswith('.py') for f in test_files)
        assert any('test_sample.py' in f for f in test_files)
        assert any('test_another.py' in f for f in test_files)
    
    def test_discover_test_files_java(self, temp_java_project, sample_config):
        """Test discovery of Java test files."""
        analyzer = TestSmellAnalyzer(sample_config, language="java")
        
        test_files = analyzer.discover_test_files(str(temp_java_project))
        
        assert len(test_files) >= 1
        assert all(f.endswith('.java') for f in test_files)
        assert any('CalculatorTest.java' in f for f in test_files)
    
    def test_discover_test_files_nonexistent_path(self, sample_config):
        """Test discovery with non-existent path."""
        analyzer = TestSmellAnalyzer(sample_config, language="python")
        
        test_files = analyzer.discover_test_files("/nonexistent/path")
        
        assert len(test_files) == 0
    
    def test_analyze_file_python(self, temp_test_project, sample_config):
        """Test analyzing a single Python file."""
        analyzer = TestSmellAnalyzer(sample_config, language="python")
        
        test_files = analyzer.discover_test_files(str(temp_test_project))
        test_file = [f for f in test_files if 'test_sample.py' in f][0]
        
        smells = analyzer.analyze_file(test_file)
        
        assert isinstance(smells, list)
        # Should detect at least some smells from the sample code
        assert all(isinstance(s, TestSmell) for s in smells)
    
    def test_analyze_file_with_parse_error(self, tmp_path, sample_config):
        """Test analyzing a file with parse errors."""
        analyzer = TestSmellAnalyzer(sample_config, language="python")
        
        # Create a file with syntax error
        bad_file = tmp_path / "test_bad.py"
        bad_file.write_text("def test_bad(\n    assert True")
        
        smells = analyzer.analyze_file(str(bad_file))
        
        assert len(smells) == 0  # Should return empty list on parse error
    
    def test_analyze_project(self, temp_test_project, sample_config):
        """Test analyzing entire project."""
        analyzer = TestSmellAnalyzer(sample_config, language="python")
        
        results = analyzer.analyze_project(str(temp_test_project))
        
        assert 'project_path' in results
        assert 'language' in results
        assert 'total_files' in results
        assert 'total_smells' in results
        assert 'smells' in results
        assert 'statistics' in results
        
        assert results['language'] == 'python'
        assert results['total_files'] >= 2
        assert isinstance(results['smells'], list)
    
    def test_analyze_project_statistics(self, temp_test_project, sample_config):
        """Test that statistics are calculated correctly."""
        analyzer = TestSmellAnalyzer(sample_config, language="python")
        
        results = analyzer.analyze_project(str(temp_test_project))
        stats = results['statistics']
        
        assert 'by_type' in stats
        assert 'by_severity' in stats
        assert 'by_file' in stats
        
        assert isinstance(stats['by_type'], dict)
        assert isinstance(stats['by_severity'], dict)
        assert isinstance(stats['by_file'], dict)
    
    def test_calculate_statistics_empty(self, sample_config):
        """Test statistics calculation with no smells."""
        analyzer = TestSmellAnalyzer(sample_config, language="python")
        
        stats = analyzer._calculate_statistics([])
        
        assert stats['by_type'] == {}
        assert stats['by_severity'] == {}
        assert stats['by_file'] == {}
    
    def test_calculate_statistics_with_smells(self, sample_config, mock_test_smell):
        """Test statistics calculation with smells."""
        analyzer = TestSmellAnalyzer(sample_config, language="python")
        
        smells = [
            mock_test_smell,
            TestSmell(
                type="Test Smell Example",
                file_path="/path/to/test.py",
                line_number=20,
                severity=Severity.HIGH,
                description="Another smell",
                suggestion="Fix it",
                method_name="test_another"
            ),
            TestSmell(
                type="Different Smell",
                file_path="/path/to/other.py",
                line_number=30,
                severity=Severity.MEDIUM,
                description="Different smell",
                suggestion="Fix it too",
                method_name="test_different"
            )
        ]
        
        stats = analyzer._calculate_statistics(smells)
        
        assert stats['by_type']['Test Smell Example'] == 2
        assert stats['by_type']['Different Smell'] == 1
        assert stats['by_severity']['medium'] == 2
        assert stats['by_severity']['high'] == 1
        assert stats['by_file']['/path/to/test.py'] == 2
        assert stats['by_file']['/path/to/other.py'] == 1
    
    def test_get_test_patterns_python(self, sample_config):
        """Test getting test file patterns for Python."""
        analyzer = TestSmellAnalyzer(sample_config, language="python")
        
        patterns = analyzer._get_test_patterns()
        
        assert "test_*.py" in patterns
        assert "*_test.py" in patterns
    
    def test_get_test_patterns_java(self, sample_config):
        """Test getting test file patterns for Java."""
        analyzer = TestSmellAnalyzer(sample_config, language="java")
        
        patterns = analyzer._get_test_patterns()
        
        assert "*Test.java" in patterns
        assert "*Tests.java" in patterns
    
    def test_analyzer_uses_all_detectors(self, temp_test_project, sample_config):
        """Test that analyzer uses all configured detectors."""
        analyzer = TestSmellAnalyzer(sample_config, language="python")
        
        # Verify all detectors are initialized
        detector_names = [d.name for d in analyzer.detectors]
        assert "AssertionRouletteDetector" in detector_names
        assert "LongTestDetector" in detector_names
        assert "IgnoredTestDetector" in detector_names
        assert "TestDuplicationDetector" in detector_names
    
    def test_analyzer_handles_detector_errors(self, tmp_path, sample_config):
        """Test that analyzer handles detector errors gracefully."""
        analyzer = TestSmellAnalyzer(sample_config, language="python")
        
        # Create a valid test file
        test_file = tmp_path / "test_valid.py"
        test_file.write_text("""
def test_example():
    assert True
""")
        
        # Mock a detector to raise an error
        original_detect = analyzer.detectors[0].detect
        def error_detect(*args, **kwargs):
            raise Exception("Detector error")
        
        analyzer.detectors[0].detect = error_detect
        
        # Should not crash, should handle the error
        smells = analyzer.analyze_file(str(test_file))
        
        # Restore original
        analyzer.detectors[0].detect = original_detect
        
        # Should return smells from other detectors
        assert isinstance(smells, list)
    
    def test_analyze_project_empty_directory(self, tmp_path, sample_config):
        """Test analyzing an empty directory."""
        analyzer = TestSmellAnalyzer(sample_config, language="python")
        
        empty_dir = tmp_path / "empty"
        empty_dir.mkdir()
        
        results = analyzer.analyze_project(str(empty_dir))
        
        assert results['total_files'] == 0
        assert results['total_smells'] == 0
        assert len(results['smells']) == 0
    
    def test_detector_receives_correct_config(self, sample_config):
        """Test that detectors receive the correct configuration."""
        analyzer = TestSmellAnalyzer(sample_config, language="python")
        
        for detector in analyzer.detectors:
            assert detector.config == sample_config
    
    def test_analyze_multiple_files_aggregates_smells(self, temp_test_project, sample_config):
        """Test that smells from multiple files are aggregated."""
        analyzer = TestSmellAnalyzer(sample_config, language="python")
        
        results = analyzer.analyze_project(str(temp_test_project))
        
        # Should have smells from multiple files
        unique_files = set(smell.file_path for smell in results['smells'])
        # At least one file should have smells
        assert len(unique_files) >= 1
