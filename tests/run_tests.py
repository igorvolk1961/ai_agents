"""Скрипт для запуска всех тестов."""
import unittest
import sys
import logging
from pathlib import Path
from datetime import datetime

# Добавляем корневую директорию проекта в путь
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Настройка логирования для тестов
def setup_test_logging():
    """Настройка логирования для тестов."""
    log_dir = project_root / "logs"
    log_dir.mkdir(exist_ok=True)
    
    # Формируем имя файла с текущей датой
    log_filename = datetime.now().strftime("tests_%Y%m%d_%H%M%S.log")
    log_filepath = log_dir / log_filename
    
    # Создаем форматтер
    formatter = logging.Formatter(
        '%(asctime)s - [%(levelname)s] - %(name)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Создаем логгер
    logger = logging.getLogger('multi_agent_system')
    logger.setLevel(logging.INFO)
    
    # Удаляем старые обработчики, если есть
    logger.handlers.clear()
    
    # Обработчик для записи в файл (только для тестов)
    file_handler = logging.FileHandler(log_filepath, encoding='utf-8')
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    
    # Обработчик для вывода в консоль (только для тестов, более краткий)
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.WARNING)  # Выводим только предупреждения и ошибки
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    return logger, log_filepath

# Настройка логирования перед запуском тестов
test_logger, test_log_file = setup_test_logging()

# Импортируем все тестовые модули
from tests.test_date_simulator import TestDateSimulator
from tests.test_weather_simulator import TestWeatherSimulator
from tests.test_rag_simulator import TestRAGSimulator
from tests.test_construction_manager import TestConstructionManager
from tests.test_business_scenarios import TestBusinessScenarios
from tests.test_integration import TestIntegration


def create_test_suite():
    """Создает набор всех тестов."""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Добавляем все тестовые классы
    suite.addTests(loader.loadTestsFromTestCase(TestDateSimulator))
    suite.addTests(loader.loadTestsFromTestCase(TestWeatherSimulator))
    suite.addTests(loader.loadTestsFromTestCase(TestRAGSimulator))
    suite.addTests(loader.loadTestsFromTestCase(TestConstructionManager))
    suite.addTests(loader.loadTestsFromTestCase(TestBusinessScenarios))
    suite.addTests(loader.loadTestsFromTestCase(TestIntegration))
    
    return suite


if __name__ == '__main__':
    test_logger.info("=" * 70)
    test_logger.info("Запуск тестов")
    test_logger.info(f"Файл лога: {test_log_file}")
    test_logger.info("=" * 70)
    
    suite = create_test_suite()
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Выводим статистику
    print("\n" + "="*70)
    print(f"Тестов запущено: {result.testsRun}")
    print(f"Успешно: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Провалено: {len(result.failures)}")
    print(f"Ошибок: {len(result.errors)}")
    print("="*70)
    
    # Логируем статистику
    test_logger.info("=" * 70)
    test_logger.info(f"Тестов запущено: {result.testsRun}")
    test_logger.info(f"Успешно: {result.testsRun - len(result.failures) - len(result.errors)}")
    test_logger.info(f"Провалено: {len(result.failures)}")
    test_logger.info(f"Ошибок: {len(result.errors)}")
    if result.failures:
        test_logger.error("Провалившиеся тесты:")
        for test, traceback in result.failures:
            test_logger.error(f"  - {test}")
            test_logger.error(traceback)
    if result.errors:
        test_logger.error("Тесты с ошибками:")
        for test, traceback in result.errors:
            test_logger.error(f"  - {test}")
            test_logger.error(traceback)
    test_logger.info("=" * 70)
    
    if result.wasSuccessful():
        sys.exit(0)
    else:
        sys.exit(1)

