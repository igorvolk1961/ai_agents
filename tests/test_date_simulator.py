"""Тесты для имитатора даты."""
import unittest
import json
import tempfile
import os
from pathlib import Path
from agents.date_simulator import DateSimulator


class TestDateSimulator(unittest.TestCase):
    """Тесты для DateSimulator."""
    
    def setUp(self):
        """Создание временного конфигурационного файла для тестов."""
        self.temp_dir = tempfile.mkdtemp()
        self.config_path = Path(self.temp_dir) / "config.json"
        self.config_data = {
            "current_date": "2024-01-14",
            "date_format": "%Y-%m-%d"
        }
        with open(self.config_path, 'w', encoding='utf-8') as f:
            json.dump(self.config_data, f)
        
        self.date_simulator = DateSimulator(str(self.config_path))
    
    def tearDown(self):
        """Очистка временных файлов."""
        if os.path.exists(self.config_path):
            os.remove(self.config_path)
        if os.path.exists(self.temp_dir):
            os.rmdir(self.temp_dir)
    
    def test_read_date_from_config(self):
        """Тест чтения даты из конфигурационного файла."""
        date = self.date_simulator.process()
        self.assertEqual(date, "2024-01-14")
    
    def test_read_different_date(self):
        """Тест чтения другой даты."""
        self.config_data["current_date"] = "2024-12-31"
        with open(self.config_path, 'w', encoding='utf-8') as f:
            json.dump(self.config_data, f)
        
        date = self.date_simulator.process()
        self.assertEqual(date, "2024-12-31")
    
    def test_missing_config_file(self):
        """Тест обработки отсутствующего конфигурационного файла."""
        invalid_simulator = DateSimulator("nonexistent.json")
        with self.assertRaises(FileNotFoundError):
            invalid_simulator.process()
    
    def test_empty_date_in_config(self):
        """Тест обработки пустой даты в конфигурации."""
        self.config_data["current_date"] = ""
        with open(self.config_path, 'w', encoding='utf-8') as f:
            json.dump(self.config_data, f)
        
        date = self.date_simulator.process()
        self.assertEqual(date, "")


if __name__ == '__main__':
    unittest.main()

