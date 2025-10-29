"""Тесты для агента-помощника начальника строительного участка."""
import unittest
import tempfile
import os
from pathlib import Path
from agents.construction_manager import ConstructionManager
from agents.rag_simulator import RAGSimulator


class MockRAGAgent:
    """Mock-объект RAG агента для тестов."""
    
    def get_template(self, template_name):
        """Возвращает простой шаблон для тестов."""
        templates = {
            "work_permit.txt": "Дата: {date}\nПогода: {weather}\nРаботы: {works}",
            "indoor_work_permit.txt": "Дата: {date}\nРаботы в помещении",
            "report_note.txt": "Дата: {date}\nПогода: {weather}\nЗаблокировано: {blocked_works}"
        }
        return templates.get(template_name, "")


class TestConstructionManager(unittest.TestCase):
    """Тесты для ConstructionManager."""
    
    def setUp(self):
        """Создание тестового окружения."""
        self.temp_dir = tempfile.mkdtemp()
        self.mock_rag = MockRAGAgent()
        self.manager = ConstructionManager(self.mock_rag, documents_dir=self.temp_dir)
        
        self.regulations = {
            "rules": {
                "indoor_works": ["ясно", "дождь", "сильный ветер"],
                "earth_works": ["ясно", "сильный ветер"],
                "height_works": ["ясно"]
            }
        }
    
    def tearDown(self):
        """Очистка временных файлов."""
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
    
    def test_all_works_allowed_ясно(self):
        """Тест: все работы разрешены при ясной погоде."""
        work_schedule = {
            "planned_works": {
                "earth_works": True,
                "height_works": True,
                "indoor_works": True
            }
        }
        documents = self.manager.process(
            work_schedule=work_schedule,
            regulations=self.regulations,
            weather="ясно",
            date="2024-01-15"
        )
        
        self.assertEqual(len(documents), 1)
        self.assertIn("work_permit", str(documents[0]))
        
        # Проверяем содержимое документа
        with open(documents[0], 'r', encoding='utf-8') as f:
            content = f.read()
            self.assertIn("2024-01-15", content)
            self.assertIn("ясно", content)
    
    def test_earth_works_blocked_by_rain(self):
        """Тест: земляные работы запрещены во время дождя."""
        work_schedule = {
            "planned_works": {
                "earth_works": True,
                "height_works": False,
                "indoor_works": False
            }
        }
        documents = self.manager.process(
            work_schedule=work_schedule,
            regulations=self.regulations,
            weather="дождь",
            date="2024-01-15"
        )
        
        self.assertEqual(len(documents), 2)
        self.assertIn("indoor_work_permit", str(documents[0]))
        self.assertIn("report_note", str(documents[1]))
        
        # Проверяем докладную записку
        with open(documents[1], 'r', encoding='utf-8') as f:
            content = f.read()
            self.assertIn("земляные работы", content)
            self.assertIn("дождь", content)
    
    def test_height_works_blocked_by_rain(self):
        """Тест: высотные работы запрещены во время дождя."""
        work_schedule = {
            "planned_works": {
                "earth_works": False,
                "height_works": True,
                "indoor_works": False
            }
        }
        documents = self.manager.process(
            work_schedule=work_schedule,
            regulations=self.regulations,
            weather="дождь",
            date="2024-01-15"
        )
        
        self.assertEqual(len(documents), 2)
        self.assertIn("высотные работы", documents[1].read_text(encoding='utf-8'))
    
    def test_height_works_blocked_by_wind(self):
        """Тест: высотные работы запрещены при сильном ветре."""
        work_schedule = {
            "planned_works": {
                "earth_works": False,
                "height_works": True,
                "indoor_works": False
            }
        }
        documents = self.manager.process(
            work_schedule=work_schedule,
            regulations=self.regulations,
            weather="сильный ветер",
            date="2024-01-15"
        )
        
        self.assertEqual(len(documents), 2)
        content = documents[1].read_text(encoding='utf-8')
        self.assertIn("высотные работы", content)
        self.assertIn("сильный ветер", content)
    
    def test_earth_works_allowed_by_wind(self):
        """Тест: земляные работы разрешены при сильном ветре."""
        work_schedule = {
            "planned_works": {
                "earth_works": True,
                "height_works": False,
                "indoor_works": False
            }
        }
        documents = self.manager.process(
            work_schedule=work_schedule,
            regulations=self.regulations,
            weather="сильный ветер",
            date="2024-01-15"
        )
        
        self.assertEqual(len(documents), 1)
        self.assertIn("work_permit", str(documents[0]))
    
    def test_both_works_blocked_by_rain(self):
        """Тест: земляные и высотные работы запрещены во время дождя."""
        work_schedule = {
            "planned_works": {
                "earth_works": True,
                "height_works": True,
                "indoor_works": False
            }
        }
        documents = self.manager.process(
            work_schedule=work_schedule,
            regulations=self.regulations,
            weather="дождь",
            date="2024-01-15"
        )
        
        self.assertEqual(len(documents), 2)
        content = documents[1].read_text(encoding='utf-8')
        self.assertIn("земляные работы", content)
        self.assertIn("высотные работы", content)
    
    def test_earth_and_height_blocked_by_wind(self):
        """Тест: земляные разрешены, высотные запрещены при сильном ветре."""
        work_schedule = {
            "planned_works": {
                "earth_works": True,
                "height_works": True,
                "indoor_works": False
            }
        }
        documents = self.manager.process(
            work_schedule=work_schedule,
            regulations=self.regulations,
            weather="сильный ветер",
            date="2024-01-15"
        )
        
        self.assertEqual(len(documents), 2)
        content = documents[1].read_text(encoding='utf-8')
        self.assertIn("высотные работы", content)
        self.assertNotIn("земляные работы", content)
    
    def test_indoor_works_always_allowed(self):
        """Тест: работы в помещении всегда разрешены при любой погоде."""
        for weather in ["ясно", "дождь", "сильный ветер"]:
            work_schedule = {
                "planned_works": {
                    "earth_works": False,
                    "height_works": False,
                    "indoor_works": True
                }
            }
            documents = self.manager.process(
                work_schedule=work_schedule,
                regulations=self.regulations,
                weather=weather,
                date="2024-01-15"
            )
            
            self.assertEqual(len(documents), 1)
            self.assertIn("work_permit", str(documents[0]))
    
    def test_only_indoor_works_planned(self):
        """Тест: только работы в помещении запланированы."""
        work_schedule = {
            "planned_works": {
                "earth_works": False,
                "height_works": False,
                "indoor_works": True
            }
        }
        documents = self.manager.process(
            work_schedule=work_schedule,
            regulations=self.regulations,
            weather="дождь",
            date="2024-01-15"
        )
        
        self.assertEqual(len(documents), 1)
        content = documents[0].read_text(encoding='utf-8')
        self.assertIn("работы в помещении", content)
    
    def test_height_works_with_indoor_allowed_ясно(self):
        """Тест: высотные и работы в помещении разрешены при ясной погоде."""
        work_schedule = {
            "planned_works": {
                "earth_works": False,
                "height_works": True,
                "indoor_works": True
            }
        }
        documents = self.manager.process(
            work_schedule=work_schedule,
            regulations=self.regulations,
            weather="ясно",
            date="2024-01-15"
        )
        
        self.assertEqual(len(documents), 1)
        content = documents[0].read_text(encoding='utf-8')
        self.assertIn("высотные работы", content)
        self.assertIn("работы в помещении", content)
    
    def test_no_works_planned(self):
        """Тест: ничего не запланировано."""
        work_schedule = {
            "planned_works": {
                "earth_works": False,
                "height_works": False,
                "indoor_works": False
            }
        }
        documents = self.manager.process(
            work_schedule=work_schedule,
            regulations=self.regulations,
            weather="ясно",
            date="2024-01-15"
        )
        
        # Даже если ничего не запланировано, должна быть сгенерирована одна форма
        self.assertEqual(len(documents), 1)


if __name__ == '__main__':
    unittest.main()

