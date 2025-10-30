"""Базовый класс для всех AI агентов с function calling."""
import json
from abc import ABC
from typing import Dict, List, Callable, Any, Optional
from pathlib import Path
import sys

# Добавляем корневую директорию в путь для импорта
sys.path.insert(0, str(Path(__file__).parent.parent))

from base_agent import BaseAgent
from backends.llm_client import LLMClient


class BaseAIAgent(BaseAgent, ABC):
    """Базовый класс для AI агентов с поддержкой function calling."""

    def __init__(self, name: str, llm_client: LLMClient = None, config_path: str = None):
        """
        Инициализация AI агента.

        Args:
            name: Имя агента
            llm_client: Клиент LLM (если не указан, создается новый)
            config_path: Путь к конфигурационному файлу LLM (если не указан, используется "data/llm_config.json")
        """
        super().__init__(name)
        
        if llm_client:
            self.llm_client = llm_client
        else:
            if config_path is None:
                config_path = "data/llm_config.json"
            self.llm_client = LLMClient(config_path=config_path)
        
        # Словарь для хранения функций function calling
        # Ключ - имя функции, значение - объект функции
        self._functions: Dict[str, Callable] = {}
        # Список определений функций в формате OpenAI
        self._function_definitions: List[Dict] = []

    def register_function(self, func: Callable, func_def: Dict):
        """
        Регистрация функции для function calling.

        Args:
            func: Функция Python (callable)
            func_def: Определение функции в формате OpenAI (с описанием и параметрами)
        """
        func_name = func_def["function"]["name"]
        self._functions[func_name] = func
        self._function_definitions.append(func_def)
        self.logger.debug(f"Зарегистрирована функция: {func_name}")

    def _execute_function(self, func_name: str, arguments: Dict[str, Any]) -> Any:
        """
        Выполнение зарегистрированной функции.

        Args:
            func_name: Имя функции
            arguments: Аргументы для функции

        Returns:
            Результат выполнения функции
        """
        if func_name not in self._functions:
            raise ValueError(f"Функция {func_name} не зарегистрирована")
        
        func = self._functions[func_name]
        self.logger.debug(f"Выполнение функции: {func_name} с аргументами: {arguments}")
        
        try:
            result = func(**arguments)
            self.logger.debug(f"Функция {func_name} выполнена успешно")
            return result
        except Exception as e:
            self.logger.error(f"Ошибка при выполнении функции {func_name}: {e}")
            raise

    

    def _process_function_calls(self, function_calls: List[Dict]) -> List[Dict]:
        """
        Обработка вызовов функций от LLM.

        Args:
            function_calls: Список вызовов функций от LLM

        Returns:
            Список результатов выполнения функций в формате для LLM
        """
        results = []
        for func_call in function_calls:
            func_name = func_call["name"]
            arguments = func_call["arguments"]
            
            try:
                self.logger.debug("Executing tool: %s args=%s", func_name, arguments)
                # Выполняем функцию
                func_result = self._execute_function(func_name, arguments)
                
                # Результат должен быть JSON-сериализуемым
                if isinstance(func_result, (dict, list, str, int, float, bool, type(None))):
                    result_value = func_result
                else:
                    # Если результат не JSON-сериализуем, преобразуем в строку
                    result_value = str(func_result)
                
                preview = result_value
                if isinstance(result_value, str) and len(result_value) > 200:
                    preview = result_value[:200] + "..."
                self.logger.debug("Tool success: %s result_preview=%s", func_name, preview)

                results.append({
                    "tool_call_id": func_call["id"],
                    "role": "tool",
                    "name": func_name,
                    "content": json.dumps(result_value, ensure_ascii=False)
                })
                
            except Exception as e:
                self.logger.error(f"Ошибка при выполнении функции {func_name}: {e}")
                results.append({
                    "tool_call_id": func_call["id"],
                    "role": "tool",
                    "name": func_name,
                    "content": json.dumps({"error": str(e)}, ensure_ascii=False)
                })
        
        return results

    def _call_llm_with_messages(
        self,
        messages: List[Dict],
        tools: List[Dict] = None,
        temperature: float = None,
        max_tokens: int = None,
    ) -> Dict:
        """Вызов LLM с уже подготовленной историей сообщений (messages)."""
        try:
            request_params = {
                "model": self.llm_client.model,
                "messages": messages,
            }
            if temperature is not None:
                request_params["temperature"] = temperature
            if max_tokens is not None:
                request_params["max_tokens"] = max_tokens
            if tools:
                request_params["tools"] = tools
                request_params["tool_choice"] = "auto"

            self.logger.debug(
                "FC(request-by-messages): model=%s, tools=%s, msgs=%d",
                request_params.get("model"),
                ",".join([t.get("function", {}).get("name", "?") for t in (tools or [])]) if tools else "-",
                len(messages),
            )

            response = self.llm_client.client.chat.completions.create(**request_params)
            message = response.choices[0].message
            result = {
                "content": message.content,
                "function_calls": []
            }
            content_preview = message.content or ""
            if isinstance(content_preview, str) and len(content_preview) > 300:
                content_preview = content_preview[:300] + "..."
            self.logger.debug("FC assistant content preview: %s", content_preview)

            if hasattr(message, 'tool_calls') and message.tool_calls:
                self.logger.debug("FC tool_calls detected: %d", len(message.tool_calls))
                for tool_call in message.tool_calls:
                    func_name = tool_call.function.name
                    try:
                        arguments = json.loads(tool_call.function.arguments)
                    except json.JSONDecodeError as e:
                        self.logger.error(f"Ошибка парсинга аргументов функции {func_name}: {e}")
                        raise ValueError(f"Неверный формат аргументов функции {func_name}")
                    result["function_calls"].append({
                        "id": tool_call.id,
                        "name": func_name,
                        "arguments": arguments
                    })
            else:
                self.logger.debug("FC tool_calls: none")

            return result
        except Exception as e:
            self.logger.error(f"Ошибка при обращении к LLM с функциями (messages): {e}")
            raise

    def run_function_call_loop(
        self,
        system_prompt: str,
        user_prompt: str,
        tools: List[Dict] = None,
        max_steps: int = None,
        temperature: float = None,
        max_tokens: int = None,
    ) -> Dict:
        """Общий цикл function calling для всех агентов.

        Возвращает словарь:
          {
            "messages": List[Dict],
            "tool_results_messages": List[Dict]
          }
        """
        messages: List[Dict] = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": user_prompt})

        tool_results_messages: List[Dict] = []

        steps_limit = max_steps if isinstance(max_steps, int) and max_steps > 0 else int(getattr(self.llm_client, "fc_max_steps", 8))
        for step in range(1, steps_limit + 1):
            self.logger.info("FC loop step %d/%d", step, steps_limit)
            result = self._call_llm_with_messages(
                messages=messages,
                tools=tools or self._function_definitions,
                temperature=temperature,
                max_tokens=max_tokens,
            )

            # Добавляем ответ ассистента в историю (обязательно ДО сообщений tool)
            assistant_msg: Dict[str, Any] = {"role": "assistant", "content": result.get("content") or ""}
            if result.get("function_calls"):
                # Подготовим структуру tool_calls, чтобы последующие tool-сообщения были валидны
                tool_calls_struct = []
                for fc in result["function_calls"]:
                    try:
                        args_json = json.dumps(fc.get("arguments", {}), ensure_ascii=False)
                    except Exception:
                        args_json = "{}"
                    tool_calls_struct.append({
                        "id": fc.get("id"),
                        "type": "function",
                        "function": {
                            "name": fc.get("name"),
                            "arguments": args_json,
                        },
                    })
                assistant_msg["tool_calls"] = tool_calls_struct
            messages.append(assistant_msg)

            # Если инструментов не вызвано — останавливаем цикл
            if not result.get("function_calls"):
                self.logger.info("FC loop: инструментов не вызвано, остановка")
                break

            self.logger.info("FC loop: вызвано инструментов: %d", len(result["function_calls"]))
            step_tool_results = self._process_function_calls(result["function_calls"])
            tool_results_messages.extend(step_tool_results)

            # Добавляем результаты инструментов в историю и продолжаем
            messages.extend(step_tool_results)

        return {
            "messages": messages,
            "tool_results_messages": tool_results_messages,
        }

