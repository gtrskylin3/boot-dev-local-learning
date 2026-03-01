import os

# Константы для цветов ANSI
C_BLUE = "\033[94m"
C_GREEN = "\033[92m"
C_YELLOW = "\033[93m"
C_RED = "\033[91m"
C_BOLD = "\033[1m"
C_END = "\033[0m"


def get_root_directories():
    """Получает список папок в текущей директории, игнорируя скрытые."""
    return [d for d in os.listdir(".") if os.path.isdir(d) and not d.startswith(".")]


def create_module_structure(root_dir, module_name, lesson_count):
    # Авто-нумерация модуля (необязательно, но полезно для порядка)
    existing_modules = [
        d for d in os.listdir(root_dir) if os.path.isdir(os.path.join(root_dir, d))
    ]
    prefix = f"{len(existing_modules) + 1:02d}_"
    full_module_name = prefix + module_name.replace(" ", "_")

    target_path = os.path.join(root_dir, full_module_name)

    # Создаем корень курса
    if not os.path.exists(root_dir):
        os.makedirs(root_dir)
        print(
            f"{C_GREEN}[+]{C_END} Создана директория курса: {C_BOLD}{root_dir}{C_END}"
        )

    # Создаем папку модуля
    if not os.path.exists(target_path):
        os.makedirs(target_path)
        print(f"{C_GREEN}[+]{C_END} Создан модуль: {C_BLUE}{target_path}{C_END}")
    else:
        print(
            f"\n{C_YELLOW}[!] Модуль '{full_module_name}' уже существует в '{root_dir}'{C_END}"
        )

    # ШАБЛОН main_test.py (строка записывается в файл как есть)
    # Используем двойные {{ }} для тех мест, которые должны вычисляться ПРИ ЗАПУСКЕ ТЕСТА
    test_template = f"""
    # Вставь сюда код теста с сайта Boot.dev
    def main():
        pass # Заглушка: удалится, когда вставишь код

    # --- AUTO-GENERATED STATUS UPDATER ---
    import os, re, io, sys

    def update_status_file():
        status_path = "../../STATUS.md"
        course_folder = os.path.basename(os.path.abspath("../.."))
        module_folder = os.path.basename(os.path.abspath(".."))
        lesson_name = os.path.basename(os.path.dirname(__file__))

        course_header = f"# {{course_folder.replace('_', ' ').title()}} Course"
        module_header = f"## {{module_folder.replace('_', ' ').title()}} module"
        lesson_entry = f"- [x] {{lesson_name}}"

        if not os.path.exists(status_path):
            with open(status_path, "w", encoding="utf-8") as f:
                f.write(f"{{course_header}}\\n")

        with open(status_path, "r", encoding="utf-8") as f:
            content = f.read()

        sections = re.split(r'\\n(## .+\\n)', content)
        if not content.startswith(course_header):
            content = course_header + "\\n" + content

        found_module = False
        for i in range(1, len(sections), 2):
            if module_header in sections[i]:
                found_module = True
                lessons = re.findall(r'- \\[x\\] l(\\d+)', sections[i+1])
                current_num = re.search(r'l(\\d+)', lesson_name).group(1)

                if current_num not in lessons:
                    lessons.append(current_num)
                    lessons.sort(key=int)
                    sections[i+1] = "\\n".join([f"- [x] l{{n}}" for n in lessons]) + "\\n"
                break

        if not found_module:
            with open(status_path, "a", encoding="utf-8") as f:
                f.write(f"\\n{{module_header}}\\n{{lesson_entry}}\\n")
        else:
            new_content = sections[0]
            for i in range(1, len(sections), 2):
                new_content += "\\n" + sections[i] + sections[i+1]
            with open(status_path, "w", encoding="utf-8") as f:
                f.write(new_content.strip() + "\\n")
        print(f"\\033[92m[STATUS.md updated: {{lesson_name}}]\\033[0m")

    if __name__ == "__main__":
        original_stdout = sys.stdout
        sys.stdout = output_capture = io.StringIO()
        try:
            main()
        finally:
            output = output_capture.getvalue()
            sys.stdout = original_stdout
            print(output)
            if "============= PASS ==============" in output:
                update_status_file()
    """

    print(f"{C_BOLD}Прогресс по урокам:{C_END}")
    for i in range(1, lesson_count + 1):
        lesson_dir = os.path.join(target_path, f"l{i}")
        if not os.path.exists(lesson_dir):
            os.makedirs(lesson_dir)
            with open(os.path.join(lesson_dir, "main.py"), "w", encoding="utf-8") as f:
                f.write("def main():\n    pass\n")
            with open(
                os.path.join(lesson_dir, "main_test.py"), "w", encoding="utf-8"
            ) as f:
                f.write(test_template)
            print(f"  {C_GREEN}✓{C_END} l{i}")
        else:
            print(f"  {C_YELLOW}○{C_END} l{i} (пропущен)")


# --- Интерфейс ---
dirs = get_root_directories()
print(f"\n{C_BOLD}{C_BLUE}=== Boot.dev Структуризатор PRO ==={C_END}")
print("Выберите директорию курса:")
for idx, d in enumerate(dirs, 1):
    print(f"  {C_BLUE}{idx}.{C_END} {d}")

new_choice_idx = len(dirs) + 1
print(f"  {C_BLUE}{new_choice_idx}.{C_END} Ввести новую директорию")

try:
    choice = int(input(f"\nВаш выбор: "))
    if 1 <= choice <= len(dirs):
        course_folder = dirs[choice - 1]
    else:
        course_folder = input(f"{C_BOLD}Название новой директории:{C_END} ").strip()

    module = input(f"{C_BOLD}Введите название модуля:{C_END} ").strip()
    lessons = int(input(f"{C_BOLD}Сколько уроков (L):{C_END} "))

    create_module_structure(course_folder, module, lessons)
    print(f"\n{C_GREEN}{C_BOLD}Успешно завершено!{C_END}")

except ValueError:
    print(f"{C_RED}Ошибка: Вводите числа!{C_END}")
