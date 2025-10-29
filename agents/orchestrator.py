"""Оркестратор для координации работы всех агентов."""
from base_agent import BaseAgent
from agents.date_simulator import DateSimulator
from agents.weather_simulator import WeatherSimulator
from agents.rag_simulator import RAGSimulator
from agents.construction_manager import ConstructionManager


class Orchestrator(BaseAgent):
    """Оркестратор для координации работы всех агентов системы."""
    
    def __init__(self):
        """Инициализация оркестратора и всех агентов."""
        super().__init__("Orchestrator")
        
        # Создаем экземпляры агентов
        self.date_simulator = DateSimulator()
        self.weather_simulator = WeatherSimulator()
        self.rag_simulator = RAGSimulator()
        self.construction_manager = ConstructionManager(self.rag_simulator)
    
    def process(self) -> dict:
        """
        Основной метод оркестратора - координирует работу всех агентов.
        
        Returns:
            Словарь с результатами работы:
            {
                "date": текущая дата,
                "weather": метеосводка,
                "work_schedule": план-график работ,
                "regulations": регламент,
                "generated_documents": список путей к созданным документам
            }
        """
        # 1. Получить текущую дату
        current_date = self.date_simulator.process()
        
        # 2. Получить метеосводку
        weather = self.weather_simulator.process()
        
        # 3. Получить данные из документов через RAG
        work_schedule = self.rag_simulator.process("work_schedule")
        regulations = self.rag_simulator.process("regulations")
        
        # 4. Передать данные агенту-помощнику начальника участка
        generated_documents = self.construction_manager.process(
            work_schedule=work_schedule,
            regulations=regulations,
            weather=weather,
            date=current_date
        )
        
        # Возвращаем результаты работы
        return {
            "date": current_date,
            "weather": weather,
            "work_schedule": work_schedule,
            "regulations": regulations,
            "generated_documents": [str(doc) for doc in generated_documents]
        }

