"""Клиент для работы с LLM через OpenAI-совместимый API (Ollama/DeepSeek и др.)."""
import json
from pathlib import Path
from urllib.parse import urlparse
from base_agent import BaseAgent
try:
    from openai import OpenAI
except ImportError:
    OpenAI = None


class LLMClient(BaseAgent):
    """Клиент для взаимодействия с LLM через Ollama."""
    
    def __init__(self, config_path: str = None, base_url: str = None, 
                 model: str = None, api_key: str = None):
        """
        Инициализация клиента LLM.
        
        Args:
            config_path: Путь к конфигурационному файлу (опционально)
            base_url: URL Ollama API (если не указан, используется значение по умолчанию или из конфига)
            model: Имя модели для использования (если не указана, используется значение по умолчанию или из конфига)
            api_key: API ключ (для Ollama обычно "ollama")
        """
        super().__init__("LLMClient")
        
        if OpenAI is None:
            raise ImportError(
                "Библиотека 'openai' не установлена. "
                "Установите её командой: pip install openai"
            )
        
        # Значения по умолчанию для параметров генерации (не для подключения)
        default_temperature = 0.7
        default_max_tokens = 1000
        
        # Загружаем конфигурацию из файла, если указан
        if config_path:
            config_path_obj = Path(config_path)
            if config_path_obj.exists():
                self.logger.info(f"Загрузка конфигурации из файла: {config_path}")
                with open(config_path_obj, 'r', encoding='utf-8') as f:
                    config = json.load(f)

                # Новый формат (обязателен):
                # {
                #   "model_type": "ключ_профиля",
                #   "ключ_профиля": { "url": "...", "model": "...", "api_key": "..." },
                #   "temperature": 0.7,
                #   "max_tokens": 1000
                # }
                model_type = config.get("model_type")
                if not model_type:
                    raise ValueError("В конфигурации отсутствует обязательное поле 'model_type'")

                provider_cfg = config.get(model_type)
                if not isinstance(provider_cfg, dict):
                    raise ValueError(f"В конфигурации отсутствует профиль провайдера для key='{model_type}'")

                raw_url = provider_cfg.get("url")
                if not raw_url:
                    raise ValueError("В профиле LLM отсутствует обязательное поле 'url'")
                if not urlparse(raw_url).scheme:
                    raw_url = f"http://{raw_url}"
                if not raw_url.rstrip("/").endswith("/v1"):
                    raw_url = raw_url.rstrip("/") + "/v1"

                profile_model = provider_cfg.get("model")
                if not (model or profile_model):
                    raise ValueError("Не задано имя модели: укажите 'model' в профиле или передайте в конструктор")

                self.base_url = base_url or raw_url
                self.model = model or profile_model
                self.api_key = api_key or provider_cfg.get("api_key", "")
                self.default_temperature = config.get("temperature", default_temperature)
                self.default_max_tokens = config.get("max_tokens", default_max_tokens)
                fc_max_steps_value = int(config.get("fc_max_steps", 8))
                if fc_max_steps_value <= 1:
                    raise ValueError(
                        f"fc_max_steps должен быть больше 1 (получено {fc_max_steps_value}). "
                        f"При fc_max_steps=1 недостаточно итераций для сбора данных и обработки."
                    )
                self.fc_max_steps = fc_max_steps_value
                self.logger.info(f"Конфигурация (профиль {model_type}): base_url={self.base_url}, модель={self.model}")
            else:
                self.logger.warning(f"Конфигурационный файл не найден: {config_path}, используются значения по умолчанию")
                # Если base_url передан явно, используем его; иначе собираем из host и port
                if base_url:
                    self.base_url = base_url
                    config_host = default_host
                    config_port = default_port
                else:
                    config_host = default_host
                    config_port = default_port
                    self.base_url = f"http://{config_host}:{config_port}/v1"
                self.model = model or default_model
                self.api_key = api_key or default_api_key
                self.default_temperature = default_temperature
                self.default_max_tokens = default_max_tokens
        else:
            # Без файла конфигурации работа не допускается (явное требование)
            raise ValueError("Требуется конфигурационный файл LLM в новом формате с 'model_type' и профилем провайдера")
        
        self.logger.info(f"Инициализация LLM клиента. URL: {self.base_url}, Модель: {self.model}")
        
        try:
            self.client = OpenAI(
                base_url=self.base_url,
                api_key=self.api_key
            )
            self.logger.info("LLM клиент успешно инициализирован")
        except Exception as e:
            self.logger.error(f"Ошибка при инициализации LLM клиента: {e}")
            raise
    
    def process(self, prompt: str, system_prompt: str = None, temperature: float = None, max_tokens: int = None) -> str:
        """
        Отправка запроса к LLM.
        
        Args:
            prompt: Текст запроса
            system_prompt: Системный промпт (необязательно)
            temperature: Температура генерации (0.0-1.0). Если не указана, используется значение из конфига
            max_tokens: Максимальное количество токенов в ответе. Если не указано, используется значение из конфига
        
        Returns:
            Ответ от LLM
        """
        # Используем значения по умолчанию из конфига, если не указаны
        if temperature is None:
            temperature = self.default_temperature
        if max_tokens is None:
            max_tokens = self.default_max_tokens
        
        self.logger.info(f"Отправка запроса к LLM. Модель: {self.model}")
        self.logger.debug(f"Промпт: {prompt[:100]}..." if len(prompt) > 100 else f"Промпт: {prompt}")
        self.logger.debug(f"URL соединения: {self.base_url}, API ключ: {'***' if self.api_key else 'нет'}")
        
        try:
            messages = []
            
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            
            messages.append({"role": "user", "content": prompt})
            
            self.logger.debug(f"Параметры запроса: model={self.model}, temperature={temperature}, max_tokens={max_tokens}")
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens
            )
            
            result = response.choices[0].message.content
            self.logger.info(f"Получен ответ от LLM. Длина ответа: {len(result)} символов")
            self.logger.debug(f"Ответ: {result[:200]}..." if len(result) > 200 else f"Ответ: {result}")
            
            return result
            
        except Exception as e:
            import traceback
            error_type = type(e).__name__
            error_details = str(e)
            self.logger.error(f"Ошибка при обращении к LLM: {error_type}: {error_details}")
            self.logger.debug(f"Полный traceback ошибки:\n{traceback.format_exc()}")
            # Для HTTP ошибок добавляем больше информации
            if hasattr(e, 'status_code'):
                self.logger.debug(f"HTTP статус код: {e.status_code}")
            if hasattr(e, 'response') and e.response:
                try:
                    self.logger.debug(f"HTTP ответ: {e.response.text[:500]}")
                except:
                    pass
            raise
    
    def check_connection(self) -> bool:
        """
        Проверка подключения к Ollama.
        
        Returns:
            True если подключение успешно, False иначе
        """
        self.logger.info("Проверка подключения к LLM API...")
        
        try:
            self.logger.debug(f"Проверка соединения: URL={self.base_url}, модель={self.model}")
            # Пробуем отправить простой запрос
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": "Тест"}],
                max_tokens=10
            )
            self.logger.info("Подключение к LLM API успешно")
            return True
        except Exception as e:
            import traceback
            error_type = type(e).__name__
            error_details = str(e)
            self.logger.error(f"Ошибка подключения к LLM API: {error_type}: {error_details}")
            self.logger.debug(f"Полный traceback ошибки:\n{traceback.format_exc()}")
            # Для HTTP ошибок добавляем больше информации
            if hasattr(e, 'status_code'):
                self.logger.debug(f"HTTP статус код: {e.status_code}")
            if hasattr(e, 'response') and e.response:
                try:
                    self.logger.debug(f"HTTP ответ: {e.response.text[:500]}")
                except:
                    pass
            return False

