import io
import os
import re
import sys


def update_status_file():
    # 1. Определяем путь к запущенному тесту (например: ./Python/01_Loops/l1/main_test.py)
    test_script_path = os.path.abspath(sys.argv[0])

    # Распутываем клубок папок вверх:
    lesson_dir = os.path.dirname(test_script_path)   # l1
    module_dir = os.path.dirname(lesson_dir)         # 01_Loops
    course_dir = os.path.dirname(module_dir)         # Python
    project_root = os.path.dirname(course_dir)       # boot-dev (ЗДЕСЬ БУДЕТ STATUS.md)

    status_path = os.path.join(project_root, "STATUS.md")

    # Имена для разметки
    lesson_name = os.path.basename(lesson_dir)
    module_folder = os.path.basename(module_dir)
    course_folder = os.path.basename(course_dir)

    course_header = f"### {course_folder.replace('_', ' ').title()} Course"
    module_header = f"## {course_folder} / {module_folder.replace('_', ' ').title()}"
    lesson_entry = f"- [x] {lesson_name}"

    # Создаем STATUS.md в корне проекта, если его нет
    if not os.path.exists(status_path):
        with open(status_path, "w", encoding="utf-8") as f:
            f.write("# Boot.dev Progress\n\n")

    with open(status_path, "r", encoding="utf-8") as f:
        content = f.read()

    # --- Логика секций и уроков ---
    sections = re.split(r"\n(## .+\n)", content)

    if not content.startswith("# "):
        content = "# Boot.dev Progress\n\n" + content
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
        # Добавляем новый модуль (и возможно новый курс) в конец
        course_section_exists = re.search(
            rf"### {re.escape(course_folder.replace('_', ' ').title())} Course", content
        )
        if not course_section_exists:
            # Добавляем заголовок курса перед модулем
            content = content.strip() + f"\n\n{course_header}\n{module_header}\n{lesson_entry}\n"
        else:
            content = content.strip() + f"\n\n{module_header}\n{lesson_entry}\n"
    else:
        # Собираем из обновленных секций
        content = sections[0]
        for i in range(1, len(sections), 2):
            content += "\n" + sections[i] + sections[i + 1]

    # --- Расчет прогресса для ТЕКУЩЕГО курса ---
    all_lessons = 0
    for r, dirs, _ in os.walk(course_dir):
        all_lessons += len([d for d in dirs if re.match(r"^l\d+$", d)])

    # Считаем выполненные уроки только для текущего курса
    course_section_pattern = rf"(## {re.escape(course_folder)} / .+?)(?=## |$)"
    course_section = re.search(course_section_pattern, content, re.DOTALL)
    if course_section:
        done_lessons = len(re.findall(r"- \[x\] l\d+", course_section.group()))
    else:
        done_lessons = 0

    if all_lessons > 0:
        percent = int((done_lessons / all_lessons) * 100)
        bar = "█" * (20 * done_lessons // all_lessons) + "░" * (
            20 - (20 * done_lessons // all_lessons)
        )
        progress_line = (
            f"**Progress: [{bar}] {percent}%** ({done_lessons}/{all_lessons})"
        )

        # Ищем секцию текущего курса и обновляем/добавляем прогресс после заголовка
        course_header_pattern = rf"(### {re.escape(course_folder.replace('_', ' ').title())} Course\n)"
        # Удаляем старый прогресс-бар только для ТЕКУЩЕГО курса
        content = re.sub(
            rf"(### {re.escape(course_folder.replace('_', ' ').title())} Course\n)\n?\*\*Progress:.*?\)\n",
            rf"\1\n",
            content
        )
        # Добавляем прогресс после заголовка курса
        content = re.sub(course_header_pattern, rf"\1{progress_line}\n", content)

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
