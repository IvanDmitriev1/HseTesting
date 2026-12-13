# ДЗ 6. Аналитическая часть отчёта

Репозиторий: https://github.com/IvanDmitriev1/HseTesting

Фактическая часть: `reports/static-analysis.md`, его собирает CI и выгружает как artifact `static-analysis`. Все шаги проходят на `a2d3d9d`: [запуск 49112108594](https://github.com/IvanDmitriev1/HseTesting/actions/runs/49112108594).

Каждый анализатор исправлен отдельным коммитом. CI останавливается на первом упавшем шаге, поэтому запуск на коммите перед исправлением показывает полный вывод «до» именно этого анализатора. Ссылки на эти запуски стоят в начале разделов с 1 по 7. Номера строк в разделах с 1 по 7 относятся к коду до исправления, в разделе 9 к текущему коду. Вывод «после» есть в успешном запуске на `a2d3d9d`.

## Сводка

Число замечаний на каждом коммите. CI останавливается на первом упавшем шаге, поэтому числа получены локальным запуском каждого анализатора на каждом коммите.

| Коммит | black | flake8 | CCR001 | pyrefly | vulture | bandit |
|---|---|---|---|---|---|---|
| `aa05bdc` исходный | 13 | 56 | 4 | 39 | 39 | 12 |
| `f30f506` black | 0 | 53 | 4 | 18 | 34 | 16 |
| `7dd22fa` flake8 | 0 | 0 | 4 | 15 | 27 | 16 |
| `1f42472` сложность | 0 | 0 | 0 | 17 | 25 | 16 |
| `6354fa1` pyrefly | 0 | 0 | 0 | 0 | 26 | 16 |
| `a3fe6b6` vulture | 0 | 0 | 0 | 0 | 0 | 14 |
| `e282c71` bandit | 0 | 0 | 0 | 0 | 0 | 0 |
| `1d430aa` запуск сервера в CI | 0 | 0 | 0 | 0 | 0 | 0 |
| `dd3afc9` шаги для tests/ | 0 | 0 | 0 | 0 | 0 | 0 |
| `27655b0` vulture tests/ | 0 | 0 | 0 | 0 | 0 | 0 |
| `ec666ad` bandit tests/ | 0 | 0 | 0 | 0 | 0 | 0 |
| `a2d3d9d` pyflakes tests/ | 0 | 0 | 0 | 0 | 0 | 0 |

Числа для tests/ по тем же коммитам: vulture 117 на `dd3afc9` и 0 начиная с `27655b0`, bandit 181 на `27655b0` и 0 начиная с `ec666ad`. Разбор в разделе 7.

Ни один поздний коммит не сломал раннюю проверку. Числа в правых столбцах меняются по трём причинам. Каждый сдвиг проверен сравнением вывода на соседних коммитах.

- На `aa05bdc` `AccountManager.py` не разбирался. После исправления отступа в `f30f506` анализаторы впервые прочитали этот файл. bandit нашёл в нём 4 новых замечания (B101 ×3, B107). vulture увидел, где используются `Account`, его методы и `Optional`, и снял 7 ложных замечаний, но нашёл в файле 2 неиспользуемых импорта (`Dict`, `atexit`). Сдвиг pyrefly разобран в разделе 4.
- Правка под один анализатор закрывала замечания другого. Коммит flake8 убрал 3 ошибки pyrefly (`random`, `timeout`, `time.sleep("5")`) и 7 неиспользуемых импортов, которые видел и vulture. Коммит сложности удалил недостижимый `return 42` и ветку `elif False`, это 2 замечания vulture. Коммит vulture удалил `_private_key` и `ping_server`, а вместе с ними B311 и B602 bandit.
- Две правки сделали видимыми старые проблемы. Рефакторинг сложности добавил pyrefly 2 ошибки (раздел 4), правка pyrefly добавила vulture 1 замечание (раздел 5).

## 1. black

`black --check --diff .`, вывод до: [шаг Black](https://github.com/IvanDmitriev1/HseTesting/actions/runs/47120943836/job/144304469465#step:7:1) на `9552779` (код `aa05bdc` + workflow). 12 файлов к переформатированию, `AccountManager.py` не разбирается: `unindent does not match any outer indentation level (<unknown>, line 117)`, код 123.

Исправлено в `f30f506`:

| Место | Проблема | Исправление |
|---|---|---|
| `AccountManager.py:97` | `def call_register` стоит в колонке 0, вне класса, и следующий метод с отступом 4 ломает разбор на строке 117. Без ошибки разбора `self.call_register(...)` упал бы с `AttributeError`. | Метод перенесён в класс. |
| 12 файлов src и tests | длинные строки, одинарные кавычки, переносы через `\`, нет висячих запятых | Отформатированы black. Смысл не менялся: после black в tests/ изменения только в форматировании. |

Конфигурация black не менялась, длина строки 88 (по умолчанию).

После: `17 files would be left unchanged.`, код 0.

## 2. flake8

`flake8 src --extend-ignore=CCR001`, вывод до: [шаг Flake8](https://github.com/IvanDmitriev1/HseTesting/actions/runs/47123441417/job/144313284816#step:8:1) на `f30f506`. 53 замечания: E501 ×35, F401 ×11, E203 ×4, F821 ×2, F811 ×1.

Исправлено в `7dd22fa`:

| Место | Код | Исправление и причина |
|---|---|---|
| `Account.py:15` | F821 `random` | Баг: `random` не импортирован, любое создание `Account` падало с `NameError`. Неиспользуемый `import string` (F401) заменён на `import random`. |
| `ApiClient.py:27` | F821 `timeout` | Баг: ветка `if timeout == -999: time.sleep("5")` ссылается на несуществующую переменную и передаёт строку в `sleep`. Ветка удалена. |
| `AccountManager.py:1, 2, 4, 5` | F401 | `atexit`, `threading`, `collections`, `typing.Dict` не используются. Удалены. |
| `AccountManager.py:14` | F811 `Lock` | Повторный `from threading import Lock`. Дубликат удалён. |
| `OperationResponse.py:3, 5, 9` | F401 | `Optional`, `Union`, `javaobj`, `JavaInt` не используются. Удалены. |
| `ApiClient.py:1, 2` | F401 | `closing`, `urlencode` не используются. Удалены. |
| `OperationResponse.py:61, 65, 68, 71` | E203 | black пишет срезы как `string[ind + 1 :]`, а pycodestyle считает пробел перед `:` ошибкой. Несовместимость описана в документации black. Правило отключено только для этого файла: `per-file-ignores = src/ru/hse/OperationResponse.py:E203`. |
| 35 строк | E501 | Все строки не длиннее 88 символов, black их уже принял. С пределом 79 flake8 запрещает то, что оставляет black. В `.flake8` задано `max-line-length = 88`. |

После: пустой вывод, код 0.

## 3. Когнитивная сложность

`flake8 src --max-cognitive-complexity=7 --select=CCR001`, вывод до: [шаг Cognitive complexity](https://github.com/IvanDmitriev1/HseTesting/actions/runs/47124915874/job/144318530026#step:9:1) на `7dd22fa`. 4 метода выше порога.

Исправлено в `1f42472`:

| Метод | Сложность до / после | Исправление |
|---|---|---|
| `Account.withdraw` (25) | 11 / 5 | Общая обработка кодов ответа вынесена в `Account._balance_response`. В методе остались только его коды: INCORRECT_SESSION и NO_MONEY. Вложенный `if isinstance` слит с условием через `and`. |
| `Account.deposit` (49) | 8 / 2 | Вся обработка через `_balance_response`. Удалён недостижимый `return 42` после `return`. |
| `Account.get_balance` (69) | 9 / 3 | INCORRECT_SESSION проверяется до `_balance_response`. |
| `OperationResponse.from_string` (53) | 8 / 7 | Удалена ветка `elif False: return 42`. |

Значения «после» получены на `1f42472` командой `flake8 src --select=CCR001 --max-cognitive-complexity=0`, которая печатает сложность каждой функции. У нового `_balance_response` сложность 5.

`_balance_response` обрабатывает CONNECTION_ERROR, NOT_LOGGED, UNDEFINED_ERROR и SUCCEED с телом `float`, всё остальное превращает в INCORRECT_RESPONSE. Для каждого кода ответа результат прежний, это проверено сравнением кода до и после. Например, `deposit` с INCORRECT_SESSION и раньше возвращал INCORRECT_RESPONSE. Тесты в `TestServerlessAccountModuleData.py` покрывают SUCCEED, NO_MONEY, CONNECTION_ERROR, NOT_LOGGED и UNDEFINED_ERROR и проходят. Отдельных тестов на INCORRECT_SESSION и INCORRECT_RESPONSE нет.

После: пустой вывод, код 0. Порог 7 не менялся.

## 4. pyrefly

`pyrefly check`, `pyrefly.toml` из архива задания без изменений. Вывод до: [шаг Pyrefly](https://github.com/IvanDmitriev1/HseTesting/actions/runs/47126149801/job/144322983512#step:10:1) на `1f42472`.

На исходном коммите 39 ошибок. 27 из них вызваны ошибкой отступа из раздела 1 и ушли в `f30f506` вместе с ней: 6 `parse-error`, 17 `missing-attribute` (``Object of class `AccountManager` has no attribute `register_exception` ``) и 4 `bad-return` в `AccountManager.py:97, 117, 138, 153`, в методах, которые сбитый отступ разорвал. После исправления pyrefly прочитал `AccountManager` целиком и нашёл 6 новых ошибок: `bad-argument-type` ×3 в `AccountManager.py` и `bad-index` ×3 в `Client.py`, который берёт срез у `get_exceptions`. Обе группы есть в таблице ниже. Итого 18.

Коммит flake8 убрал ещё 3 ошибки (`unknown-name` для `random` и `timeout`, `bad-argument-type` для `time.sleep("5")`), осталось 15. Коммит сложности добавил 2 `bad-return` в `Account.py:63, 65`. У нового `_balance_response` есть аннотация `-> OperationResponse`, а у старых `withdraw`, `deposit` и `get_balance` её не было, и pyrefly не проверял, что они возвращают. Константы `*_RESPONSE` были объявлены как `= None` и до рефакторинга, аннотация только показала это. На `1f42472` осталось 17.

Исправлено в `6354fa1`:

| Место | Ошибка | Исправление и причина |
|---|---|---|
| `OperationResponse.py:100` | not-callable | Баг: `return sb()`, где `sb` строка. `str(response)` с непустым телом падал с `TypeError`. Вызов убран. |
| `AccountManager.py:77, 123` | bad-argument-count ×2 | Баг: `OperationException(code, response)` при конструкторе с одним аргументом. Вместо регистрации исключения ветка упала бы с `TypeError`. Теперь передаётся `OperationResponse(code, response)`. |
| `AccountManager.py:232, 233` | missing-argument, unexpected-keyword ×2 | Тот же баг в форме `OperationException(code=..., body=...)`. Исправлен так же. |
| `Account.py:63, 65` | bad-return ×2 | Константы вроде `NOT_LOGGED_RESPONSE` объявлены в классе как `= None`, а значения получают после класса. Объявления заменены на `ClassVar["OperationResponse"]`. |
| `AccountManager.py:60, 105` | bad-argument-type ×2 | `get_encoded_password` возвращает `Optional[str]`, а `call_register` и `call_login` ждут `str`. Проверка перенесена в начало: `if not login or (hashed := self.get_encoded_password(password)) is None:`. При пустом пароле ответ прежний, NULL_ARGUMENT. |
| `AccountManager.py:186` | bad-argument-type | У `get_active_session()` не было аннотации. Добавлены `active_session: int \| None` и `-> int \| None`, перед `logout` значение проверяется на `None`. |
| `ApiClient.py:31` | bad-override-param-name | В `IAccountDataSource.deposit` параметр назывался `balance`, в реализации `amount`, и вызов по имени работал только для одного из классов. Параметр интерфейса переименован в `amount`. |
| `Client.py:23, 40, 58` | bad-index ×3 | `get_exceptions` объявлен как `Collection`, а `Client` берёт срез. Метод возвращает `list(...)`, тип исправлен на `list[OperationException]`. |
| `Account.py:17` | unsupported-operation | `[None] * 256` имеет тип `list[None]`, запись строки в элемент ошибочна. Заменено на генератор списка строк. Позже атрибут удалён как мёртвый код (раздел 5). |
| `OperationResponse.py:111` | bad-function-definition | Метод без `self`. Добавлен `@staticmethod`. Позже метод удалён как мёртвый код (раздел 5). |

`# type: ignore` и `# pyrefly: ignore` в проекте нет.

После: `INFO 0 errors (1 warning)`, код 0. Предупреждение `untyped-import`: у `requests` нет пакета заглушек типов `types-requests`. Это не ошибка типизации в коде проекта, и pyrefly не считает его ошибкой.

## 5. vulture

`vulture src`, вывод до: [шаг Vulture](https://github.com/IvanDmitriev1/HseTesting/actions/runs/47128453833/job/144331225552#step:11:1) на `6354fa1`. Белого списка ещё нет, 26 замечаний. Столбец «Шт.» показывает, сколько из них приходится на строку таблицы.

Исправлено в `a3fe6b6`:

| Место | Шт. | Вердикт | Действие и причина |
|---|---|---|---|
| `Account.py:15` `_private_key` | 1 | мёртвый код | 256 псевдослучайных строк считались для каждого аккаунта и нигде не читались. Удалены вместе с `import random`. На `1f42472` vulture атрибут не замечал: цикл `self._private_key[i] = ...` считался чтением. Генератор списка из раздела 4 убрал цикл, и замечание появилось. |
| `ApiClient.py:78` `ping_server` | 1 | мёртвый код | Нигде не вызывался и запускал `Popen(f"ping -1 {host}", shell=True)`, через `host` можно было внедрить команду. Удалён. |
| `OperationResponse.py:110, 114` `helper_function` | 2 | мёртвый код | Неиспользуемый метод (110) возвращал 42, за `return` шёл недостижимый `print` (114). Удалён. |
| `OperationResponse.py:25-34, 128-153` | 16 | мёртвый код | 7 констант `*_RESPONSE` и `NULL_ARGUMENT_EXCEPTION` не используются ни в src, ни в tests. vulture сообщает о каждой дважды: об объявлении в классе (строки 25-34) и о присваивании после класса (строки 128-153). Удалены. Используемые константы оставлены. |
| `Client.py:7` `Client` | 1 | ложное | Класс создают тесты, а скан ограничен src. В whitelist. |
| `Client.py:16` `get_account_manager` | 1 | мёртвый код, оставлен | Ни src, ни tests его не вызывают. Это метод исходного публичного API клиента, удаление изменило бы API. Оставлен и внесён в whitelist. |
| `IAuthorizationSource.py:19`, `ApiClient.py:81` `ping` | 2 | мёртвый код, оставлен | Метод интерфейса `IAuthorizationSource` и его реализация. Внутри проекта не вызывается, оставлен как часть API интерфейса. В whitelist. |
| `IAuthorizationSource.py:20`, `ApiClient.py:81` `retry_count` | 2 | мёртвый код, оставлен | Параметр сигнатуры `ping` в интерфейсе. Реализация обязана его принимать, но не использует: ping всегда шлёт один запрос. В whitelist. |

Отдельной строки `Client` в whitelist нет: строка `Client.get_account_manager` читает имя `Client`, и vulture считает класс используемым.

В CI команда стала `vulture src vulture_whitelist.py`.

После: пустой вывод, код 0.

## 6. bandit

`bandit -r src` без фильтра по уровню, вывод до: [шаг Bandit](https://github.com/IvanDmitriev1/HseTesting/actions/runs/47130467193/job/144338431443#step:12:1) на `a3fe6b6`. 14 замечаний: High 2, Medium 6, Low 6.

Исправлено в `e282c71`:

| Место | Правило | Исправление и причина |
|---|---|---|
| `ApiClient.py:79` | B602 High | `ping` подставлял `host` в командную строку оболочки. Теперь `host` проверяется выражением `[a-zA-Z0-9:.][a-zA-Z0-9.:%_-]*`, `ping` берётся из системного каталога (`%SystemRoot%\System32\ping.exe` или `which("ping", path="/usr/bin:/bin:/usr/sbin:/sbin")`), запуск через `subprocess.run([...], timeout=5)` без оболочки. |
| `ApiClient.py:39` | B501 High | `verify=False` в `deposit` отключал проверку TLS-сертификата. Удалён. |
| `ApiClient.py:19, 35, 52, 68, 87, 102` | B113 Medium ×6 | Без таймаута клиент виснет на недоступном сервере. Добавлены `REQUEST_TIMEOUT = 10` и `timeout=REQUEST_TIMEOUT` во все `requests.post`. |
| `AccountManager.py:131, 157, 184` | B101 Low ×3 | `assert self.server_auth_data is not None` пропадает при `python -O`. Заменён на `_require_auth_source()`, который бросает `RuntimeError("Authorization source is not initialized")`. |
| `AccountManager.py:25` | B107 Low | Пароль по умолчанию `""` в `get_encoded_password`. Заменён на `password: str \| None = None`, поведение то же. |
| `ApiClient.py:1` | B404 Low | Модуль нужен для `ping` без оболочки. Точечный `# nosec B404` с комментарием. |
| `OperationResponse.py:2` | B403 Low | Используется только `pickle.dumps` для своих объектов, ответы сервера разбирает `javaobj.load`. Точечный `# nosec B403` с комментарием. |

После замены `assert` нашёлся ещё один баг: проверки `if answer and isinstance(answer, int)` и `if not active_session` считали сессию с номером 0 отсутствующей, хотя номер 0 допустим. Добавлен класс `SessionId(int)`, у которого `__bool__` всегда `True`, а `call_logout` проверяет `is None`. Тестов на сессию с номером 0 нет, исправление проверено только чтением кода.

Новый `subprocess.run` в `ping` помечен `# nosec B603`: аргументы передаются списком, исполняемый файл из системного каталога, `host` проверен.

После: `No issues identified.`, код 0.

## 7. Анализ tests/

В CI это два шага после bandit: `vulture src tests vulture_whitelist.py` и `bandit -r tests -c bandit-tests.yaml`. src входит в скан vulture, чтобы vulture видел, где тесты используют код из src. Шаги добавлены в `dd3afc9` без исправлений, поэтому вывод «до» есть в CI, как для src: [шаг Vulture (tests)](https://github.com/IvanDmitriev1/HseTesting/actions/runs/49112089050/job/151073983130#step:13:1) на `dd3afc9`, [шаг Bandit (tests)](https://github.com/IvanDmitriev1/HseTesting/actions/runs/49112098085/job/151074013196#step:14:1) на `27655b0`. В `dd3afc9` шаг bandit запускается как `bandit -r tests`: `bandit-tests.yaml` появился позже, вместе с исправлениями bandit. Исправления vulture в `27655b0`, bandit в `ec666ad`.

### vulture

117 замечаний с белым списком из раздела 5 (без него 122: ещё `get_account_manager`, `ping` ×2, `retry_count` ×2): `return_value` ×78, `encoded_password` ×28, `side_effect` ×5, `encodedIncorrect` ×3, `manager`, `server_for_tests`, `activeSession`.

| Замечание | Файлы (кол-во) | Вердикт и действие |
|---|---|---|
| `encoded_password` | ManagerAuth (5), IntegrationAuth (9), IntegrationData (14) | Мёртвый код, остался от перевода тестов с Java: значение вычислялось и не использовалось. `get_encoded_password` чистая функция, удаление ничего не меняет. 28 присваиваний удалены. |
| `encodedIncorrect` | ManagerAuth:48, 96, 131 | То же, 3 присваивания удалены. |
| `manager` | ManagerAuth:282 | `manager = None` нигде не читается. Удалено. |
| `activeSession` | IntegrationAuth:183 | Баг в тесте: `test_client_logout_not_logged_local` писал в `a.activeSession`, а поле `Account` называется `active_session`, так что присваивание создавало лишний атрибут. Имя исправлено. Тест по-прежнему получает NOT_LOGGED, потому что `logout` ищет аккаунт в `active_accounts`. |
| `return_value` | ManagerAuth (11), ModuleData (8), IntegrationAuth (12), IntegrationData (47) | Ложное. Тест задаёт атрибут мока, а читает его `unittest.mock` при вызове. В whitelist: `Mock.return_value`. |
| `side_effect` | ManagerAuth (1), IntegrationAuth (2), IntegrationData (2) | Ложное, та же причина. В whitelist: `Mock.side_effect`. |
| `server_for_tests` | ServerClientSystem:24 | Ложное. Autouse-фикстуру вызывает pytest, по имени её не вызывает никто. В whitelist. |

После удаления присваиваний лишними стали импорты `AccountManager` в IntegrationAuth и IntegrationData и переменная `correct_password`. Удалены.

Белый список сопоставляет только имя атрибута, без класса, поэтому скроет и мёртвый `return_value` в src. Сейчас таких имён в src нет.

После: пустой вывод, код 0. Записи для моков и фикстуры скрывают 84 ложных срабатывания: 78 `return_value`, 5 `side_effect`, 1 `server_for_tests`.

### bandit

`bandit -r tests` без конфига на `27655b0`, 181 замечание, все Low. По правилам: B101 ×142, B105 ×32, B110 ×2, B311 ×2, B404, B603, B607.

| Место | Правило | Вердикт и действие |
|---|---|---|
| все тестовые файлы | B101 ×142 | Ложное: `assert` это механизм проверок pytest, тесты не запускают с `-O`. Отключено в `bandit-tests.yaml`. |
| ManagerAuth (8), IntegrationAuth (8), IntegrationData (16) | B105 ×32 | Ложное: `"somePassword"` и подобные строки это тестовые данные для моков и тестового сервера. Отключено в `bandit-tests.yaml`. Ещё одно срабатывание, на `correct_password`, ушло в `27655b0` вместе с мёртвой переменной. |
| ServerClientSystem:52, 64 | B110 ×2 | Исправлено. `except Exception: pass` при остановке сервера глушил любую ошибку. Заменено на `contextlib.suppress(OSError, ValueError)` для записи `stop` в stdin и `contextlib.suppress(OSError)` для `kill()`. Внешние `except Exception` сужены до `TimeoutExpired` и `(OSError, TimeoutExpired)`. |
| ServerClientSystem:35 | B607 | Исправлено: `java` ищется через `shutil.which("java")`. Если его нет, тест падает с понятным сообщением. |
| ServerClientSystem:72, 86 | B311 ×2 | Точечный `# nosec B311`: `randint` только делает логины уникальными. При двух срабатываниях точечная пометка лучше отключения правила в конфиге. |
| ServerClientSystem:5 | B404 | Точечный `# nosec B404`: фикстура запускает только приложенный jar. |
| ServerClientSystem:35 | B603 | Точечный `# nosec B603`: фиксированный список аргументов. |

B101 и B105 отключены в `bandit-tests.yaml`, потому что 174 одинаковых `# nosec` не несли бы информации. У каждого пропуска в конфиге есть комментарий. Конфиг действует только на tests/, src сканируется с правилами по умолчанию.

После: `No issues identified.`, код 0.

### Остатки, которые vulture не видит

vulture считает имя используемым, если оно читается где угодно в проекте: `init_balance` и `start_balance` читаются в соседних тестах, а `_` vulture пропускает всегда. Поэтому tests/ дополнительно проверены `flake8 tests --select=F` (pyflakes). Этот шаг не входит в цепочку задания. На `ec666ad` он нашёл 13 замечаний, все это мёртвый код от перевода тестов с Java. Исправлено в `a2d3d9d`.

| Место | Исправление |
|---|---|
| ManagerAuth:5 | Неиспользуемый импорт `Account` удалён. |
| ManagerAuth:269 | `data_source = "some_data_source"` удалён. Тест передаёт в `AccountManager` фикстуру `self.data_source`. |
| ManagerAuth:416, ModuleData:164, 214, 306, IntegrationData:193, 431, 557 | Присваивания `delta_correct_deposit`, `init_balance`, `start_balance` удалены. |
| ModuleData:255 | У f-строки без подстановок убран префикс `f`. |
| IntegrationData:261, 346, 532 | `except OperationException as _:` заменён на `except OperationException:`. |

Проверки и ожидаемые значения в тестах не менялись. После: `flake8 tests --select=F` даёт пустой вывод с кодом 0, pytest локально проходит.

## 8. CI

`.github/workflows/static-analysis.yml` запускается на push и pull_request. Ставит Python 3.12, Java 17 и анализаторы, затем по порядку выполняет black, flake8, сложность, pyrefly, vulture, bandit, vulture tests/, bandit tests/, pytest. Перед pytest поднимается приложенный Java-сервер на порту 17000, после тестов он останавливается командой `stop`.

`|| true` и `continue-on-error` нет. Вывод пишется в отчёт через `tee`, поэтому шаг берёт код анализатора из `PIPESTATUS[0]`, записывает его в отчёт и завершается с ним. Публикация отчёта и загрузка artifact стоят с `if: always()` и срабатывают, даже если шаг упал.

На `e282c71` все анализаторы прошли, но [упал pytest](https://github.com/IvanDmitriev1/HseTesting/actions/runs/47138445468): workflow не запускал тестовый сервер. В `1d430aa` добавлен его запуск, и CI стал зелёным. На `dd3afc9` и `27655b0` CI падает на шагах для tests/: это вывод «до» для раздела 7. С `ec666ad` CI снова зелёный. Красный запуск на коммите `6197215` тоже относится к bandit: это первая версия `e282c71` до перезаписи, pytest упал по той же причине.

## 9. Исключения

| Где | Что | Почему |
|---|---|---|
| `.flake8` | `max-line-length = 88` | длина строки black |
| `.flake8` | E203 для `OperationResponse.py` | срезы в стиле black |
| `vulture_whitelist.py` | `Client`, `get_account_manager`, `ping`, `retry_count` | публичный API; `Client` используют тесты |
| `vulture_whitelist.py` | `Mock.return_value`, `Mock.side_effect`, `server_for_tests` | читает `unittest.mock`, вызывает pytest |
| `OperationResponse.py:4` | `# nosec B403` | только `pickle.dumps` своих объектов |
| `ApiClient.py:5` | `# nosec B404` | нужен для `ping` без оболочки |
| `ApiClient.py:103` | `# nosec B603` | список аргументов, системный путь, проверенный `host` |
| `bandit-tests.yaml` | skip B101, B105 | только tests/: assert pytest, тестовые пароли |
| `TestServerClientSystem.py:9, 44` | `# nosec B404`, `# nosec B603` | запуск приложенного jar |
| `TestServerClientSystem.py:78, 93` | `# nosec B311` | случайность только для уникальных логинов |

У каждого `# nosec` указан код правила, строкой выше стоит комментарий с причиной. `# noqa` и `# type: ignore` в проекте нет.

## 10. Тесты

В наборе 71 тест. В CI на Java 17 проходит весь набор, в том числе на `a2d3d9d`, вывод pytest есть в фактической части. Локально, в том числе после очистки tests/ от остатков pyflakes: `69 passed, 2 deselected`. Два системных теста из `TestServerClientSystem.py` локально не запускались: серверу нужна Java 17, а установлена Java 8. Проверки и ожидаемые значения в тестах не менялись, все правки тестов перечислены в разделах 1 и 7.
