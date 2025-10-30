"""Тесты для агента-помощника начальника строительного участка."""
import unittest
import tempfile
import os
from pathlib import Path

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from ai_agents.helpers.construction_manager_ai import ConstructionManager


# Моки и шаблоны больше не используются — генерация выполняется через ai_agents


class TestConstructionManager(unittest.TestCase):
    """Тесты для ConstructionManager."""
    
    def setUp(self):
        """Создание тестового окружения."""
        self.manager = ConstructionManager()
        
        self.regulations = {
            "rules": {
                "indoor_works": ["ясно", "дождь", "сильный ветер"],
                "earth_works": ["ясно", "сильный ветер"],
                "height_works": ["ясно"]
            }
        }
    
    def tearDown(self):
        """Очистка не требуется — документы сохраняются в общую папку."""
        pass
    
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
        
        # Проверяем содержимое документа (учитываем оба формата даты)
        content = Path(documents[0]).read_text(encoding='utf-8')
        # Допускаем несколько форматов даты: 2024-01-15, 15.01.2024, 15.01.24 (без регекса, на вхождение)
        self.assertTrue(
            ("2024-01-15" in content)
            or ("15.01.2024" in content)
            or ("15.01.24" in content)
        )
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
        
        # indoor=False → только докладная
        self.assertEqual(len(documents), 1)
        self.assertIn("report", str(documents[0]))
        
        # Проверяем докладную записку
        report_path = next(p for p in documents if "report" in str(p))
        content = Path(report_path).read_text(encoding='utf-8')
        self.assertRegex(content, r"(?i)землян")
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
        
        self.assertEqual(len(documents), 1)
        self.assertRegex(Path(documents[0]).read_text(encoding='utf-8'), r"(?i)высотн")
    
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
        
        self.assertEqual(len(documents), 1)
        content = Path(documents[0]).read_text(encoding='utf-8')
        self.assertRegex(content, r"(?i)высотн")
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
        
        # indoor=False → только докладная
        self.assertEqual(len(documents), 1)
        content = Path(documents[0]).read_text(encoding='utf-8')
        self.assertRegex(content, r"(?i)землян")
        self.assertRegex(content, r"(?i)высотн")
    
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
        content = Path(next(p for p in documents if "report" in str(p))).read_text(encoding='utf-8')
        self.assertRegex(content, r"(?i)высотн")
        self.assertNotRegex(content, r"(?i)землян")
    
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
        content = Path(documents[0]).read_text(encoding='utf-8')
        self.assertRegex(content, r"в помещении|в закрытом помещении|помещени")
    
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
        content = Path(documents[0]).read_text(encoding='utf-8')
        self.assertRegex(content, r"(?i)высотн")
        self.assertRegex(content, r"(?i)в помещении")
    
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
        
        # Если ничего не запланировано → документов нет
        self.assertEqual(len(documents), 0)


if __name__ == '__main__':
    unittest.main()

