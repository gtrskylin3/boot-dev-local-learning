import os

# Константы для цветов ANSI
C_BLUE = "\033[94m"
C_GREEN = "\033[92m"
C_YELLOW = "\033[93m"
C_RED = "\033[91m"
C_BOLD = "\033[1m"
C_END = "\033[0m"

# Папки, которые следует игнорировать
IGNORED_DIRS = {"__pycache__", ".git", ".qwen", "node_modules", ".venv", "venv"}

# Шаблоны для разных языков
TEMPLATES = {
    "python": {
        "main": "",
        "test": """# Вставь сюда код теста с сайта Boot.dev
from main import *

def main():
    pass

# --- AUTO-GENERATED ---
import sys, os
current_file_path = os.path.abspath(__file__)
# 4 уровня вверх: l1 → module → course → project_root (где updater.py)
course_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(current_file_path))))
sys.path.append(course_root)
try:
    from updater import run_test
    if __name__ == "__main__":
        run_test(main)
except ImportWarning:
    print("updater.py not found in course root")
""",
        "main_file": "main.py",
        "test_file": "main_test.py",
    },
    "go": {
        "main": "package main\n",
        "test": "package main\n\n// Вставь сюда код теста с сайта Boot.dev\n",
        "main_file": "main.go",
        "test_file": "test.go",
    },
    "javascript": {
        "main": "// Вставь сюда код решения\n",
        "test": "// Вставь сюда код теста с сайта Boot.dev\n",
        "main_file": "main.js",
        "test_file": "test.js",
    },
    "rust": {
        "main": "// Вставь сюда код решения\n",
        "test": "// Вставь сюда код теста с сайта Boot.dev\n",
        "main_file": "main.rs",
        "test_file": "test.rs",
    },
}

LANGUAGE_CHOICES = {
    "1": "python",
    "2": "go",
    "3": "javascript",
    "4": "rust",
}

def get_root_directories():
    """Получает список папок в текущей директории, игнорируя скрытые и системные."""
    return [d for d in os.listdir(".") if os.path.isdir(d) 
            and not d.startswith(".") 
            and d not in IGNORED_DIRS]


def create_module_structure(root_dir, module_name, lesson_count, lang="python"):
    template = TEMPLATES.get(lang, TEMPLATES["python"])
    main_file = template["main_file"]
    test_file = template["test_file"]
    main_content = template["main"]
    test_content = template["test"]
    
    # Создаем корень курса ПЕРЕД подсчётом модулей
    if not os.path.exists(root_dir):
        os.makedirs(root_dir)
        print(
            f"{C_GREEN}[+]{C_END} Создана директория курса: {C_BOLD}{root_dir}{C_END}"
        )

    # Авто-нумерация модуля (после создания папки курса)
    existing_modules = [
        d for d in os.listdir(root_dir) if os.path.isdir(os.path.join(root_dir, d))
    ]
    prefix = f"{len(existing_modules) + 1:02d}_"
    full_module_name = prefix + module_name.replace(" ", "_")

    target_path = os.path.join(root_dir, full_module_name)

    # Создаем папку модуля
    if not os.path.exists(target_path):
        os.makedirs(target_path)
        print(f"{C_GREEN}[+]{C_END} Создан модуль: {C_BLUE}{target_path}{C_END}")
    else:
        print(
            f"\n{C_YELLOW}[!] Модуль '{full_module_name}' уже существует в '{root_dir}'{C_END}"
        )

    print(f"{C_BOLD}Прогресс по урокам:{C_END}")
    for i in range(1, lesson_count + 1):
        lesson_dir = os.path.join(target_path, f"l{i}")
        if not os.path.exists(lesson_dir):
            os.makedirs(lesson_dir)
            with open(os.path.join(lesson_dir, main_file), "w", encoding="utf-8") as f:
                f.write(main_content)
            with open(
                os.path.join(lesson_dir, test_file), "w", encoding="utf-8"
            ) as f:
                f.write(test_content)
            print(f"  {C_GREEN}✓{C_END} l{i}")
        else:
            print(f"  {C_YELLOW}○{C_END} l{i} (пропущен)")


# --- Интерфейс ---
dirs = get_root_directories()
print(f"\n{C_BOLD}{C_BLUE}=== Boot.dev Структуризатор ==={C_END}")

# Выбор языка
print(f"\n{C_BOLD}Выберите язык:{C_END}")
for key, lang in LANGUAGE_CHOICES.items():
    print(f"  {C_BLUE}{key}.{C_END} {lang.capitalize()}")

try:
    lang_choice = input(f"\nВаш выбор: ").strip()
    language = LANGUAGE_CHOICES.get(lang_choice, "python")

    print(f"\n{C_BOLD}{C_BLUE}=== Boot.dev Структуризатор ==={C_END}")
    print("Выберите директорию курса:")
    for idx, d in enumerate(dirs, 1):
        print(f"  {C_BLUE}{idx}.{C_END} {d}")

    new_choice_idx = len(dirs) + 1
    print(f"  {C_BLUE}{new_choice_idx}.{C_END} Ввести новую директорию")

    choice = int(input(f"\nВаш выбор: "))
    if 1 <= choice <= len(dirs):
        course_folder = dirs[choice - 1]
    else:
        course_folder = input(f"{C_BOLD}Название новой директории:{C_END} ").strip()

    module = input(f"{C_BOLD}Введите название модуля:{C_END} ").strip()
    lessons = int(input(f"{C_BOLD}Сколько уроков (L):{C_END} "))

    create_module_structure(course_folder, module, lessons, language)
    print(f"\n{C_GREEN}{C_BOLD}Успешно завершено!{C_END}")

except ValueError:
    print(f"{C_RED}Ошибка: Вводите числа!{C_END}")
