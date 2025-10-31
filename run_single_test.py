"""Скрипт для запуска одного теста в режиме отладки."""
import sys
import os
from pathlib import Path

# Добавляем корневую директорию в путь
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Импортируем необходимые модули
import unittest

# Импортируем конкретный тест
from tests.test_construction_manager import TestConstructionManager
from tests.test_business_scenarios import TestBusinessScenarios

if __name__ == '__main__':
    # Создаем suite с одним тестом
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    suite.addTest(TestConstructionManager(
        'test_height_works_with_indoor_allowed_ясно'))
        #'test_indoor_works_always_allowed'))
        #'test_earth_works_allowed_by_wind'))
    suite.addTest(TestBusinessScenarios(
        'test_scenario_8_only_indoor_ясно'))
    
    # Запускаем с отладкой (можно добавить breakpoint() в коде теста)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    sys.exit(0 if result.wasSuccessful() else 1)

