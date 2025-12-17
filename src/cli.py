"""Command-line interface for test smell detector."""

import argparse
import logging
import sys
from pathlib import Path

from .core.analyzer import TestSmellAnalyzer
from .core.report import generate_reports
from .config.config_loader import load_config

# Setup logging
logger = logging.getLogger(__name__)


def setup_logging(log_level: str = "INFO"):
    """Setup logging configuration."""
    numeric_level = getattr(logging, log_level.upper(), None)
    if not isinstance(numeric_level, int):
        numeric_level = logging.INFO
    
    logging.basicConfig(
        level=numeric_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(sys.stdout)
        ]
    )


def parse_arguments():
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description='Test Smell Detector - Ferramenta CLI para detecção automática de test smells',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemplos de uso:
  # Analisar projeto Python
  python -m src.cli --path ./my-project --language python --output report.md
  
  # Analisar projeto Java com configuração customizada
  python -m src.cli --path ./java-project --language java --config custom.yaml --format both
  
  # Gerar relatório JSON apenas
  python -m src.cli --path ./my-project --language python --output report.json --format json
        """
    )
    
    parser.add_argument(
        '--path',
        type=str,
        required=True,
        help='Caminho do diretório do projeto a ser analisado'
    )
    
    parser.add_argument(
        '--language',
        type=str,
        choices=['python', 'java'],
        required=True,
        help='Linguagem de programação dos testes (python ou java)'
    )
    
    parser.add_argument(
        '--output',
        type=str,
        default='test_smell_report',
        help='Caminho de saída para o relatório (padrão: test_smell_report)'
    )
    
    parser.add_argument(
        '--format',
        type=str,
        choices=['markdown', 'json', 'both'],
        default='markdown',
        help='Formato do relatório (padrão: markdown)'
    )
    
    parser.add_argument(
        '--config',
        type=str,
        default=None,
        help='Caminho para arquivo de configuração YAML (opcional)'
    )
    
    parser.add_argument(
        '--log-level',
        type=str,
        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
        default='INFO',
        help='Nível de logging (padrão: INFO)'
    )
    
    parser.add_argument(
        '--version',
        action='version',
        version='Test Smell Detector v0.1.0'
    )
    
    return parser.parse_args()


def validate_arguments(args):
    """Validate command-line arguments."""
    project_path = Path(args.path)
    
    if not project_path.exists():
        logger.error(f"Erro: Diretório do projeto não encontrado: {args.path}")
        sys.exit(1)
    
    if not project_path.is_dir():
        logger.error(f"Erro: O caminho fornecido não é um diretório: {args.path}")
        sys.exit(1)
    
    if args.config:
        config_path = Path(args.config)
        if not config_path.exists():
            logger.warning(f"Aviso: Arquivo de configuração não encontrado: {args.config}")
            logger.info("Usando configuração padrão")


def main():
    """Main entry point for CLI."""
    args = parse_arguments()
    
    # Setup logging
    setup_logging(args.log_level)
    
    logger.info("="*60)
    logger.info("Test Smell Detector v0.1.0")
    logger.info("="*60)
    
    # Validate arguments
    validate_arguments(args)
    
    try:
        # Load configuration
        logger.info("Carregando configuração...")
        config = load_config(args.config)
        logger.info(f"Configuração carregada: {config}")
        
        # Initialize analyzer
        logger.info(f"Inicializando analisador para linguagem: {args.language}")
        analyzer = TestSmellAnalyzer(config=config, language=args.language)
        
        # Analyze project
        logger.info(f"Analisando projeto: {args.path}")
        results = analyzer.analyze_project(args.path)
        
        # Generate reports
        logger.info(f"Gerando relatório(s) no formato: {args.format}")
        generate_reports(results, args.output, args.format)
        
        # Print summary
        print("\n" + "="*60)
        print("Análise concluída!")
        print("="*60)
        print(f"Total de arquivos analisados: {results['total_files']}")
        print(f"Total de test smells encontrados: {results['total_smells']}")
        
        if results['total_smells'] > 0:
            print("\nTest smells por tipo:")
            for smell_type, count in sorted(
                results['statistics']['by_type'].items(),
                key=lambda x: x[1],
                reverse=True
            ):
                print(f"  - {smell_type}: {count}")
        
        print(f"\nRelatório(s) gerado(s) com sucesso!")
        if args.format in ['markdown', 'both']:
            md_path = args.output if args.output.endswith('.md') else f"{args.output}.md"
            print(f"  - Markdown: {md_path}")
        if args.format in ['json', 'both']:
            json_path = args.output if args.output.endswith('.json') else f"{args.output}.json"
            print(f"  - JSON: {json_path}")
        print("="*60)
        
        # Exit with appropriate code
        if results['total_smells'] > 0:
            sys.exit(0)  # Found smells but completed successfully
        else:
            sys.exit(0)  # No smells found
    
    except KeyboardInterrupt:
        logger.info("\nAnálise interrompida pelo usuário")
        sys.exit(130)
    
    except Exception as e:
        logger.error(f"Erro durante a análise: {e}", exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
