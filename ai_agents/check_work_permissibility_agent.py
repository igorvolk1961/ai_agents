"""AI-агент для проверки допустимости работ с использованием LLM для работы с произвольной структурой данных."""
import json
from typing import Dict, Any

from logger import get_logger
from ai_agents.base_ai_agent import BaseAIAgent


class CheckWorkPermissibilityAgent(BaseAIAgent):
    """AI-агент для проверки допустимости работ согласно регламенту и погодным условиям."""
    
    def __init__(self, name: str = "CheckWorkPermissibilityAgent") -> None:
        super().__init__(name=name)
        self.logger = get_logger(name)
        self._system_prompt = (
            "Ты эксперт по анализу допустимости строительных работ в зависимости от погодных условий. "
            "Твоя задача: проанализировать структуру входных данных (план работ, регламент, погода) "
            "и определить, какие ЗАПЛАНИРОВАННЫЕ работы разрешены, а какие заблокированы.\n\n"
            "КРИТИЧЕСКИ ВАЖНО:\n"
            "- Проверяй ТОЛЬКО те работы, которые действительно запланированы (указаны в planned_works как True, присутствуют в списке, или явно указаны как запланированные)\n"
            "- Работы, которые НЕ запланированы (False, отсутствуют в плане) НЕ должны проверяться и НЕ должны попадать ни в allowed_works, ни в blocked_works\n"
            "- В blocked_works попадают ТОЛЬКО те работы, которые были запланированы, но запрещены из-за погодных условий\n"
            "- В allowed_works попадают ТОЛЬКО те работы, которые были запланированы и разрешены при текущей погоде\n\n"
            "Алгоритм анализа:\n"
            "1. Извлеки из planned_works список ЗАПЛАНИРОВАННЫХ работ (те, что указаны как True, присутствуют в списке или явно указаны)\n"
            "2. Для каждой ЗАПЛАНИРОВАННОЙ работы найди в регламенте правила (какие погодные условия разрешены)\n"
            "3. Сравни текущую погоду с разрешенными условиями для каждой ЗАПЛАНИРОВАННОЙ работы\n"
            "4. Верни результат в формате JSON:\n"
            "   - work_status: список объектов {work_type, work_name, allowed, reason} ТОЛЬКО для запланированных работ\n"
            "   - allowed_works: список названий ЗАПЛАНИРОВАННЫХ и разрешенных работ\n"
            "   - blocked_works: список названий ЗАПЛАНИРОВАННЫХ, но заблокированных работ\n"
            "   - has_blocked: булево значение (есть ли заблокированные ЗАПЛАНИРОВАННЫЕ работы)\n"
            "   - reasoning: текстовое объяснение результатов анализа\n\n"
            "Важно: работай с любым форматом входных данных, извлекай информацию гибко, но проверяй только запланированные работы."
        )
    
    def process(self, planned_works: Dict[str, Any], regulations: Dict[str, Any], weather: str) -> Dict[str, Any]:
        """
        Проверяет разрешенность работ с использованием LLM для анализа произвольной структуры данных.
        
        Args:
            planned_works: Словарь с запланированными работами (может иметь любую структуру)
            regulations: Регламент с правилами (может иметь любую структуру)
            weather: Метеорологическая сводка (строка)
        
        Returns:
            Словарь с результатами проверки:
            {
                "work_status": [...],
                "allowed_works": list[str],
                "blocked_works": list[str],
                "has_blocked": bool,
                "reasoning": str
            }
        """
        prompt = (
            f"Проанализируй допустимость ЗАПЛАНИРОВАННЫХ работ и верни результат в формате JSON.\n\n"
            f"План работ (JSON):\n{json.dumps(planned_works, ensure_ascii=False, indent=2)}\n\n"
            f"Регламент (JSON):\n{json.dumps(regulations, ensure_ascii=False, indent=2)}\n\n"
            f"Текущая погода: {weather}\n\n"
            f"ВАЖНО: Проверяй ТОЛЬКО запланированные работы. Если работа не запланирована (False, отсутствует в плане), "
            f"её не нужно проверять, и она НЕ должна попадать в результаты.\n\n"
            f"Определи:\n"
            f"1. Какие работы ЗАПЛАНИРОВАНЫ (извлеки из planned_works только те, что указаны как запланированные)\n"
            f"2. Правила из регламента для каждого ЗАПЛАНИРОВАННОГО типа работ\n"
            f"3. Разрешены ли ЗАПЛАНИРОВАННЫЕ работы при текущей погоде\n\n"
            f"Верни результат в формате JSON:\n"
            f"- work_status: список ТОЛЬКО для запланированных работ\n"
            f"- allowed_works: список ЗАПЛАНИРОВАННЫХ и разрешенных работ\n"
            f"- blocked_works: список ЗАПЛАНИРОВАННЫХ, но заблокированных работ (НЕ включай незапланированные работы!)\n"
            f"- has_blocked: есть ли заблокированные запланированные работы\n"
            f"- reasoning: объяснение\n\n"
            f'Формат JSON: {{"work_status": [...], "allowed_works": [...], "blocked_works": [...], "has_blocked": bool, "reasoning": "..."}}'
        )
        
        try:
            response = self.llm_client.process(prompt, system_prompt=self._system_prompt)
            
            # Пытаемся извлечь JSON из ответа
            response_text = response.strip()
            
            # Если ответ начинается с markdown кода, извлекаем JSON
            if "```json" in response_text:
                start = response_text.find("```json") + 7
                end = response_text.find("```", start)
                response_text = response_text[start:end].strip()
            elif "```" in response_text:
                start = response_text.find("```") + 3
                end = response_text.find("```", start)
                response_text = response_text[start:end].strip()
            
            # Если JSON обернут в тексте, пытаемся найти его
            if "{" in response_text:
                start = response_text.find("{")
                end = response_text.rfind("}") + 1
                response_text = response_text[start:end]
            
            result = json.loads(response_text)
            
            # Валидация структуры результата
            if not isinstance(result, dict):
                raise ValueError("Результат не является словарем")
            
            # Убеждаемся, что все необходимые поля присутствуют
            required_fields = ["work_status", "allowed_works", "blocked_works", "has_blocked", "reasoning"]
            for field in required_fields:
                if field not in result:
                    if field == "has_blocked":
                        result["has_blocked"] = len(result.get("blocked_works", [])) > 0
                    elif field == "reasoning":
                        result["reasoning"] = f"Проанализировано {len(result.get('work_status', []))} видов работ."
                    else:
                        result[field] = [] if field.endswith("_works") else []
            
            return result
            
        except json.JSONDecodeError as e:
            self.logger.error(f"Ошибка парсинга JSON ответа от LLM: {e}")
            self.logger.debug(f"Ответ LLM: {response[:500]}")
            # Fallback: возвращаем ошибку в структурированном виде
            return {
                "work_status": [],
                "allowed_works": [],
                "blocked_works": [],
                "has_blocked": False,
                "reasoning": f"Ошибка анализа: не удалось распарсить ответ LLM"
            }
        except Exception as e:
            self.logger.error(f"Ошибка при проверке допустимости работ: {e}")
            raise RuntimeError(f"Ошибка при проверке допустимости работ: {e}")

