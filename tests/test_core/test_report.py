"""Tests for report generation."""

import json
import pytest
from pathlib import Path
from src.core.report import ReportGenerator, generate_reports
from src.core.detector import TestSmell, Severity


@pytest.mark.unit
class TestReportGenerator:
    """Test suite for ReportGenerator."""
    
    @pytest.fixture
    def sample_results(self, mock_test_smell):
        """Sample analysis results."""
        return {
            'project_path': '/path/to/project',
            'language': 'python',
            'total_files': 5,
            'total_smells': 3,
            'smells': [
                mock_test_smell,
                TestSmell(
                    type="Long Test",
                    file_path="/path/to/test.py",
                    line_number=20,
                    severity=Severity.HIGH,
                    description="Test is too long",
                    suggestion="Break it up",
                    method_name="test_long",
                    details={'line_count': 100}
                ),
                TestSmell(
                    type="Ignored Test",
                    file_path="/path/to/other.py",
                    line_number=30,
                    severity=Severity.CRITICAL,
                    description="Test is ignored",
                    suggestion="Fix or remove",
                    method_name="test_ignored"
                )
            ],
            'statistics': {
                'by_type': {
                    'Test Smell Example': 1,
                    'Long Test': 1,
                    'Ignored Test': 1
                },
                'by_severity': {
                    'medium': 1,
                    'high': 1,
                    'critical': 1
                },
                'by_file': {
                    '/path/to/test.py': 2,
                    '/path/to/other.py': 1
                }
            }
        }
    
    @pytest.fixture
    def empty_results(self):
        """Empty analysis results."""
        return {
            'project_path': '/path/to/project',
            'language': 'python',
            'total_files': 5,
            'total_smells': 0,
            'smells': [],
            'statistics': {
                'by_type': {},
                'by_severity': {},
                'by_file': {}
            }
        }
    
    def test_report_generator_initialization(self, sample_results):
        """Test report generator initialization."""
        generator = ReportGenerator(sample_results)
        
        assert generator.results == sample_results
        assert generator.timestamp is not None
    
    def test_generate_markdown_creates_file(self, sample_results, tmp_path):
        """Test that Markdown report is created."""
        generator = ReportGenerator(sample_results)
        output_path = tmp_path / "report.md"
        
        generator.generate_markdown(str(output_path))
        
        assert output_path.exists()
        assert output_path.is_file()
    
    def test_generate_markdown_content(self, sample_results, tmp_path):
        """Test Markdown content is correct."""
        generator = ReportGenerator(sample_results)
        output_path = tmp_path / "report.md"
        
        generator.generate_markdown(str(output_path))
        
        content = output_path.read_text()
        
        # Check for required sections
        assert "# Test Smell Detection Report" in content
        assert "## 📊 Summary" in content
        assert "## 📈 Test Smells by Type" in content
        assert "## 🚨 Test Smells by Severity" in content
        assert "## 📁 Files with Most Test Smells" in content
        assert "## 🔍 Detailed Findings" in content
        assert "## 💡 Recommendations" in content
        
        # Check for specific values
        assert "Total Test Files: 5" in content or "**Total Test Files:** 5" in content
        assert "Total Test Smells Found: 3" in content or "**Total Test Smells Found:** 3" in content
        assert "PYTHON" in content
    
    def test_generate_markdown_empty_results(self, empty_results, tmp_path):
        """Test Markdown generation with no smells."""
        generator = ReportGenerator(empty_results)
        output_path = tmp_path / "report.md"
        
        generator.generate_markdown(str(output_path))
        
        content = output_path.read_text()
        
        assert "No test smells detected" in content or "✅" in content
        assert "Great job" in content or "no test smells" in content.lower()
    
    def test_generate_json_creates_file(self, sample_results, tmp_path):
        """Test that JSON report is created."""
        generator = ReportGenerator(sample_results)
        output_path = tmp_path / "report.json"
        
        generator.generate_json(str(output_path))
        
        assert output_path.exists()
        assert output_path.is_file()
    
    def test_generate_json_content(self, sample_results, tmp_path):
        """Test JSON content is correct."""
        generator = ReportGenerator(sample_results)
        output_path = tmp_path / "report.json"
        
        generator.generate_json(str(output_path))
        
        with open(output_path) as f:
            data = json.load(f)
        
        # Check structure
        assert 'metadata' in data
        assert 'statistics' in data
        assert 'smells' in data
        
        # Check metadata
        assert data['metadata']['project_path'] == '/path/to/project'
        assert data['metadata']['language'] == 'python'
        assert data['metadata']['total_files'] == 5
        assert data['metadata']['total_smells'] == 3
        
        # Check smells
        assert len(data['smells']) == 3
        assert all('type' in smell for smell in data['smells'])
        assert all('severity' in smell for smell in data['smells'])
    
    def test_generate_json_empty_results(self, empty_results, tmp_path):
        """Test JSON generation with no smells."""
        generator = ReportGenerator(empty_results)
        output_path = tmp_path / "report.json"
        
        generator.generate_json(str(output_path))
        
        with open(output_path) as f:
            data = json.load(f)
        
        assert data['metadata']['total_smells'] == 0
        assert len(data['smells']) == 0
    
    def test_severity_emoji_mapping(self, sample_results):
        """Test severity emoji mapping."""
        generator = ReportGenerator(sample_results)
        
        assert generator._get_severity_emoji('critical') == '🔴'
        assert generator._get_severity_emoji('high') == '🟠'
        assert generator._get_severity_emoji('medium') == '🟡'
        assert generator._get_severity_emoji('low') == '🟢'
        assert generator._get_severity_emoji('unknown') == '⚪'
    
    def test_format_details(self, sample_results):
        """Test details formatting."""
        generator = ReportGenerator(sample_results)
        
        details = {'key1': 'value1', 'key2': 42}
        formatted = generator._format_details(details)
        
        assert 'key1: value1' in formatted
        assert 'key2: 42' in formatted
    
    def test_generate_recommendations_no_smells(self, empty_results):
        """Test recommendations generation with no smells."""
        generator = ReportGenerator(empty_results)
        
        recommendations = generator._generate_recommendations([], empty_results['statistics'])
        
        assert "Great job" in recommendations or "No test smells" in recommendations
    
    def test_generate_recommendations_with_smells(self, sample_results):
        """Test recommendations generation with smells."""
        generator = ReportGenerator(sample_results)
        
        recommendations = generator._generate_recommendations(
            sample_results['smells'],
            sample_results['statistics']
        )
        
        assert "Priority" in recommendations or "Critical" in recommendations
        assert "Best Practices" in recommendations
    
    def test_generate_recommendations_critical_severity(self, sample_results):
        """Test recommendations mention critical issues."""
        generator = ReportGenerator(sample_results)
        
        recommendations = generator._generate_recommendations(
            sample_results['smells'],
            sample_results['statistics']
        )
        
        assert "critical" in recommendations.lower()
    
    def test_build_markdown_includes_all_smells(self, sample_results):
        """Test that all smells are included in markdown."""
        generator = ReportGenerator(sample_results)
        
        content = generator._build_markdown_content()
        
        for smell in sample_results['smells']:
            assert smell.type in content
            assert smell.method_name in content
    
    def test_build_json_includes_all_smells(self, sample_results):
        """Test that all smells are included in JSON."""
        generator = ReportGenerator(sample_results)
        
        data = generator._build_json_data()
        
        assert len(data['smells']) == len(sample_results['smells'])
    
    def test_markdown_tables_format(self, sample_results, tmp_path):
        """Test that markdown tables are properly formatted."""
        generator = ReportGenerator(sample_results)
        output_path = tmp_path / "report.md"
        
        generator.generate_markdown(str(output_path))
        
        content = output_path.read_text()
        
        # Check for table markers
        assert "|" in content
        assert "---" in content
    
    def test_json_is_valid(self, sample_results, tmp_path):
        """Test that generated JSON is valid."""
        generator = ReportGenerator(sample_results)
        output_path = tmp_path / "report.json"
        
        generator.generate_json(str(output_path))
        
        # Should not raise an exception
        with open(output_path) as f:
            data = json.load(f)
        
        assert isinstance(data, dict)


