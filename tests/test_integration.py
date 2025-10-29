"""Интеграционные тесты для всей системы."""
import unittest
import json
import tempfile
import os
import logging
from pathlib import Path
from agents.orchestrator import Orchestrator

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
        """Тест полного цикла работы оркестратора."""
        # Создаем оркестратор с тестовыми путями
        os.chdir(self.temp_dir)
        
        from agents.date_simulator import DateSimulator
        from agents.weather_simulator import WeatherSimulator
        from agents.rag_simulator import RAGSimulator
        from agents.construction_manager import ConstructionManager
        
        class TestOrchestrator:
            def __init__(self, test_data_dir, test_documents_dir):
                self.date_simulator = DateSimulator(str(test_data_dir / "config.json"))
                self.weather_simulator = WeatherSimulator()
                self.rag_simulator = RAGSimulator(str(test_data_dir))
                self.construction_manager = ConstructionManager(
                    self.rag_simulator,
                    documents_dir=str(test_documents_dir)
                )
            
            def process(self):
                current_date = self.date_simulator.process()
                weather = self.weather_simulator.process()
                work_schedule = self.rag_simulator.process("work_schedule")
                regulations = self.rag_simulator.process("regulations")
                generated_documents = self.construction_manager.process(
                    work_schedule=work_schedule,
                    regulations=regulations,
                    weather=weather,
                    date=current_date
                )
                return {
                    "date": current_date,
                    "weather": weather,
                    "work_schedule": work_schedule,
                    "regulations": regulations,
                    "generated_documents": [str(doc) for doc in generated_documents]
                }
        
        orchestrator = TestOrchestrator(self.test_data_dir, self.test_documents_dir)
        result = orchestrator.process()
        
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
    
    def test_orchestrator_with_different_scenarios(self):
        """Тест оркестратора с различными сценариями."""
        os.chdir(self.temp_dir)
        
        from agents.date_simulator import DateSimulator
        from agents.rag_simulator import RAGSimulator
        from agents.construction_manager import ConstructionManager
        from agents.weather_simulator import WeatherSimulator
        
        date_sim = DateSimulator(str(self.test_data_dir / "config.json"))
        rag_sim = RAGSimulator(str(self.test_data_dir))
        const_mgr = ConstructionManager(rag_sim, documents_dir=str(self.test_documents_dir))
        
        # Тестируем с фиксированной погодой для проверки логики
        work_schedule = rag_sim.process("work_schedule")
        regulations = rag_sim.process("regulations")
        current_date = date_sim.process()
        
        # Сценарий 1: Ясная погода - все разрешено
        # Используем mock погоды
        class FixedWeatherSimulator(WeatherSimulator):
            def process(self):
                return "ясно"
        
        weather_sim = FixedWeatherSimulator()
        weather = weather_sim.process()
        
        documents = const_mgr.process(
            work_schedule=work_schedule,
            regulations=regulations,
            weather=weather,
            date=current_date
        )
        
        # При ясной погоде должен быть только наряд-допуск
        self.assertEqual(len(documents), 1)
        self.assertIn("work_permit", str(documents[0]))


if __name__ == '__main__':
    unittest.main()

