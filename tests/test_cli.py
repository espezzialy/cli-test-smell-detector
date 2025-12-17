"""Tests for CLI."""

import sys
import pytest
from unittest.mock import patch, MagicMock
from pathlib import Path
from src.cli import parse_arguments, validate_arguments, setup_logging, main


@pytest.mark.unit
class TestCLI:
    """Test suite for CLI functions."""
    
    def test_setup_logging(self):
        """Test logging setup."""
        setup_logging("INFO")
        # Should not raise any exception
        
        setup_logging("DEBUG")
        setup_logging("WARNING")
        setup_logging("ERROR")
    
    def test_setup_logging_invalid_level(self):
        """Test logging setup with invalid level."""
        # Should default to INFO without raising
        setup_logging("INVALID")
    
    def test_parse_arguments_required_args(self):
        """Test parsing with required arguments."""
        test_args = [
            'prog',
            '--path', '/test/path',
            '--language', 'python'
        ]
        
        with patch.object(sys, 'argv', test_args):
            args = parse_arguments()
            
            assert args.path == '/test/path'
            assert args.language == 'python'
    
    def test_parse_arguments_all_args(self):
        """Test parsing with all arguments."""
        test_args = [
            'prog',
            '--path', '/test/path',
            '--language', 'java',
            '--output', 'custom_report',
            '--format', 'json',
            '--config', 'config.yaml',
            '--log-level', 'DEBUG'
        ]
        
        with patch.object(sys, 'argv', test_args):
            args = parse_arguments()
            
            assert args.path == '/test/path'
            assert args.language == 'java'
            assert args.output == 'custom_report'
            assert args.format == 'json'
            assert args.config == 'config.yaml'
            assert args.log_level == 'DEBUG'
    
    def test_parse_arguments_default_values(self):
        """Test parsing with default values."""
        test_args = [
            'prog',
            '--path', '/test/path',
            '--language', 'python'
        ]
        
        with patch.object(sys, 'argv', test_args):
            args = parse_arguments()
            
            assert args.output == 'test_smell_report'
            assert args.format == 'markdown'
            assert args.config is None
            assert args.log_level == 'INFO'
    
    def test_parse_arguments_missing_required(self):
        """Test parsing without required arguments."""
        test_args = ['prog', '--path', '/test/path']
        
        with patch.object(sys, 'argv', test_args):
            with pytest.raises(SystemExit):
                parse_arguments()
    
    def test_parse_arguments_invalid_language(self):
        """Test parsing with invalid language."""
        test_args = [
            'prog',
            '--path', '/test/path',
            '--language', 'ruby'
        ]
        
        with patch.object(sys, 'argv', test_args):
            with pytest.raises(SystemExit):
                parse_arguments()
    
    def test_parse_arguments_invalid_format(self):
        """Test parsing with invalid format."""
        test_args = [
            'prog',
            '--path', '/test/path',
            '--language', 'python',
            '--format', 'xml'
        ]
        
        with patch.object(sys, 'argv', test_args):
            with pytest.raises(SystemExit):
                parse_arguments()
    
    def test_validate_arguments_valid_path(self, temp_test_project):
        """Test validation with valid path."""
        args = MagicMock()
        args.path = str(temp_test_project)
        args.config = None
        
        # Should not raise or exit
        validate_arguments(args)
    
    def test_validate_arguments_nonexistent_path(self):
        """Test validation with non-existent path."""
        args = MagicMock()
        args.path = '/nonexistent/path'
        args.config = None
        
        with pytest.raises(SystemExit):
            validate_arguments(args)
    
    def test_validate_arguments_file_instead_of_dir(self, tmp_path):
        """Test validation with file instead of directory."""
        test_file = tmp_path / "test.txt"
        test_file.write_text("content")
        
        args = MagicMock()
        args.path = str(test_file)
        args.config = None
        
        with pytest.raises(SystemExit):
            validate_arguments(args)
    
    def test_validate_arguments_with_valid_config(self, tmp_path):
        """Test validation with valid config file."""
        config_file = tmp_path / "config.yaml"
        config_file.write_text("key: value")
        
        project_dir = tmp_path / "project"
        project_dir.mkdir()
        
        args = MagicMock()
        args.path = str(project_dir)
        args.config = str(config_file)
        
        # Should not raise
        validate_arguments(args)
    
    def test_validate_arguments_with_missing_config(self, tmp_path):
        """Test validation with missing config file (should warn but not fail)."""
        project_dir = tmp_path / "project"
        project_dir.mkdir()
        
        args = MagicMock()
        args.path = str(project_dir)
        args.config = '/nonexistent/config.yaml'
        
        # Should not raise, just warn
        validate_arguments(args)


