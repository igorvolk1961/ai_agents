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
        
        self.logger.info("Создание агентов...")
        # Создаем экземпляры агентов
        self.date_simulator = DateSimulator()
        self.weather_simulator = WeatherSimulator()
        self.rag_simulator = RAGSimulator()
        self.construction_manager = ConstructionManager(self.rag_simulator)
        self.logger.info("Все агенты созданы успешно")
    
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
        self.logger.info("Начало обработки запроса оркестратором")
        
        # 1. Получить текущую дату
        self.logger.info("Получение текущей даты...")
        current_date = self.date_simulator.process()
        self.logger.info(f"Текущая дата: {current_date}")
        
        # 2. Получить метеосводку
        self.logger.info("Получение метеосводки...")
        weather = self.weather_simulator.process()
        self.logger.info(f"Метеосводка: {weather}")
        
        # 3. Получить данные из документов через RAG
        self.logger.info("Получение данных из документов...")
        work_schedule = self.rag_simulator.process("work_schedule")
        regulations = self.rag_simulator.process("regulations")
        self.logger.info(f"План-график работ получен: {work_schedule.get('planned_works', {})}")
        self.logger.info("Регламент работ получен")
        
        # 4. Передать данные агенту-помощнику начальника участка
        self.logger.info("Обработка данных агентом-помощником начальника участка...")
        generated_documents = self.construction_manager.process(
            work_schedule=work_schedule,
            regulations=regulations,
            weather=weather,
            date=current_date
        )
        self.logger.info(f"Сгенерировано документов: {len(generated_documents)}")
        for doc in generated_documents:
            self.logger.info(f"  - {doc}")
        
        # Возвращаем результаты работы
        self.logger.info("Обработка запроса завершена успешно")
        return {
            "date": current_date,
            "weather": weather,
            "work_schedule": work_schedule,
            "regulations": regulations,
            "generated_documents": [str(doc) for doc in generated_documents]
        }

