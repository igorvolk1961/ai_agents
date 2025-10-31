import sys
from logger import setup_logger
from ai_agents.orchestrator_agent import OrchestratorAgent

def main():
    logger = setup_logger()
    logger.info("Старт AI orchestration main_ai.py")
    # if len(sys.argv) > 1:
    #     task = " ".join(sys.argv[1:])
    # else:
    #     print("Введите задачу для OrchestratorAgent:")
    #     task = input().strip()
    task = "Сформировать наряд-допуск на выполнение работ согласно плану-графику работ и регламенту безопасности"
    logger.info(f"Поступившая задача: {task}")
    try:
        orchestrator = OrchestratorAgent()
        result = orchestrator.process(task)
    except Exception as e:
        logger.error(f"Ошибка исполнения AI: {e}")
        print(f"Произошла ошибка исполнения AI: {e}")
        sys.exit(1)
    if isinstance(result, dict) and result.get("documents"):
        print("\nAI успешно сгенерировал документы:")
        for doc in result["documents"]:
            print("-", doc)
        logger.info(f"AI сгенерировал документы: {result['documents']}")
    elif isinstance(result, dict) and result.get("error"):
        print(f"Задача не выполнена: {result.get('message')}")
        logger.warning(f"Причина отказа: {result}")
    else:
        print(f"AI завершил без результата: {result}")
        logger.warning(f"AI завершил без результата: {result}")

if __name__ == "__main__":
    main()