@pytest.mark.integration
class TestCLIIntegration:
    """Integration tests for CLI."""
    
    def test_main_successful_analysis(self, temp_test_project, tmp_path):
        """Test main function with successful analysis."""
        output_path = tmp_path / "report"
        
        test_args = [
            'prog',
            '--path', str(temp_test_project),
            '--language', 'python',
            '--output', str(output_path),
            '--format', 'both',
            '--log-level', 'ERROR'
        ]
        
        with patch.object(sys, 'argv', test_args):
            with patch('builtins.print'):  # Suppress print output
                with pytest.raises(SystemExit) as exc_info:
                    main()
                
                # Should exit with code 0 (success)
                assert exc_info.value.code == 0
        
        # Check that reports were generated
        assert (tmp_path / "report.md").exists()
        assert (tmp_path / "report.json").exists()
    
    def test_main_with_nonexistent_path(self):
        """Test main function with non-existent path."""
        test_args = [
            'prog',
            '--path', '/nonexistent/path',
            '--language', 'python',
            '--log-level', 'ERROR'
        ]
        
        with patch.object(sys, 'argv', test_args):
            with pytest.raises(SystemExit) as exc_info:
                main()
            
            # Should exit with error code
            assert exc_info.value.code == 1
    
    def test_main_with_java_project(self, temp_java_project, tmp_path):
        """Test main function with Java project."""
        output_path = tmp_path / "java_report"
        
        test_args = [
            'prog',
            '--path', str(temp_java_project),
            '--language', 'java',
            '--output', str(output_path),
            '--format', 'json',
            '--log-level', 'ERROR'
        ]
        
        with patch.object(sys, 'argv', test_args):
            with patch('builtins.print'):
                with pytest.raises(SystemExit) as exc_info:
                    main()
                
                assert exc_info.value.code == 0
        
        assert (tmp_path / "java_report.json").exists()
    
    def test_main_keyboard_interrupt(self, temp_test_project):
        """Test main function with keyboard interrupt."""
        test_args = [
            'prog',
            '--path', str(temp_test_project),
            '--language', 'python',
            '--log-level', 'ERROR'
        ]
        
        with patch.object(sys, 'argv', test_args):
            with patch('src.core.analyzer.TestSmellAnalyzer.analyze_project') as mock_analyze:
                mock_analyze.side_effect = KeyboardInterrupt()
                
                with pytest.raises(SystemExit) as exc_info:
                    main()
                
                # Should exit with code 130 for keyboard interrupt
                assert exc_info.value.code == 130
    
    def test_main_unexpected_exception(self, temp_test_project):
        """Test main function with unexpected exception."""
        test_args = [
            'prog',
            '--path', str(temp_test_project),
            '--language', 'python',
            '--log-level', 'ERROR'
        ]
        
        with patch.object(sys, 'argv', test_args):
            with patch('src.core.analyzer.TestSmellAnalyzer.analyze_project') as mock_analyze:
                mock_analyze.side_effect = Exception("Unexpected error")
                
                with pytest.raises(SystemExit) as exc_info:
                    main()
                
                # Should exit with error code 1
                assert exc_info.value.code == 1
    
    def test_main_markdown_format_only(self, temp_test_project, tmp_path):
        """Test main with markdown format only."""
        output_path = tmp_path / "report"
        
        test_args = [
            'prog',
            '--path', str(temp_test_project),
            '--language', 'python',
            '--output', str(output_path),
            '--format', 'markdown',
            '--log-level', 'ERROR'
        ]
        
        with patch.object(sys, 'argv', test_args):
            with patch('builtins.print'):
                with pytest.raises(SystemExit):
                    main()
        
        assert (tmp_path / "report.md").exists()
        assert not (tmp_path / "report.json").exists()
    
    def test_main_json_format_only(self, temp_test_project, tmp_path):
        """Test main with JSON format only."""
        output_path = tmp_path / "report"
        
        test_args = [
            'prog',
            '--path', str(temp_test_project),
            '--language', 'python',
            '--output', str(output_path),
            '--format', 'json',
            '--log-level', 'ERROR'
        ]
        
        with patch.object(sys, 'argv', test_args):
            with patch('builtins.print'):
                with pytest.raises(SystemExit):
                    main()
        
        assert not (tmp_path / "report.md").exists()
        assert (tmp_path / "report.json").exists()
    
    def test_main_with_custom_config(self, temp_test_project, tmp_path):
        """Test main with custom config file."""
        config_file = tmp_path / "custom_config.yaml"
        config_file.write_text("""
assertion_roulette_threshold: 2
long_test_threshold: 30
duplication_similarity_threshold: 0.7
log_level: INFO
""")
        
        output_path = tmp_path / "report"
        
        test_args = [
            'prog',
            '--path', str(temp_test_project),
            '--language', 'python',
            '--output', str(output_path),
            '--config', str(config_file),
            '--log-level', 'ERROR'
        ]
        
        with patch.object(sys, 'argv', test_args):
            with patch('builtins.print'):
                with pytest.raises(SystemExit):
                    main()
        
        # Should complete successfully
        assert (tmp_path / "report.md").exists()
    
    def test_main_output_with_extension(self, temp_test_project, tmp_path):
        """Test main with output path including extension."""
        output_path = tmp_path / "custom_report.md"
        
        test_args = [
            'prog',
            '--path', str(temp_test_project),
            '--language', 'python',
            '--output', str(output_path),
            '--format', 'markdown',
            '--log-level', 'ERROR'
        ]
        
        with patch.object(sys, 'argv', test_args):
            with patch('builtins.print'):
                with pytest.raises(SystemExit):
                    main()
        
        assert output_path.exists()
    
    def test_version_argument(self):
        """Test --version argument."""
        test_args = ['prog', '--version']
        
        with patch.object(sys, 'argv', test_args):
            with pytest.raises(SystemExit) as exc_info:
                parse_arguments()
            
            # Version flag causes exit with code 0
            assert exc_info.value.code == 0
