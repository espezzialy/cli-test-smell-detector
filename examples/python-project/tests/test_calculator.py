"""Testes com exemplos de test smells."""

import pytest
import unittest


class Calculator:
    def add(self, a, b):
        return a + b
    
    def subtract(self, a, b):
        return a - b
    
    def multiply(self, a, b):
        return a * b
    
    def divide(self, a, b):
        if b == 0:
            raise ValueError("Cannot divide by zero")
        return a / b


class TestCalculator(unittest.TestCase):
    """Testes com vários test smells."""
    
    def setUp(self):
        """Setup para cada teste."""
        self.calc = Calculator()
        self.test_data = [1, 2, 3, 4, 5]
        self.result = None
    
    def tearDown(self):
        """Teardown após cada teste."""
        self.calc = None
        self.test_data = None
        self.result = None
    
    def test_addition_with_assertion_roulette(self):
        """Test smell: Assertion Roulette - Múltiplas asserções sem mensagens."""
        result1 = self.calc.add(1, 2)
        assert result1 == 3  # Sem mensagem
        
        result2 = self.calc.add(10, 20)
        assert result2 == 30  # Sem mensagem
        
        result3 = self.calc.add(-5, 5)
        assert result3 == 0  # Sem mensagem
        
        result4 = self.calc.add(100, 200)
        assert result4 == 300  # Sem mensagem
        
        result5 = self.calc.add(0, 0)
        assert result5 == 0  # Sem mensagem
    
    def test_subtraction(self):
        """Teste normal."""
        result = self.calc.subtract(10, 5)
        assert result == 5, "Subtração deveria retornar 5"
    
    @unittest.skip("Teste ignorado temporariamente")
    def test_multiplication_ignored(self):
        """Test smell: Ignored Test."""
        result = self.calc.multiply(3, 4)
        assert result == 12
    
    def test_division_very_long_test(self):
        """Test smell: Long Test - Método muito longo."""
        # Setup complexo
        test_values = []
        for i in range(10):
            test_values.append(i)
        
        # Primeiro conjunto de testes
        result1 = self.calc.divide(10, 2)
        assert result1 == 5
        
        result2 = self.calc.divide(20, 4)
        assert result2 == 5
        
        result3 = self.calc.divide(100, 10)
        assert result3 == 10
        
        # Mais setup
        more_values = []
        for i in range(20):
            more_values.append(i * 2)
        
        # Mais testes
        result4 = self.calc.divide(50, 5)
        assert result4 == 10
        
        result5 = self.calc.divide(200, 20)
        assert result5 == 10
        
        # Processamento adicional
        final_results = []
        for val in test_values:
            if val != 0:
                final_results.append(self.calc.divide(100, val))
        
        # Mais asserções
        assert len(final_results) > 0
        assert all(r > 0 for r in final_results)
        
        # Cleanup temporário
        test_values.clear()
        more_values.clear()
        final_results.clear()
        
        # Ainda mais testes
        result6 = self.calc.divide(1000, 100)
        assert result6 == 10
        
        result7 = self.calc.divide(500, 50)
        assert result7 == 10
        
        # Validações finais
        assert self.calc.divide(1, 1) == 1
        assert self.calc.divide(2, 1) == 2
        assert self.calc.divide(3, 1) == 3
        
        # Comentários e mais lógica
        # Este teste está ficando muito longo
        # Deveria ser dividido em múltiplos testes menores
        # Mas vamos continuar adicionando mais código
        
        final_result = self.calc.divide(999, 3)
        assert final_result == 333


# Testes com pytest
def test_addition_simple():
    """Teste simples com pytest."""
    calc = Calculator()
    result = calc.add(2, 3)
    assert result == 5, "2 + 3 deveria ser 5"


@pytest.mark.skip(reason="Não implementado ainda")
def test_advanced_operations():
    """Test smell: Ignored Test com pytest."""
    calc = Calculator()
    # Este teste foi pulado
    pass


def test_multiple_assertions_no_messages():
    """Test smell: Assertion Roulette com pytest."""
    calc = Calculator()
    
    assert calc.add(1, 1) == 2
    assert calc.subtract(5, 3) == 2
    assert calc.multiply(2, 3) == 6
    assert calc.divide(10, 2) == 5
    assert calc.add(0, 0) == 0
