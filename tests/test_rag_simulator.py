"""Тесты для получения документов через ai_agents.tools.get_document."""
import unittest
import json
import tempfile
import os
from pathlib import Path
from ai_agents.tools.get_document import execute as get_document


class TestRAGSimulator(unittest.TestCase):
    """Тесты для get_document tool."""
    
    def setUp(self):
        """Создание временных файлов для тестов."""
        self.temp_dir = tempfile.mkdtemp()
        
        # Создаем тестовые файлы
        test_data_dir = Path(self.temp_dir) / "test_data"
        test_data_dir.mkdir(exist_ok=True)
        self.work_schedule_path = test_data_dir / "work_schedule.json"
        self.regulations_path = test_data_dir / "regulations.json"
        self.templates_dir = test_data_dir / "templates"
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
        # tool ищет файлы в ./test_data или ./data; используем текущую папку
        self.original_cwd = os.getcwd()
        os.chdir(self.temp_dir)
    
    def tearDown(self):
        """Очистка временных файлов."""
        import shutil
        os.chdir(self.original_cwd)
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
    
    def test_get_work_schedule(self):
        """Тест получения план-графика работ."""
        schedule = get_document("work_schedule")
        self.assertIn("date", schedule)
        self.assertIn("planned_works", schedule)
        self.assertTrue(schedule["planned_works"]["earth_works"])
        self.assertFalse(schedule["planned_works"]["height_works"])
    
    def test_get_regulations(self):
        """Тест получения регламента."""
        regulations = get_document("regulations")
        self.assertIn("rules", regulations)
        self.assertIn("earth_works", regulations["rules"])
    
    def test_get_template(self):
        """Тест получения шаблона."""
        template = get_document("template", template_name="test_template.txt")
        self.assertIn("Тестовый шаблон", template)
        self.assertIn("{date}", template)
    
    def test_process_work_schedule(self):
        """Тест метода process для план-графика."""
        schedule = get_document("work_schedule")
        self.assertIn("planned_works", schedule)
    
    def test_process_regulations(self):
        """Тест метода process для регламента."""
        regulations = get_document("regulations")
        self.assertIn("rules", regulations)
    
    def test_process_template(self):
        """Тест метода process для шаблона."""
        template = get_document("template", template_name="test_template.txt")
        self.assertIn("Тестовый шаблон", template)
    
    def test_process_template_missing_name(self):
        """Тест ошибки при отсутствии имени шаблона."""
        result = get_document("template")
        self.assertIsInstance(result, dict)
        self.assertEqual(result.get("error"), "document_not_found")
    
    def test_process_unknown_type(self):
        """Тест ошибки при неизвестном типе документа."""
        result = get_document("unknown_type")
        self.assertIsInstance(result, dict)
        self.assertEqual(result.get("error"), "document_error")
    
    def test_missing_work_schedule_file(self):
        """Тест ошибки при отсутствии файла план-графика."""
        import shutil
        # удаляем файл в test_data: tool упадет на test_data и возьмет из data (фолбэк)
        os.remove(self.work_schedule_path)
        result = get_document("work_schedule")
        self.assertIn("planned_works", result)
    
    def test_missing_template_file(self):
        """Тест ошибки при отсутствии шаблона."""
        result = get_document("template", template_name="nonexistent.txt")
        self.assertIsInstance(result, dict)
        self.assertEqual(result.get("error"), "document_not_found")


if __name__ == '__main__':
    unittest.main()

