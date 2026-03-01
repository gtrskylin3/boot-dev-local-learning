import io
import os
import re
import sys


def update_status_file():
    # 1. Определяем путь к запущенному тесту (например: ./Python/01_Loops/l1/main_test.py)
    test_script_path = os.path.abspath(sys.argv[0])

    # Распутываем клубок папок вверх:
    lesson_dir = os.path.dirname(test_script_path)  # l1
    module_dir = os.path.dirname(lesson_dir)  # 01_Loops
    course_dir = os.path.dirname(
        module_dir
    )  # Python_Course (ЗДЕСЬ ДОЛЖЕН БЫТЬ STATUS.md)

    status_path = os.path.join(course_dir, "STATUS.md")

    # Имена для разметки
    lesson_name = os.path.basename(lesson_dir)
    module_folder = os.path.basename(module_dir)
    course_folder = os.path.basename(course_dir)

    course_header = f"# {course_folder.replace('_', ' ').title()} Course"
    module_header = f"## {module_folder.replace('_', ' ').title()} module"
    lesson_entry = f"- [x] {lesson_name}"

    # Создаем STATUS.md именно в папке курса, если его нет
    if not os.path.exists(status_path):
        with open(status_path, "w", encoding="utf-8") as f:
            f.write(f"{course_header}\n\n")

    with open(status_path, "r", encoding="utf-8") as f:
        content = f.read()

    # --- Логика секций и уроков ---
    sections = re.split(r"\n(## .+\n)", content)

    if not content.startswith("# "):
        content = f"{course_header}\n\n" + content
        sections = re.split(r"\n(## .+\n)", content)

    found_module = False
    try:
        current_num = re.search(r"l(\d+)", lesson_name).group(1)
    except:
        return

    for i in range(1, len(sections), 2):
        if module_header in sections[i]:
            found_module = True
            lessons = re.findall(r"- \[x\] l(\d+)", sections[i + 1])
            if current_num not in lessons:
                lessons.append(current_num)
                lessons.sort(key=int)
                sections[i + 1] = "\n".join([f"- [x] l{n}" for n in lessons]) + "\n"
            break

    if not found_module:
        # Добавляем новый модуль в конец
        content = content.strip() + f"\n\n{module_header}\n{lesson_entry}\n"
    else:
        # Собираем из обновленных секций
        content = sections[0]
        for i in range(1, len(sections), 2):
            content += "\n" + sections[i] + sections[i + 1]

    # --- Расчет прогресса (только для ЭТОГО курса) ---
    all_lessons = 0
    for r, dirs, _ in os.walk(course_dir):
        all_lessons += len([d for d in dirs if re.match(r"^l\d+$", d)])

    done_lessons = len(re.findall(r"- \[x\] l\d+", content))

    if all_lessons > 0:
        percent = int((done_lessons / all_lessons) * 100)
        bar = "█" * (20 * done_lessons // all_lessons) + "░" * (
            20 - (20 * done_lessons // all_lessons)
        )
        progress_line = (
            f"**Progress: [{bar}] {percent}%** ({done_lessons}/{all_lessons})"
        )

        if "**Progress:**" in content:
            content = re.sub(r"\*\*Progress:.*?\)", progress_line, content)
        else:
            lines = content.split("\n")
            lines.insert(1, f"\n{progress_line}")
            content = "\n".join(lines)

    with open(status_path, "w", encoding="utf-8") as f:
        f.write(content.strip() + "\n")

    print(f"\033[92m[{course_folder} > STATUS.md updated]\033[0m")


def run_test(main_func):
    original_stdout = sys.stdout
    sys.stdout = output_capture = io.StringIO()
    try:
        main_func()
    finally:
        output = output_capture.getvalue()
        sys.stdout = original_stdout
        print(output)
        if "============= PASS ==============" in output:
            update_status_file()
