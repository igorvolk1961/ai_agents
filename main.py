"""Точка входа в приложение мультиагентной системы."""
from agents.orchestrator import Orchestrator


def main():
    """Основная функция запуска системы."""
    print("=== Мультиагентная система для автоматизации деятельности должностных лиц ===\n")
    
    # Создаем оркестратор
    orchestrator = Orchestrator()
    
    # Запускаем процесс
    print("Запуск оркестратора...")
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
    
    print("\nСистема завершила работу.")


if __name__ == "__main__":
    main()

