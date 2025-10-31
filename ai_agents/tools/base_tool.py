"""Базовый класс для всех tools."""
from abc import ABC, abstractmethod
from typing import Dict, Any


class BaseTool(ABC):
    """Базовый класс для всех tools с единым интерфейсом."""
    
    @property
    @abstractmethod
    def definition(self) -> Dict[str, Any]:
        """
        Определение tool в формате OpenAI для function calling.
        
        Returns:
            Словарь с определением функции в формате OpenAI
        """
        pass
    
    @abstractmethod
    def execute(self, **kwargs) -> Any:
        """
        Выполнение tool.
        
        Args:
            **kwargs: Аргументы для выполнения tool
            
        Returns:
            Результат выполнения tool
        """
        pass
    
    @property
    def name(self) -> str:
        """Имя tool (для удобства)."""
        return self.definition["function"]["name"]
    
    def __call__(self, **kwargs) -> Any:
        """
        Позволяет использовать tool как callable для совместимости с register_function.
        
        Args:
            **kwargs: Аргументы для выполнения tool
            
        Returns:
            Результат выполнения tool
        """
        return self.execute(**kwargs)

