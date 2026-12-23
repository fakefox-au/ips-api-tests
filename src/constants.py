BASE_URL = "https://ips.alexgallax-edu.ru"
API_PREFIX = "/api/v1/pumps"
REQUEST_TIMEOUT = 10.0

GLUCOSE_UNIT = "mmol/L"

# Границы уровней глюкозы, подтверждённые на стенде:
# low <= 4.5, normal с 4.55 до 9.9, high с 10.0
CRITICAL_LOW_GLUCOSE_VALUE = 2.0
WARNING_LOW_GLUCOSE_VALUE = 3.0
NOTIFICATION_LOW_GLUCOSE_VALUE = 4.0
NORMAL_GLUCOSE_VALUE = 5.5
NOTIFICATION_HIGH_GLUCOSE_VALUE = 10.0
CRITICAL_HIGH_GLUCOSE_VALUE = 20.0

CRITICAL_LOW_MESSAGE = "Критическое понижение уровня глюкозы!"
WARNING_LOW_MESSAGE = "Существенное понижение уровня глюкозы"
NOTIFICATION_LOW_MESSAGE = "Понижение уровня глюкозы"
NORMAL_MESSAGE = "Уровень глюкозы в норме"
NOTIFICATION_HIGH_MESSAGE = "Повышение уровня глюкозы"
WARNING_HIGH_MESSAGE = "Существенное повышение уровня глюкозы"
CRITICAL_HIGH_MESSAGE = "Критическое повышение уровня глюкозы!"

INSULIN_BLOCKED_ACTION = "Подача инсулина заблокирована"
MINIMAL_INSULIN_ACTION = "Минимальная подача инсулина"
AUTO_SLOWDOWN_ACTION = "Автоматическое снижение скорости подачи инсулина"
NORMAL_ACTION = "Штатная подача инсулина"
AUTO_SPEEDUP_ACTION = (
    "Автоматическое увеличение скорости подачи инсулина. Рекомендовано разовое введение."
)
MAX_INSULIN_ACTION = "Максимальная скорость подачи инсулина"

CRITICAL_LEVEL_STR = "Критический"
WARNING_LEVEL_STR = "Предупреждение"
NOTIFICATION_LEVEL_STR = "Оповещение"

BLOCK_RESET_OK_MESSAGE = "Блокировка помпы снята"
BLOCK_RESET_REFUSED_MESSAGE = "Блокировка помпы не может быть снята при текущем уровне глюкозы"

METHOD_NOT_ALLOWED_DETAIL = "Method Not Allowed"
