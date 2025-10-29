"""Точка входа в приложение мультиагентной системы."""
import logging
from logger import setup_logger
from agents.orchestrator import Orchestrator


def main():
    """Основная функция запуска системы."""
    # Инициализация логирования
    logger = setup_logger()
    logger.info("=" * 70)
    logger.info("Запуск мультиагентной системы для автоматизации деятельности должностных лиц")
    logger.info("=" * 70)
    
    print("=== Мультиагентная система для автоматизации деятельности должностных лиц ===\n")
    
    try:
        # Создаем оркестратор
        logger.info("Инициализация оркестратора...")
        orchestrator = Orchestrator()
        
        # Запускаем процесс
        print("Запуск оркестратора...")
        logger.info("Начало выполнения основного процесса")
        result = orchestrator.process()
        
        # Выводим результаты
        print("\n--- Результаты работы системы ---")
        print(f"Дата: {result['date']}")
        print(f"Метеосводка: {result['weather']}")
        print(f"\nПлан-график работ:")
        for work_type, planned in result['work_schedule']['planned_works'].items():
            status = "запланировано" if planned else "не запланировано"
            print(f"  - {work_type}: {status}")
        
        print(f"\nСгенерированные документы:")
        for doc_path in result['generated_documents']:
            print(f"  - {doc_path}")
        
        logger.info("=" * 70)
        logger.info("Система успешно завершила работу")
        logger.info("=" * 70)
        print("\nСистема завершила работу.")
    except Exception as e:
        logger.error(f"Произошла ошибка при выполнении: {e}", exc_info=True)
        print(f"\nОШИБКА: {e}")
        raise


if __name__ == "__main__":
    main()

