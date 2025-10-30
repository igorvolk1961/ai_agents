"""Тесты бизнес-сценариев - все возможные комбинации (ai_agents)."""
import unittest
import os
from pathlib import Path
from ai_agents.helpers.construction_manager_ai import ConstructionManager


# Шаблоны больше не используются напрямую — документы формируются агентами


class TestBusinessScenarios(unittest.TestCase):
    """Тесты всех возможных бизнес-сценариев."""
    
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
        """Очистка не требуется."""
        pass
    
    def test_scenario_1_all_works_ясно(self):
        """Сценарий 1: Все работы запланированы, ясная погода → наряд-допуск."""
        work_schedule = {"planned_works": {"earth_works": True, "height_works": True, "indoor_works": True}}
        documents = self.manager.process(work_schedule, self.regulations, "ясно", "2024-01-15")
        self.assertEqual(len(documents), 1)
        self.assertIn("work_permit", str(documents[0]))
    
    def test_scenario_2_earth_works_blocked_rain(self):
        """Сценарий 2: Земляные работы + дождь → запрет, наряд на помещение + докладная."""
        work_schedule = {"planned_works": {"earth_works": True, "height_works": False, "indoor_works": False}}
        documents = self.manager.process(work_schedule, self.regulations, "дождь", "2024-01-15")
        self.assertEqual(len(documents), 1)
        content = Path(documents[0]).read_text(encoding='utf-8')
        self.assertRegex(content, r"(?i)землян")
    
    def test_scenario_3_height_works_blocked_rain(self):
        """Сценарий 3: Высотные работы + дождь → запрет, наряд на помещение + докладная."""
        work_schedule = {"planned_works": {"earth_works": False, "height_works": True, "indoor_works": False}}
        documents = self.manager.process(work_schedule, self.regulations, "дождь", "2024-01-15")
        self.assertEqual(len(documents), 1)
        content = Path(documents[0]).read_text(encoding='utf-8')
        self.assertRegex(content, r"(?i)высотн")
    
    def test_scenario_4_height_works_blocked_wind(self):
        """Сценарий 4: Высотные работы + сильный ветер → запрет, наряд на помещение + докладная."""
        work_schedule = {"planned_works": {"earth_works": False, "height_works": True, "indoor_works": False}}
        documents = self.manager.process(work_schedule, self.regulations, "сильный ветер", "2024-01-15")
        self.assertEqual(len(documents), 1)
        content = Path(documents[0]).read_text(encoding='utf-8')
        self.assertRegex(content, r"(?i)высотн")
    
    def test_scenario_5_earth_works_allowed_wind(self):
        """Сценарий 5: Земляные работы + сильный ветер → разрешено, наряд-допуск."""
        work_schedule = {"planned_works": {"earth_works": True, "height_works": False, "indoor_works": False}}
        documents = self.manager.process(work_schedule, self.regulations, "сильный ветер", "2024-01-15")
        self.assertEqual(len(documents), 1)
        self.assertIn("work_permit", str(documents[0]))
    
    def test_scenario_6_both_blocked_rain(self):
        """Сценарий 6: Земляные + высотные + дождь → оба запрещены, наряд на помещение + докладная."""
        work_schedule = {"planned_works": {"earth_works": True, "height_works": True, "indoor_works": False}}
        documents = self.manager.process(work_schedule, self.regulations, "дождь", "2024-01-15")
        self.assertEqual(len(documents), 1)
        content = Path(documents[0]).read_text(encoding='utf-8')
        self.assertRegex(content, r"(?i)землян")
        self.assertRegex(content, r"(?i)высотн")
    
    def test_scenario_7_earth_allowed_height_blocked_wind(self):
        """Сценарий 7: Земляные + высотные + сильный ветер → высотные запрещены."""
        work_schedule = {"planned_works": {"earth_works": True, "height_works": True, "indoor_works": False}}
        documents = self.manager.process(work_schedule, self.regulations, "сильный ветер", "2024-01-15")
        # Разрешенные земляные + запрещенные высотные → 2 документа
        self.assertEqual(len(documents), 2)
        report_path = next(p for p in documents if "report" in str(p))
        content = Path(report_path).read_text(encoding='utf-8')
        self.assertRegex(content, r"(?i)высотн")
        permit_path = next(p for p in documents if "work_permit" in str(p))
        self.assertTrue(Path(permit_path).exists())
    
    def test_scenario_8_only_indoor_ясно(self):
        """Сценарий 8: Только работы в помещении + ясно → разрешено."""
        work_schedule = {"planned_works": {"earth_works": False, "height_works": False, "indoor_works": True}}
        documents = self.manager.process(work_schedule, self.regulations, "ясно", "2024-01-15")
        self.assertEqual(len(documents), 1)
        content = Path(documents[0]).read_text(encoding='utf-8')
        self.assertRegex(content, r"(?i)в помещении|в закрытом помещении|помещени")
        content = Path(documents[0]).read_text(encoding='utf-8')
        self.assertRegex(content, r"(?i)в помещении|в закрытом помещении|помещени")
    
    def test_scenario_9_only_indoor_rain(self):
        """Сценарий 9: Только работы в помещении + дождь → разрешено."""
        work_schedule = {"planned_works": {"earth_works": False, "height_works": False, "indoor_works": True}}
        documents = self.manager.process(work_schedule, self.regulations, "дождь", "2024-01-15")
        self.assertEqual(len(documents), 1)
    
    def test_scenario_10_only_indoor_wind(self):
        """Сценарий 10: Только работы в помещении + сильный ветер → разрешено."""
        work_schedule = {"planned_works": {"earth_works": False, "height_works": False, "indoor_works": True}}
        documents = self.manager.process(work_schedule, self.regulations, "сильный ветер", "2024-01-15")
        self.assertEqual(len(documents), 1)
    
    def test_scenario_11_earth_indoor_rain(self):
        """Сценарий 11: Земляные + в помещении + дождь → земляные запрещены."""
        work_schedule = {"planned_works": {"earth_works": True, "height_works": False, "indoor_works": True}}
        documents = self.manager.process(work_schedule, self.regulations, "дождь", "2024-01-15")
        self.assertEqual(len(documents), 2)
        report_path = next(p for p in documents if "report" in str(p))
        content = Path(report_path).read_text(encoding='utf-8')
        self.assertRegex(content, r"(?i)землян")
    
    def test_scenario_12_height_indoor_rain(self):
        """Сценарий 12: Высотные + в помещении + дождь → высотные запрещены."""
        work_schedule = {"planned_works": {"earth_works": False, "height_works": True, "indoor_works": True}}
        documents = self.manager.process(work_schedule, self.regulations, "дождь", "2024-01-15")
        self.assertEqual(len(documents), 2)
        report_path = next(p for p in documents if "report" in str(p))
        content = Path(report_path).read_text(encoding='utf-8')
        self.assertRegex(content, r"(?i)высотн")
    
    def test_scenario_13_height_indoor_wind(self):
        """Сценарий 13: Высотные + в помещении + сильный ветер → высотные запрещены."""
        work_schedule = {"planned_works": {"earth_works": False, "height_works": True, "indoor_works": True}}
        documents = self.manager.process(work_schedule, self.regulations, "сильный ветер", "2024-01-15")
        self.assertEqual(len(documents), 2)
        report_path = next(p for p in documents if "report" in str(p))
        content = Path(report_path).read_text(encoding='utf-8')
        self.assertRegex(content, r"(?i)высотные работы")
    
    def test_scenario_14_all_works_rain(self):
        """Сценарий 14: Все работы + дождь → земляные и высотные запрещены."""
        work_schedule = {"planned_works": {"earth_works": True, "height_works": True, "indoor_works": True}}
        documents = self.manager.process(work_schedule, self.regulations, "дождь", "2024-01-15")
        self.assertEqual(len(documents), 2)
        report_path = next(p for p in documents if "report" in str(p))
        content = Path(report_path).read_text(encoding='utf-8')
        self.assertRegex(content, r"(?i)земляные работы")
        self.assertRegex(content, r"(?i)высотные работы")
    
    def test_scenario_15_all_works_wind(self):
        """Сценарий 15: Все работы + сильный ветер → высотные запрещены."""
        work_schedule = {"planned_works": {"earth_works": True, "height_works": True, "indoor_works": True}}
        documents = self.manager.process(work_schedule, self.regulations, "сильный ветер", "2024-01-15")
        self.assertEqual(len(documents), 2)
        report_path = next(p for p in documents if "report" in str(p))
        content = Path(report_path).read_text(encoding='utf-8')
        self.assertRegex(content, r"(?i)высотн")


if __name__ == '__main__':
    unittest.main()

