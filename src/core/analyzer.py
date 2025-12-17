"""Main analyzer orchestrator for test smell detection."""

import os
import logging
from pathlib import Path
from typing import List, Dict, Any

from .detector import TestSmell
from ..parsers.python_parser import PythonTestParser
from ..parsers.java_parser import JavaTestParser
from ..detectors.assertion_roulette import AssertionRouletteDetector
from ..detectors.long_test import LongTestDetector
from ..detectors.ignored_test import IgnoredTestDetector
from ..detectors.test_duplication import TestDuplicationDetector

logger = logging.getLogger(__name__)


class TestSmellAnalyzer:
    """Orchestrates the analysis of test files for test smells."""

    def __init__(self, config: dict, language: str = "python"):
        """
        Initialize analyzer with configuration.
        
        Args:
            config: Configuration dictionary
            language: Programming language (python/java)
        """
        self.config = config
        self.language = language.lower()
        self.parser = self._get_parser()
        self.detectors = self._initialize_detectors()
        
    def _get_parser(self):
        """Get appropriate parser for the language."""
        if self.language == "python":
            return PythonTestParser()
        elif self.language == "java":
            return JavaTestParser()
        else:
            raise ValueError(f"Unsupported language: {self.language}")
    
    def _initialize_detectors(self) -> List:
        """Initialize all test smell detectors."""
        return [
            AssertionRouletteDetector(self.config),
            LongTestDetector(self.config),
            IgnoredTestDetector(self.config),
            TestDuplicationDetector(self.config)
        ]
    
    def discover_test_files(self, project_path: str) -> List[str]:
        """
        Discover test files in the project.
        
        Args:
            project_path: Root path of the project
            
        Returns:
            List of test file paths
        """
        test_files = []
        project_path = Path(project_path)
        
        if not project_path.exists():
            logger.error(f"Project path does not exist: {project_path}")
            return test_files
        
        patterns = self._get_test_patterns()
        
        for pattern in patterns:
            test_files.extend(project_path.rglob(pattern))
        
        test_files = [str(f) for f in test_files if f.is_file()]
        logger.info(f"Discovered {len(test_files)} test files")
        
        return test_files
    
    def _get_test_patterns(self) -> List[str]:
        """Get test file patterns based on language."""
        if self.language == "python":
            return ["test_*.py", "*_test.py"]
        elif self.language == "java":
            return ["*Test.java", "*Tests.java"]
        return []
    
    def analyze_file(self, file_path: str) -> List[TestSmell]:
        """
        Analyze a single test file.
        
        Args:
            file_path: Path to the test file
            
        Returns:
            List of detected test smells
        """
        logger.info(f"Analyzing file: {file_path}")
        smells = []
        
        try:
            # Parse the file
            parsed_ast = self.parser.parse_file(file_path)
            
            if parsed_ast is None:
                logger.warning(f"Failed to parse file: {file_path}")
                return smells
            
            # Run all detectors
            for detector in self.detectors:
                try:
                    detected = detector.detect(file_path, parsed_ast)
                    smells.extend(detected)
                    logger.debug(f"{detector.name} found {len(detected)} smells")
                except Exception as e:
                    logger.error(f"Error in {detector.name}: {e}")
            
        except Exception as e:
            logger.error(f"Error analyzing file {file_path}: {e}")
        
        return smells
    
    def analyze_project(self, project_path: str) -> Dict[str, Any]:
        """
        Analyze entire project for test smells.
        
        Args:
            project_path: Root path of the project
            
        Returns:
            Dictionary with analysis results
        """
        logger.info(f"Starting analysis of project: {project_path}")
        
        test_files = self.discover_test_files(project_path)
        all_smells = []
        
        for file_path in test_files:
            file_smells = self.analyze_file(file_path)
            all_smells.extend(file_smells)
        
        results = {
            'project_path': project_path,
            'language': self.language,
            'total_files': len(test_files),
            'total_smells': len(all_smells),
            'smells': all_smells,
            'statistics': self._calculate_statistics(all_smells)
        }
        
        logger.info(f"Analysis complete. Found {len(all_smells)} test smells")
        
        return results
    
    def _calculate_statistics(self, smells: List[TestSmell]) -> Dict[str, Any]:
        """Calculate statistics from detected smells."""
        stats = {
            'by_type': {},
            'by_severity': {},
            'by_file': {}
        }
        
        for smell in smells:
            # By type
            stats['by_type'][smell.type] = stats['by_type'].get(smell.type, 0) + 1
            
            # By severity
            severity = smell.severity.value
            stats['by_severity'][severity] = stats['by_severity'].get(severity, 0) + 1
            
            # By file
            stats['by_file'][smell.file_path] = stats['by_file'].get(smell.file_path, 0) + 1
        
        return stats
