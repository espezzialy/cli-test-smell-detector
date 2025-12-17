"""Report generator for test smell analysis results."""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List
from collections import Counter

from .detector import TestSmell

logger = logging.getLogger(__name__)


class ReportGenerator:
    """Generates reports in various formats from analysis results."""

    def __init__(self, results: Dict[str, Any]):
        """
        Initialize report generator with analysis results.
        
        Args:
            results: Dictionary containing analysis results
        """
        self.results = results
        self.timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def generate_markdown(self, output_path: str) -> None:
        """
        Generate Markdown report.
        
        Args:
            output_path: Path to save the report
        """
        logger.info(f"Generating Markdown report: {output_path}")
        
        md_content = self._build_markdown_content()
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(md_content)
        
        logger.info(f"Markdown report saved to {output_path}")

    def generate_json(self, output_path: str) -> None:
        """
        Generate JSON report.
        
        Args:
            output_path: Path to save the report
        """
        logger.info(f"Generating JSON report: {output_path}")
        
        json_data = self._build_json_data()
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(json_data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"JSON report saved to {output_path}")

    def _build_markdown_content(self) -> str:
        """Build Markdown report content."""
        smells: List[TestSmell] = self.results['smells']
        stats = self.results['statistics']
        
        md = []
        
        # Header
        md.append("# Test Smell Detection Report")
        md.append(f"\n**Generated:** {self.timestamp}\n")
        
        # Summary
        md.append("## 📊 Summary")
        md.append(f"- **Project Path:** `{self.results['project_path']}`")
        md.append(f"- **Language:** {self.results['language'].upper()}")
        md.append(f"- **Total Test Files:** {self.results['total_files']}")
        md.append(f"- **Total Test Smells Found:** {self.results['total_smells']}")
        md.append("")
        
        # Statistics by Type
        md.append("## 📈 Test Smells by Type")
        md.append("")
        if stats['by_type']:
            md.append("| Test Smell | Count |")
            md.append("|------------|-------|")
            for smell_type, count in sorted(stats['by_type'].items(), key=lambda x: x[1], reverse=True):
                md.append(f"| {smell_type} | {count} |")
        else:
            md.append("*No test smells detected.* ✅")
        md.append("")
        
        # Statistics by Severity
        md.append("## 🚨 Test Smells by Severity")
        md.append("")
        if stats['by_severity']:
            md.append("| Severity | Count |")
            md.append("|----------|-------|")
            severity_order = ['critical', 'high', 'medium', 'low']
            for severity in severity_order:
                count = stats['by_severity'].get(severity, 0)
                if count > 0:
                    emoji = self._get_severity_emoji(severity)
                    md.append(f"| {emoji} {severity.upper()} | {count} |")
        else:
            md.append("*No test smells detected.* ✅")
        md.append("")
        
        # Files with Most Smells
        md.append("## 📁 Files with Most Test Smells")
        md.append("")
        if stats['by_file']:
            md.append("| File | Count |")
            md.append("|------|-------|")
            sorted_files = sorted(stats['by_file'].items(), key=lambda x: x[1], reverse=True)[:10]
            for file_path, count in sorted_files:
                short_path = Path(file_path).name
                md.append(f"| `{short_path}` | {count} |")
        else:
            md.append("*No test smells detected.* ✅")
        md.append("")
        
        # Detailed Findings
        if smells:
            md.append("## 🔍 Detailed Findings")
            md.append("")
            
            # Group smells by type
            smells_by_type = {}
            for smell in smells:
                if smell.type not in smells_by_type:
                    smells_by_type[smell.type] = []
                smells_by_type[smell.type].append(smell)
            
            for smell_type, smell_list in sorted(smells_by_type.items()):
                md.append(f"### {smell_type} ({len(smell_list)} occurrences)")
                md.append("")
                
                for smell in smell_list[:20]:  # Limit to first 20 per type
                    md.append(f"#### {Path(smell.file_path).name}:{smell.line_number}")
                    md.append(f"- **Method:** `{smell.method_name or 'N/A'}`")
                    md.append(f"- **Severity:** {self._get_severity_emoji(smell.severity.value)} {smell.severity.value.upper()}")
                    md.append(f"- **Description:** {smell.description}")
                    md.append(f"- **Suggestion:** {smell.suggestion}")
                    
                    if smell.details:
                        md.append(f"- **Details:** {self._format_details(smell.details)}")
                    
                    md.append("")
                
                if len(smell_list) > 20:
                    md.append(f"*... and {len(smell_list) - 20} more occurrences*")
                    md.append("")
        
        # Recommendations
        md.append("## 💡 Recommendations")
        md.append("")
        md.append(self._generate_recommendations(smells, stats))
        
        return "\n".join(md)

    def _build_json_data(self) -> Dict[str, Any]:
        """Build JSON report data."""
        smells: List[TestSmell] = self.results['smells']
        
        return {
            'metadata': {
                'generated': self.timestamp,
                'project_path': self.results['project_path'],
                'language': self.results['language'],
                'total_files': self.results['total_files'],
                'total_smells': self.results['total_smells']
            },
            'statistics': self.results['statistics'],
            'smells': [smell.to_dict() for smell in smells]
        }

    def _get_severity_emoji(self, severity: str) -> str:
        """Get emoji for severity level."""
        emoji_map = {
            'critical': '🔴',
            'high': '🟠',
            'medium': '🟡',
            'low': '🟢'
        }
        return emoji_map.get(severity, '⚪')

    def _format_details(self, details: Dict[str, Any]) -> str:
        """Format details dictionary as string."""
        return ", ".join([f"{k}: {v}" for k, v in details.items()])

    def _generate_recommendations(self, smells: List[TestSmell], stats: Dict[str, Any]) -> str:
        """Generate actionable recommendations based on findings."""
        recommendations = []
        
        if not smells:
            return "✅ Great job! No test smells detected in your test suite."
        
        # Recommendation based on most common smell
        if stats['by_type']:
            most_common = max(stats['by_type'].items(), key=lambda x: x[1])
            smell_type, count = most_common
            
            if smell_type == "Assertion Roulette":
                recommendations.append(
                    f"- **Priority:** Fix {count} Assertion Roulette issues by adding descriptive messages to assertions. "
                    "This will make debugging easier when tests fail."
                )
            elif smell_type == "Long Test":
                recommendations.append(
                    f"- **Priority:** Refactor {count} long tests by breaking them into smaller, focused tests. "
                    "Each test should verify one specific behavior."
                )
            elif smell_type == "Ignored Test":
                recommendations.append(
                    f"- **Priority:** Review {count} ignored tests. Fix them if possible, or remove them if they're no longer needed. "
                    "Ignored tests provide no value and can mask real issues."
                )
            elif smell_type == "Test Code Duplication":
                recommendations.append(
                    f"- **Priority:** Extract {count} duplicated code blocks into reusable fixtures or helper methods. "
                    "This will improve maintainability and reduce code duplication."
                )
        
        # Severity-based recommendations
        if stats['by_severity'].get('critical', 0) > 0:
            recommendations.append(
                f"- **Critical:** Address {stats['by_severity']['critical']} critical issues immediately. "
                "These represent significant problems in your test suite."
            )
        
        if stats['by_severity'].get('high', 0) > 0:
            recommendations.append(
                f"- Review {stats['by_severity']['high']} high-severity issues soon to prevent test suite degradation."
            )
        
        # General recommendations
        recommendations.append("\n**General Best Practices:**")
        recommendations.append("- Keep tests small, focused, and readable")
        recommendations.append("- Use descriptive test names and assertion messages")
        recommendations.append("- Extract common setup/teardown logic into fixtures")
        recommendations.append("- Regularly review and maintain your test suite")
        recommendations.append("- Use static analysis tools (like this one!) in your CI/CD pipeline")
        
        return "\n".join(recommendations)


def generate_reports(results: Dict[str, Any], output_path: str, format_type: str = "both") -> None:
    """
    Generate reports based on format type.
    
    Args:
        results: Analysis results
        output_path: Base output path
        format_type: Report format (markdown, json, or both)
    """
    generator = ReportGenerator(results)
    
    if format_type in ["markdown", "both"]:
        md_path = output_path if output_path.endswith('.md') else f"{output_path}.md"
        generator.generate_markdown(md_path)
    
    if format_type in ["json", "both"]:
        json_path = output_path if output_path.endswith('.json') else f"{output_path}.json"
        generator.generate_json(json_path)
