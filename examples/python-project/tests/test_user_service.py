"""Mais testes com test smells."""

import pytest


class User:
    def __init__(self, name, email, age):
        self.name = name
        self.email = email
        self.age = age


class UserService:
    def __init__(self):
        self.users = []
    
    def add_user(self, user):
        self.users.append(user)
    
    def get_user(self, email):
        for user in self.users:
            if user.email == email:
                return user
        return None
    
    def delete_user(self, email):
        self.users = [u for u in self.users if u.email != email]


@pytest.fixture
def user_service():
    """Fixture para UserService."""
    service = UserService()
    # Setup comum
    service.add_user(User("Alice", "alice@example.com", 30))
    service.add_user(User("Bob", "bob@example.com", 25))
    return service


def test_add_user(user_service):
    """Teste com boa prática."""
    new_user = User("Charlie", "charlie@example.com", 35)
    user_service.add_user(new_user)
    
    retrieved = user_service.get_user("charlie@example.com")
    assert retrieved is not None, "Usuário deveria ter sido adicionado"
    assert retrieved.name == "Charlie", "Nome do usuário deveria ser Charlie"


def test_user_operations_with_many_assertions():
    """Test smell: Assertion Roulette."""
    service = UserService()
    user1 = User("User1", "user1@test.com", 20)
    user2 = User("User2", "user2@test.com", 21)
    user3 = User("User3", "user3@test.com", 22)
    
    service.add_user(user1)
    service.add_user(user2)
    service.add_user(user3)
    
    # Múltiplas asserções sem mensagens
    assert len(service.users) == 3
    assert service.get_user("user1@test.com") is not None
    assert service.get_user("user2@test.com") is not None
    assert service.get_user("user3@test.com") is not None
    assert service.get_user("user1@test.com").age == 20
    assert service.get_user("user2@test.com").age == 21
