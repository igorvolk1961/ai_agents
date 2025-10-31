"""Скрипт для запуска всех тестов с возможностью вариации LLM-профилей.

Переменные окружения:
  - LLM_PROFILES: список профилей через запятую (имена ключей в data/llm_config.json)
  - LLM_MODEL_TYPE: одиночный профиль (если LLM_PROFILES не задан)
Поведение по умолчанию: используется текущий model_type в конфиге.

Всегда устанавливается fc_max_steps=2 на время тестов (минимум по требованию валидации).
"""
import unittest
import sys
import logging
import os
import json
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
    logger.setLevel(logging.DEBUG)  # Устанавливаем DEBUG, чтобы пропустить все уровни для обработчиков
    
    # Удаляем старые обработчики, если есть
    logger.handlers.clear()
    
    # Обработчик для записи в файл (только для тестов)
    file_handler = logging.FileHandler(log_filepath, encoding='utf-8')
    file_handler.setLevel(logging.DEBUG)  # Включаем DEBUG для диагностики ошибок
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

def override_llm_config(model_type: str | None, fc_max_steps: int = 2):
    cfg_path = project_root / "data" / "llm_config.json"
    with open(cfg_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    if model_type:
        data["model_type"] = model_type
    data["fc_max_steps"] = int(fc_max_steps)
    with open(cfg_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def run_once(profile_name: str | None) -> tuple[bool, unittest.result.TestResult]:
    # Устанавливаем конфиг LLM: выбранный профиль и fc_max_steps=2 (минимум по требованию валидации)
    try:
        override_llm_config(profile_name, fc_max_steps=2)
        test_logger.info(f"Установлен LLM профиль: {profile_name or '<current>'}, fc_max_steps=2")
    except Exception as e:
        test_logger.error(f"Не удалось применить настройки LLM для профиля {profile_name}: {e}")

    suite = create_test_suite()
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    return result.wasSuccessful(), result


if __name__ == '__main__':
    test_logger.info("=" * 70)
    test_logger.info("Запуск тестов")
    test_logger.info(f"Файл лога: {test_log_file}")
    test_logger.info("=" * 70)

    profiles_env = os.environ.get("LLM_PROFILES", "").strip()
    single_env = os.environ.get("LLM_MODEL_TYPE", "").strip()

    profiles: list[str]
    if profiles_env:
        profiles = [p.strip() for p in profiles_env.split(',') if p.strip()]
    elif single_env:
        profiles = [single_env]
    else:
        profiles = [None]  # Используем текущий профиль из файла

    overall_success = True
    for prof in profiles:
        test_logger.info("-" * 70)
        test_logger.info(f"Профиль LLM: {prof or '<current>'}")
        success, result = run_once(prof)

        # Выводим статистику
        print("\n" + "="*70)
        print(f"LLM профиль: {prof or '<current>'}")
        print(f"Тестов запущено: {result.testsRun}")
        print(f"Успешно: {result.testsRun - len(result.failures) - len(result.errors)}")
        print(f"Провалено: {len(result.failures)}")
        print(f"Ошибок: {len(result.errors)}")
        print("="*70)

        # Логируем статистику
        test_logger.info("=" * 70)
        test_logger.info(f"LLM профиль: {prof or '<current>'}")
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

        overall_success = overall_success and success

    sys.exit(0 if overall_success else 1)

