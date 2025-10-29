"""Агент-помощник начальника строительного участка."""
from pathlib import Path
from datetime import datetime
from base_agent import BaseAgent


class ConstructionManager(BaseAgent):
    """Агент для формирования документов начальником строительного участка."""
    
    def __init__(self, rag_agent, documents_dir: str = "documents"):
        """
        Инициализация агента-помощника начальника.
        
        Args:
            rag_agent: Экземпляр RAGSimulator для получения данных
            documents_dir: Директория для сохранения документов
        """
        super().__init__("ConstructionManager")
        self.rag_agent = rag_agent
        self.documents_dir = Path(documents_dir)
        self.documents_dir.mkdir(exist_ok=True)
    
    def process(self, work_schedule: dict, regulations: dict, weather: str, date: str) -> list:
        """
        Основной метод обработки: анализ условий и генерация документов.
        
        Args:
            work_schedule: План-график работ
            regulations: Регламент проведения работ
            weather: Метеорологическая сводка
            date: Текущая дата
        
        Returns:
            Список путей к сгенерированным документам
        """
        planned_works = work_schedule.get("planned_works", {})
        
        # Проверка разрешенности работ
        works_allowed = self._check_works_allowed(planned_works, regulations, weather)
        
        generated_documents = []
        
        if works_allowed["all_allowed"]:
            # Генерируем наряд-допуск на запланированные работы
            permit_path = self._generate_work_permit(planned_works, date, weather)
            generated_documents.append(permit_path)
        else:
            # Генерируем наряд-допуск на работы в помещении и докладную записку
            indoor_permit_path = self._generate_indoor_work_permit(date)
            generated_documents.append(indoor_permit_path)
            
            report_path = self._generate_report_note(
                planned_works, 
                weather, 
                works_allowed["blocked_works"],
                date
            )
            generated_documents.append(report_path)
        
        return generated_documents
    
    def _check_works_allowed(self, planned_works: dict, regulations: dict, weather: str) -> dict:
        """
        Проверить, разрешены ли запланированные работы при текущей погоде.
        
        Args:
            planned_works: Словарь с запланированными работами
            regulations: Регламент проведения работ
            weather: Метеорологическая сводка
        
        Returns:
            Словарь с результатами проверки:
            {
                "all_allowed": bool,
                "blocked_works": list - список заблокированных типов работ
            }
        """
        rules = regulations.get("rules", {})
        blocked_works = []
        
        # Проверка работ в помещении - всегда разрешены
        if planned_works.get("indoor_works", False):
            pass  # Работы в помещении всегда разрешены
        
        # Проверка земляных работ
        if planned_works.get("earth_works", False):
            allowed_weathers = rules.get("earth_works", [])
            if weather not in allowed_weathers:
                blocked_works.append("земляные работы")
        
        # Проверка высотных работ
        if planned_works.get("height_works", False):
            allowed_weathers = rules.get("height_works", [])
            if weather not in allowed_weathers:
                blocked_works.append("высотные работы")
        
        return {
            "all_allowed": len(blocked_works) == 0,
            "blocked_works": blocked_works
        }
    
    def _generate_work_permit(self, planned_works: dict, date: str, weather: str) -> Path:
        """
        Сгенерировать наряд-допуск на запланированные работы.
        
        Args:
            planned_works: Словарь с запланированными работами
            date: Дата работ
            weather: Метеорологическая сводка
        
        Returns:
            Путь к созданному документу
        """
        template = self.rag_agent.get_template("work_permit.txt")
        
        # Формируем список работ
        works_list = []
        if planned_works.get("earth_works", False):
            works_list.append("земляные работы")
        if planned_works.get("height_works", False):
            works_list.append("высотные работы")
        if planned_works.get("indoor_works", False):
            works_list.append("работы в помещении")
        
        works_description = ", ".join(works_list)
        
        # Заполняем шаблон
        document = template.format(
            date=date,
            works=works_description,
            weather=weather
        )
        
        # Сохраняем документ
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"work_permit_{timestamp}.txt"
        filepath = self.documents_dir / filename
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(document)
        
        return filepath
    
    def _generate_indoor_work_permit(self, date: str) -> Path:
        """
        Сгенерировать наряд-допуск на работы в помещении.
        
        Args:
            date: Дата работ
        
        Returns:
            Путь к созданному документу
        """
        template = self.rag_agent.get_template("indoor_work_permit.txt")
        
        # Заполняем шаблон
        document = template.format(date=date)
        
        # Сохраняем документ
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"indoor_work_permit_{timestamp}.txt"
        filepath = self.documents_dir / filename
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(document)
        
        return filepath
    
    def _generate_report_note(
        self, 
        planned_works: dict, 
        weather: str, 
        blocked_works: list, 
        date: str
    ) -> Path:
        """
        Сгенерировать докладную записку об отклонении от графика.
        
        Args:
            planned_works: Словарь с запланированными работами
            weather: Метеорологическая сводка
            blocked_works: Список заблокированных типов работ
            date: Дата работ
        
        Returns:
            Путь к созданному документу
        """
        template = self.rag_agent.get_template("report_note.txt")
        
        blocked_works_str = ", ".join(blocked_works)
        
        # Заполняем шаблон
        document = template.format(
            date=date,
            weather=weather,
            blocked_works=blocked_works_str
        )
        
        # Сохраняем документ
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"report_note_{timestamp}.txt"
        filepath = self.documents_dir / filename
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(document)
        
        return filepath

