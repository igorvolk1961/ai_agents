"""Тесты для имитатора RAG."""
import unittest
import json
import tempfile
import os
from pathlib import Path
from agents.rag_simulator import RAGSimulator


class TestRAGSimulator(unittest.TestCase):
    """Тесты для RAGSimulator."""
    
    def setUp(self):
        """Создание временных файлов для тестов."""
        self.temp_dir = tempfile.mkdtemp()
        
        # Создаем тестовые файлы
        self.work_schedule_path = Path(self.temp_dir) / "work_schedule.json"
        self.regulations_path = Path(self.temp_dir) / "regulations.json"
        self.templates_dir = Path(self.temp_dir) / "templates"
        self.templates_dir.mkdir(exist_ok=True)
        
        work_schedule = {
            "date": "2024-01-15",
            "planned_works": {
                "earth_works": True,
                "height_works": False,
                "indoor_works": True
            }
        }
        with open(self.work_schedule_path, 'w', encoding='utf-8') as f:
            json.dump(work_schedule, f)
        
        regulations = {
            "rules": {
                "indoor_works": ["ясно", "дождь", "сильный ветер"],
                "earth_works": ["ясно", "сильный ветер"],
                "height_works": ["ясно"]
            }
        }
        with open(self.regulations_path, 'w', encoding='utf-8') as f:
            json.dump(regulations, f)
        
        template_content = "Тестовый шаблон\nДата: {date}"
        template_path = self.templates_dir / "test_template.txt"
        with open(template_path, 'w', encoding='utf-8') as f:
            f.write(template_content)
        
        self.rag_simulator = RAGSimulator(self.temp_dir)
    
    def tearDown(self):
        """Очистка временных файлов."""
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
    
    def test_get_work_schedule(self):
        """Тест получения план-графика работ."""
        schedule = self.rag_simulator.get_work_schedule()
        self.assertIn("date", schedule)
        self.assertIn("planned_works", schedule)
        self.assertTrue(schedule["planned_works"]["earth_works"])
        self.assertFalse(schedule["planned_works"]["height_works"])
    
    def test_get_regulations(self):
        """Тест получения регламента."""
        regulations = self.rag_simulator.get_regulations()
        self.assertIn("rules", regulations)
        self.assertIn("earth_works", regulations["rules"])
    
    def test_get_template(self):
        """Тест получения шаблона."""
        template = self.rag_simulator.get_template("test_template.txt")
        self.assertIn("Тестовый шаблон", template)
        self.assertIn("{date}", template)
    
    def test_process_work_schedule(self):
        """Тест метода process для план-графика."""
        schedule = self.rag_simulator.process("work_schedule")
        self.assertIn("planned_works", schedule)
    
    def test_process_regulations(self):
        """Тест метода process для регламента."""
        regulations = self.rag_simulator.process("regulations")
        self.assertIn("rules", regulations)
    
    def test_process_template(self):
        """Тест метода process для шаблона."""
        template = self.rag_simulator.process("template", template_name="test_template.txt")
        self.assertIn("Тестовый шаблон", template)
    
    def test_process_template_missing_name(self):
        """Тест ошибки при отсутствии имени шаблона."""
        with self.assertRaises(ValueError):
            self.rag_simulator.process("template")
    
    def test_process_unknown_type(self):
        """Тест ошибки при неизвестном типе документа."""
        with self.assertRaises(ValueError):
            self.rag_simulator.process("unknown_type")
    
    def test_missing_work_schedule_file(self):
        """Тест ошибки при отсутствии файла план-графика."""
        invalid_simulator = RAGSimulator("/nonexistent/path")
        with self.assertRaises(FileNotFoundError):
            invalid_simulator.get_work_schedule()
    
    def test_missing_template_file(self):
        """Тест ошибки при отсутствии шаблона."""
        with self.assertRaises(FileNotFoundError):
            self.rag_simulator.get_template("nonexistent.txt")


if __name__ == '__main__':
    unittest.main()

