# Test Smell Detector 🔍

[![Python Version](https://img.shields.io/badge/python-3.8%2B-blue)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)

Ferramenta CLI para detecção automática de **test smells** em projetos Python e Java.

## 💡 O que são Test Smells?

Test smells são padrões de código que indicam problemas de design ou implementação em testes automatizados. Assim como "code smells" no código de produção, test smells podem reduzir a eficácia, manutenção e legibilidade dos testes.

## ✨ Funcionalidades

### Test Smells Detectados

1. **Assertion Roulette** 🎰
   - Detecta métodos de teste com múltiplas asserções sem mensagens descritivas
   - Dificulta identificar qual asserção falhou

2. **Long Test** 📜
   - Detecta métodos de teste muito longos (>50 linhas por padrão)
   - Indica testes que testam muitas coisas ou têm muita lógica de setup

3. **Ignored Test** ⏸️
   - Detecta testes marcados como ignorados/desabilitados
   - Testes ignorados não agregam valor e podem mascarar problemas

4. **Test Code Duplication** 🔁
   - Detecta código duplicado em métodos de setup/teardown
   - Sugere extrair código comum para fixtures reutilizáveis

### Linguagens Suportadas

- 🐍 **Python** (pytest, unittest)
- ☕ **Java** (JUnit 5)

### Formatos de Relatório

- 📝 **Markdown** - Relatório formatado e legível
- 📦 **JSON** - Dados estruturados para integração com outras ferramentas

## 🚀 Instalação

### Via pip (recomendado)

```bash
pip install -e .
```

### Ou instalar dependências manualmente

```bash
pip install -r requirements.txt
```

## 💻 Uso

### Comando Básico

```bash
python -m src.cli --path ./my-project --language python --output report.md
```

### Exemplos

#### Analisar projeto Python
```bash
python -m src.cli --path ./examples/python-project --language python --output report.md --format markdown
```

#### Analisar projeto Java
```bash
python -m src.cli --path ./examples/java-project --language java --output report --format both
```

#### Usar configuração customizada
```bash
python -m src.cli --path ./my-project --language python --config custom_config.yaml --output report
```

#### Gerar apenas relatório JSON
```bash
python -m src.cli --path ./my-project --language python --output report.json --format json
```

### Opções de Linha de Comando

```
--path PATH          Caminho do diretório do projeto (obrigatório)
--language LANG      Linguagem: python ou java (obrigatório)
--output PATH        Caminho de saída para o relatório (padrão: test_smell_report)
--format FORMAT      Formato: markdown, json, ou both (padrão: markdown)
--config PATH        Arquivo de configuração YAML (opcional)
--log-level LEVEL    Nível de log: DEBUG, INFO, WARNING, ERROR (padrão: INFO)
--version            Mostrar versão
```

## ⚙️ Configuração

Crie um arquivo `config.yaml` para customizar os limiares de detecção:

```yaml
# Número máximo de asserções sem mensagens descritivas
assertion_roulette_threshold: 3

# Número máximo de linhas em um método de teste
long_test_threshold: 50

# Limiar de similaridade para detectar duplicação (0.0 - 1.0)
duplication_similarity_threshold: 0.8

# Nível de logging
log_level: INFO
```

## 📊 Exemplo de Relatório

O relatório Markdown gerado inclui:

- 📊 **Resumo**: estatísticas gerais do projeto
- 📈 **Estatísticas**: test smells por tipo e severidade
- 📁 **Arquivos problemáticos**: arquivos com mais smells
- 🔍 **Descobertas detalhadas**: cada smell encontrado com:
  - Localização (arquivo e linha)
  - Severidade (🔴 CRITICAL, 🟠 HIGH, 🟡 MEDIUM, 🟢 LOW)
  - Descrição do problema
  - Sugestão de correção
- 💡 **Recomendações**: ações priorizadas

## 🏗️ Arquitetura

```
test-smell-detector/
├── src/
│   ├── cli.py                  # CLI principal
│   ├── core/
│   │   ├── analyzer.py         # Orquestrador de análise
│   │   ├── detector.py         # Classe base para detectores
│   │   └── report.py           # Gerador de relatórios
│   ├── detectors/
│   │   ├── assertion_roulette.py
│   │   ├── long_test.py
│   │   ├── ignored_test.py
│   │   └── test_duplication.py
│   ├── parsers/
│   │   ├── python_parser.py    # Parser AST para Python
│   │   └── java_parser.py      # Parser regex para Java
│   └── config/
│       └── config_loader.py    # Carregador de YAML
├── config.yaml             # Configuração padrão
├── requirements.txt
├── setup.py
└── README.md
```

## 🧪 Extensibilidade

A ferramenta foi projetada para ser facilmente extensível:

### Adicionar Novo Detector

1. Crie uma classe que herda de `TestSmellDetector`
2. Implemente o método `detect(file_path, parsed_ast)`
3. Registre o detector em `analyzer.py`

```python
from src.core.detector import TestSmellDetector, TestSmell, Severity

class MyCustomDetector(TestSmellDetector):
    def detect(self, file_path, parsed_ast):
        smells = []
        # Sua lógica de detecção aqui
        return smells
```

## 📚 Referências

Esta ferramenta foi desenvolvida com base em pesquisas sobre test smells:

- Van Deursen et al. "Refactoring Test Code"
- Meszaros, G. "xUnit Test Patterns"
- Bavota et al. "An Experimental Investigation on the Innate Relationship between Quality and Refactoring"

## 🤝 Contribuindo

Contribuições são bem-vindas! Para contribuir:

1. Fork o projeto
2. Crie uma branch para sua feature (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abra um Pull Request

## 📝 Licença

Este projeto está licenciado sob a MIT License.

## ✉️ Contato

Para questões, sugestões ou relatórios de bugs, por favor abra uma issue no repositório.

---

**Desenvolvido com ❤️ para melhorar a qualidade de testes automatizados**