@pytest.mark.unit
class TestGenerateReports:
    """Test suite for generate_reports function."""
    
    def test_generate_reports_both_formats(self, sample_results, tmp_path):
        """Test generating both Markdown and JSON reports."""
        output_path = tmp_path / "report"
        
        generate_reports(sample_results, str(output_path), format_type="both")
        
        md_path = tmp_path / "report.md"
        json_path = tmp_path / "report.json"
        
        assert md_path.exists()
        assert json_path.exists()
    
    def test_generate_reports_markdown_only(self, sample_results, tmp_path):
        """Test generating Markdown report only."""
        output_path = tmp_path / "report"
        
        generate_reports(sample_results, str(output_path), format_type="markdown")
        
        md_path = tmp_path / "report.md"
        json_path = tmp_path / "report.json"
        
        assert md_path.exists()
        assert not json_path.exists()
    
    def test_generate_reports_json_only(self, sample_results, tmp_path):
        """Test generating JSON report only."""
        output_path = tmp_path / "report"
        
        generate_reports(sample_results, str(output_path), format_type="json")
        
        md_path = tmp_path / "report.md"
        json_path = tmp_path / "report.json"
        
        assert not md_path.exists()
        assert json_path.exists()
    
    def test_generate_reports_with_extension(self, sample_results, tmp_path):
        """Test generating reports with file extension in path."""
        md_path = tmp_path / "report.md"
        
        generate_reports(sample_results, str(md_path), format_type="markdown")
        
        assert md_path.exists()
    
    @pytest.fixture
    def sample_results(self, mock_test_smell):
        """Sample analysis results."""
        return {
            'project_path': '/path/to/project',
            'language': 'python',
            'total_files': 5,
            'total_smells': 1,
            'smells': [mock_test_smell],
            'statistics': {
                'by_type': {'Test Smell Example': 1},
                'by_severity': {'medium': 1},
                'by_file': {'/path/to/test.py': 1}
            }
        }
