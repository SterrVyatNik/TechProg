# Лабораторная работа № 2

**Архив полевой станции**

На странице можно искать опубликованные наблюдения и открывать памятку. Данные учебные. Сервер слушает `127.0.0.1:8000`. Нужен Python 3.9 или новее, сторонние библиотеки не нужны.

На GitHub можно скачать проект через **Code → Download ZIP**. Распакуй архив и открой терминал в папке, где лежит каталог `lab2`. Все команды ниже выполняются из этой папки. Если команда `python` не найдена, попробуй `py` в Windows или `python3` в Linux и macOS.

## 1. Запуск приложения

```bash
python lab2/app.py
```

Открой [127.0.0.1:8000](http://127.0.0.1:8000). Введи `North`, чтобы найти наблюдение станции `North-01`, и открой памятку по ссылке на странице.

## 2. Эксплуатация

Оставь сервер включённым и запусти скрипт во втором терминале.

```bash
python lab2/exploit.py
```

- **SQL Injection.** Поисковая строка вставляется прямо в SQL. Ввод `' OR 1=1 -- ` закрывает кавычку, добавляет истинное условие и комментирует остаток запроса, включая `published = 1`. Поэтому в ответе появляется черновик с меткой `DRAFT-RIDGE-04`.
- **Path Traversal.** Параметр `file` используется как имя файла. Значение `../guides-private/calibration.txt` выводит путь из папки памяток. Сервер проверяет границу всей папки данных, поэтому возвращает служебный файл с меткой `PRIVATE-CAL-42`.

## 3. Исправление и повторная проверка

Останови сервер через `Ctrl+C`. Для применения патча нужен Git.

```bash
git apply --check lab2/patch.diff
git apply lab2/patch.diff
python lab2/app.py
```

В исправленном запросе поисковая строка передаётся отдельным параметром `?`. Для памяток сервер проверяет, что полный путь после `resolve()` находится внутри папки `guides`.

Во втором терминале снова запусти скрипт с параметром `--expect patched`.

```bash
python lab2/exploit.py --expect patched
```

| Проверка | До исправления | После исправления |
| --- | --- | --- |
| Обычный поиск и открытие памятки | HTTP 200 | HTTP 200 |
| Прямой поиск черновика | HTTP 200, черновика нет | HTTP 200, черновика нет |
| SQL Injection | HTTP 200, виден черновик | HTTP 200, черновика нет |
| Path Traversal | HTTP 200, виден служебный файл | HTTP 403, файл недоступен |

Скрипт проверяет коды HTTP и наличие меток. `[OK]` означает, что результат совпал с ожидаемым для выбранной версии.

Источники OWASP Top 10:2021 — [A03 Injection (CWE-89)](https://top10.owasp.org/2021/A03_2021-Injection/) и [A01 Broken Access Control (CWE-22)](https://top10.owasp.org/2021/A01_2021-Broken_Access_Control/).

## 4. Пример выполнения программы
<img width="902" height="559" alt="image" src="https://github.com/user-attachments/assets/3ed5d605-edf9-49e0-9f4e-51b681eafdc4" />
<img width="896" height="584" alt="image" src="https://github.com/user-attachments/assets/6ed5d355-870d-4ae7-800c-502ec92aeb9d" />

По ссылке: http://127.0.0.1:8000/guide?file=../guides-private/calibration.txt
http://127.0.0.1:8000/guide?file=../guides-private/calibration.txt
<img width="460" height="65" alt="image" src="https://github.com/user-attachments/assets/2c5cab4f-d1d4-49f1-8092-ca68bad7771f" />
