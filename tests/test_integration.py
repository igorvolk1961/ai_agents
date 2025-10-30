"""Интеграционные тесты для всей системы."""
import unittest
import json
import tempfile
import os
import logging
from pathlib import Path

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))


from ai_agents.helpers.construction_manager_ai import ConstructionManager

# Логирование включено - запись будет в файл логов тестов


class TestIntegration(unittest.TestCase):
    """Интеграционные тесты системы."""
    
    def setUp(self):
        """Создание тестового окружения."""
        self.temp_dir = tempfile.mkdtemp()
        
        # Создаем тестовые файлы конфигурации
        self.test_data_dir = Path(self.temp_dir) / "test_data"
        self.test_data_dir.mkdir(exist_ok=True)
        self.test_templates_dir = self.test_data_dir / "templates"
        self.test_templates_dir.mkdir(exist_ok=True)
        self.test_documents_dir = self.test_data_dir / "documents"
        
        # Конфигурация LLM для агентов (ищется по относительному пути data/llm_config.json)
        self.test_ai_data_dir = Path(self.temp_dir) / "data"
        self.test_ai_data_dir.mkdir(exist_ok=True)
        repo_llm_config = Path(__file__).parent.parent / "data" / "llm_config.json"
        if repo_llm_config.exists():
            content = repo_llm_config.read_text(encoding="utf-8")
            with open(self.test_ai_data_dir / "llm_config.json", "w", encoding="utf-8") as f:
                f.write(content)
        else:
            raise FileNotFoundError("Отсутствует файл конфигурации LLM data/llm_config.json в корне репозитория")
        
        # Сохраняем оригинальные пути для восстановления
        self.original_cwd = os.getcwd()
        
        # Создаем конфигурационные файлы
        config = {"current_date": "2024-01-14", "date_format": "%Y-%m-%d"}
        with open(self.test_data_dir / "config.json", 'w', encoding='utf-8') as f:
            json.dump(config, f)
        
        work_schedule = {
            "date": "2024-01-15",
            "planned_works": {
                "earth_works": True,
                "height_works": True,
                "indoor_works": True
            }
        }
        with open(self.test_data_dir / "work_schedule.json", 'w', encoding='utf-8') as f:
            json.dump(work_schedule, f)
        
        regulations = {
            "rules": {
                "indoor_works": ["ясно", "дождь", "сильный ветер"],
                "earth_works": ["ясно", "сильный ветер"],
                "height_works": ["ясно"]
            }
        }
        with open(self.test_data_dir / "regulations.json", 'w', encoding='utf-8') as f:
            json.dump(regulations, f)
        
        # Создаем шаблоны
        templates = {
            "work_permit.txt": "НАРЯД-ДОПУСК\nДата: {date}\nПогода: {weather}\nРаботы: {works}",
            "indoor_work_permit.txt": "НАРЯД-ДОПУСК (помещение)\nДата: {date}",
            "report_note.txt": "ДОКЛАДНАЯ\nДата: {date}\nПогода: {weather}\nЗаблокировано: {blocked_works}"
        }
        for name, content in templates.items():
            with open(self.test_templates_dir / name, 'w', encoding='utf-8') as f:
                f.write(content)
    
    def tearDown(self):
        """Очистка тестового окружения."""
        import shutil
        import time
        
        # Возвращаемся в исходную директорию перед удалением
        os.chdir(self.original_cwd)
        
        # Небольшая задержка для Windows, чтобы файлы успели закрыться
        time.sleep(0.1)
        
        # Попытка удаления с обработкой ошибок доступа
        if os.path.exists(self.temp_dir):
            try:
                shutil.rmtree(self.temp_dir)
            except PermissionError:
                # Если не удалось удалить сразу, пробуем еще раз
                time.sleep(0.1)
                try:
                    shutil.rmtree(self.temp_dir)
                except (PermissionError, OSError):
                    # Игнорируем ошибки удаления - временные файлы очистятся автоматически
                    pass
    
    def test_orchestrator_complete_flow(self):
        """Интеграция: чтение входов и полный цикл через ConstructionManager из ai_agents."""
        os.chdir(self.temp_dir)

        # Читаем входные данные, подготовленные в setUp
        with open(self.test_data_dir / "config.json", "r", encoding="utf-8") as f:
            cfg = json.load(f)
        current_date = cfg["current_date"]

        with open(self.test_data_dir / "work_schedule.json", "r", encoding="utf-8") as f:
            work_schedule = json.load(f)

        with open(self.test_data_dir / "regulations.json", "r", encoding="utf-8") as f:
            regulations = json.load(f)

        # Фиксированная погода для детерминизма
        weather = "дождь"

        # Конвейер ai_agents
        cm = ConstructionManager()
        generated_documents = cm.process(
            work_schedule=work_schedule,
            regulations=regulations,
            weather=weather,
            date=current_date,
        )

        result = {
            "date": current_date,
            "weather": weather,
            "work_schedule": work_schedule,
            "regulations": regulations,
            "generated_documents": [str(doc) for doc in generated_documents],
        }
        
        # Проверяем структуру результата
        self.assertIn("date", result)
        self.assertIn("weather", result)
        self.assertIn("work_schedule", result)
        self.assertIn("regulations", result)
        self.assertIn("generated_documents", result)
        
        # Проверяем дату
        self.assertEqual(result["date"], "2024-01-14")
        
        # Проверяем, что погода валидна
        self.assertIn(result["weather"], ["ясно", "дождь", "сильный ветер"])
        
        # Проверяем, что документы созданы
        self.assertGreater(len(result["generated_documents"]), 0)
        
        # Проверяем, что файлы действительно существуют
        for doc_path in result["generated_documents"]:
            self.assertTrue(os.path.exists(doc_path))
    
    def test_rain_generates_permit_and_report(self):
        """Сценарии: при дожде ожидаются наряд-допуск и докладная (2 документа)."""
        os.chdir(self.temp_dir)

        with open(self.test_data_dir / "config.json", "r", encoding="utf-8") as f:
            cfg = json.load(f)
        current_date = cfg["current_date"]

        with open(self.test_data_dir / "work_schedule.json", "r", encoding="utf-8") as f:
            work_schedule = json.load(f)

        with open(self.test_data_dir / "regulations.json", "r", encoding="utf-8") as f:
            regulations = json.load(f)

        weather = "дождь"

        cm = ConstructionManager()
        documents = cm.process(
            work_schedule=work_schedule,
            regulations=regulations,
            weather=weather,
            date=current_date,
        )

        # При дожде: indoor_works разрешены, остальные заблокированы → 2 документа
        self.assertEqual(len(documents), 2)
        self.assertIn("work_permit", str(documents[0]))
        self.assertTrue(any("report" in str(p) for p in documents))


    def test_only_earth_works_in_rain(self):
        """Только земляные работы в плане и погода "дождь" → только докладная."""
        os.chdir(self.temp_dir)

        with open(self.test_data_dir / "config.json", "r", encoding="utf-8") as f:
            cfg = json.load(f)
        current_date = cfg["current_date"]

        with open(self.test_data_dir / "work_schedule.json", "r", encoding="utf-8") as f:
            work_schedule = json.load(f)
        # Только земляные работы запланированы
        work_schedule["planned_works"] = {
            "earth_works": True,
            "height_works": False,
            "indoor_works": False,
        }

        with open(self.test_data_dir / "regulations.json", "r", encoding="utf-8") as f:
            regulations = json.load(f)

        weather = "дождь"

        cm = ConstructionManager()
        documents = cm.process(
            work_schedule=work_schedule,
            regulations=regulations,
            weather=weather,
            date=current_date,
        )

        # Земляные работы при дожде запрещены, indoor не запланированы → только докладная
        self.assertEqual(len(documents), 1)
        self.assertTrue(any("report" in str(p) for p in documents))
        self.assertFalse(any("work_permit" in str(p) for p in documents))

    def test_clear_generates_only_permit(self):
        """Ясно: при наличии любых допустимых работ → только наряд-допуск."""
        os.chdir(self.temp_dir)

        with open(self.test_data_dir / "config.json", "r", encoding="utf-8") as f:
            cfg = json.load(f)
        current_date = cfg["current_date"]

        with open(self.test_data_dir / "work_schedule.json", "r", encoding="utf-8") as f:
            work_schedule = json.load(f)
        # Оставим базовый план: все три вида запланированы

        with open(self.test_data_dir / "regulations.json", "r", encoding="utf-8") as f:
            regulations = json.load(f)

        weather = "ясно"

        cm = ConstructionManager()
        documents = cm.process(
            work_schedule=work_schedule,
            regulations=regulations,
            weather=weather,
            date=current_date,
        )

        # При ясной погоде все работы разрешены → только наряд-допуск
        self.assertEqual(len(documents), 1)
        self.assertIn("work_permit", str(documents[0]))
        self.assertFalse(any("report" in str(p) for p in documents))

if __name__ == '__main__':
    unittest.main()

