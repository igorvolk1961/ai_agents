"""Модуль для настройки логирования системы (конфиг из data/logging_config.json)."""
import logging
import os
import json
from pathlib import Path
from datetime import datetime


def setup_logger(
    config_path: str = "data/logging_config.json",
) -> logging.Logger:
    """
    Настройка логирования системы.
    
    Args:
        log_dir: Директория для сохранения логов
        log_level: Уровень логирования
        clear_old_logs: Если True, очищает старые логи при каждом запуске (по умолчанию True)
    
    Returns:
        Настроенный логгер
    """
    # Загружаем конфигурацию
    log_dir = "logs"
    clear_old_logs = True
    file_level_name = "INFO"
    console_level_name = "INFO"
    fmt = '%(asctime)s - [%(levelname)s] - %(name)s - %(message)s'
    datefmt = '%Y-%m-%d %H:%M:%S'

    cfg_path = Path(config_path)
    if cfg_path.exists():
        try:
            with open(cfg_path, 'r', encoding='utf-8') as f:
                cfg = json.load(f)
            log_dir = cfg.get("log_dir", log_dir)
            clear_old_logs = bool(cfg.get("clear_old_logs", clear_old_logs))
            file_level_name = cfg.get("file_level", file_level_name)
            console_level_name = cfg.get("console_level", console_level_name)
            fmt = cfg.get("format", fmt)
            datefmt = cfg.get("datefmt", datefmt)
        except Exception:
            pass

    level_map = {
        "CRITICAL": logging.CRITICAL,
        "ERROR": logging.ERROR,
        "WARNING": logging.WARNING,
        "INFO": logging.INFO,
        "DEBUG": logging.DEBUG,
    }
    file_level = level_map.get(str(file_level_name).upper(), logging.INFO)
    console_level = level_map.get(str(console_level_name).upper(), logging.INFO)

    # Создаем директорию для логов
    log_path = Path(log_dir)
    
    # Создаем директорию (если не существует)
    log_path.mkdir(exist_ok=True)
    
    # Очищаем старые логи, если включена очистка
    if clear_old_logs:
        try:
            # Удаляем все файлы с расширением .log
            for log_file in log_path.glob("*.log"):
                if log_file.is_file():
                    log_file.unlink()
        except Exception as e:
            # Если не удалось очистить, продолжаем работу без ошибки
            pass
    
    # Формируем имя файла с текущей датой
    log_filename = datetime.now().strftime("system_%Y%m%d_%H%M%S.log")
    log_filepath = log_path / log_filename
    
    # Создаем форматтер
    formatter = logging.Formatter(fmt, datefmt=datefmt)
    
    # Создаем логгер
    logger = logging.getLogger('multi_agent_system')
    logger.setLevel(min(file_level, console_level))
    
    # Удаляем старые обработчики, если есть
    logger.handlers.clear()
    
    # Обработчик для записи в файл
    file_handler = logging.FileHandler(log_filepath, encoding='utf-8')
    file_handler.setLevel(file_level)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    
    # Обработчик для вывода в консоль
    # Устанавливаем правильную кодировку для Windows консоли
    import sys
    if sys.platform == 'win32':
        try:
            # Пытаемся установить UTF-8 кодировку для консоли Windows
            import io
            sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
            sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
        except:
            pass
    
    console_handler = logging.StreamHandler()
    console_handler.setLevel(console_level)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    logger.info(f"Логирование инициализировано. Файл лога: {log_filepath}")
    
    return logger


def get_logger(name: str = None) -> logging.Logger:
    """
    Получить логгер для использования в модулях.
    
    Args:
        name: Имя логгера (обычно имя модуля или класса)
    
    Returns:
        Логгер с указанным именем
    """
    if name:
        return logging.getLogger(f'multi_agent_system.{name}')
    return logging.getLogger('multi_agent_system')

