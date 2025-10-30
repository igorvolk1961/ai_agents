"""Тесты для получения текущей даты через ai_agents.tools.get_current_date."""
import unittest
import json
import tempfile
import os
from pathlib import Path
from ai_agents.tools.get_current_date import execute as get_current_date


class TestDateSimulator(unittest.TestCase):
    """Тесты для DateSimulator."""
    
    def setUp(self):
        """Создание временного окружения и config.json по пути, который читает tool."""
        self.original_cwd = os.getcwd()
        self.temp_dir = tempfile.mkdtemp()
        # tool ищет сначала ./test_data/config.json
        self.test_data_dir = Path(self.temp_dir) / "test_data"
        self.test_data_dir.mkdir(exist_ok=True)
        self.config_path = self.test_data_dir / "config.json"
        self.config_data = {
            "current_date": "2024-01-14",
            "date_format": "%Y-%m-%d"
        }
        with open(self.config_path, 'w', encoding='utf-8') as f:
            json.dump(self.config_data, f)
        os.chdir(self.temp_dir)
    
    def tearDown(self):
        """Очистка временных файлов."""
        os.chdir(self.original_cwd)
        if os.path.exists(self.temp_dir):
            import shutil
            shutil.rmtree(self.temp_dir)
    
    def test_read_date_from_config(self):
        """Тест чтения даты из конфигурационного файла."""
        date = get_current_date()
        self.assertEqual(date, "2024-01-14")
    
    def test_read_different_date(self):
        """Тест чтения другой даты."""
        self.config_data["current_date"] = "2024-12-31"
        with open(self.config_path, 'w', encoding='utf-8') as f:
            json.dump(self.config_data, f)
        
        date = get_current_date()
        self.assertEqual(date, "2024-12-31")
    
    def test_missing_config_file(self):
        """Тест обработки отсутствующего конфигурационного файла."""
        # Удаляем test_data: tool возьмет конфиг из проекта data/ и вернет строковую дату
        import shutil
        shutil.rmtree(self.test_data_dir)
        result = get_current_date()
        self.assertIsInstance(result, str)
        self.assertGreater(len(result), 0)
    
    def test_empty_date_in_config(self):
        """Тест обработки пустой даты в конфигурации."""
        self.config_data["current_date"] = ""
        with open(self.config_path, 'w', encoding='utf-8') as f:
            json.dump(self.config_data, f)
        
        date = get_current_date()
        self.assertEqual(date, "")


if __name__ == '__main__':
    unittest.main()

