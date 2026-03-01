import os

def get_root_directories():
    # Получаем список всех папок в текущей директории, исключая скрытые (начинающиеся с .)
    return [d for d in os.listdir('.') if os.path.isdir(d) and not d.startswith('.')]

def create_module_structure(root_dir, module_name, lesson_count):
    target_path = os.path.join(root_dir, module_name)

    if not os.path.exists(root_dir):
        os.makedirs(root_dir)
        print(f"\n[+] Создана директория курса: {root_dir}")

    if not os.path.exists(target_path):
        os.makedirs(target_path)
        print(f"[+] Создан модуль: {target_path}")
    else:
        print(f"\n[!] Модуль {module_name} уже существует в {root_dir}")

    for i in range(1, lesson_count + 1):
        lesson_dir = os.path.join(target_path, f"l{i}")
        if not os.path.exists(lesson_dir):
            os.makedirs(lesson_dir)
            open(os.path.join(lesson_dir, "main.py"), 'a').close()
            open(os.path.join(lesson_dir, "main_test.py"), 'a').close()
            print(f"  - l{i} создан")
        else:
            print(f"  - l{i} пропущен (уже есть)")

# --- Основная логика выбора директории ---
dirs = get_root_directories()

print("\nВыберите директорию курса:")
for idx, d in enumerate(dirs, 1):
    print(f"{idx}. {d}")
print(f"{len(dirs) + 1}. Ввести новую директорию")

choice = int(input("\nВаш выбор: "))

if 1 <= choice <= len(dirs):
    course_folder = dirs[choice - 1]
else:
    course_folder = input("Введите название новой директории: ").strip()

# --- Остальные данные ---
module = input("Введите название модуля: ").strip()
lessons = int(input("Введите кол-во уроков: "))

create_module_structure(course_folder, module, lessons)

print(f"\n--- Готово! Структура в '{course_folder}/{module}' создана. ---")