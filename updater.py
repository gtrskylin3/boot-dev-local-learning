import os, re, io, sys

def update_status_file():
    # Путь к STATUS.md относительно запускаемого теста (тест в l1/l2, поэтому ../../)
    status_path = "../../STATUS.md"
    root_dir = "../../"
    
    course_folder = os.path.basename(os.path.abspath(root_dir))
    module_folder = os.path.basename(os.path.abspath(".."))
    lesson_name = os.path.basename(os.path.dirname(__file__))

    course_header = f"# {course_folder.replace('_', ' ').title()} Course"
    module_header = f"## {module_folder.replace('_', ' ').title()} module"
    lesson_entry = f"- [x] {lesson_name}"

    if not os.path.exists(status_path):
        with open(status_path, "w", encoding="utf-8") as f:
            f.write(f"{course_header}\n\n")

    with open(status_path, "r", encoding="utf-8") as f:
        content = f.read()

    sections = re.split(r'\n(## .+\n)', content)
    if not content.startswith(course_header):
        content = course_header + "\n" + content

    found_module = False
    for i in range(1, len(sections), 2):
        if module_header in sections[i]:
            found_module = True
            lessons = re.findall(r'- \[x\] l(\d+)', sections[i+1])
            try:
                current_num = re.search(r'l(\d+)', lesson_name).group(1)
            except AttributeError: return # Если папка не l1, l2...

            if current_num not in lessons:
                lessons.append(current_num)
                lessons.sort(key=int)
                sections[i+1] = "\n".join([f"- [x] l{n}" for n in lessons]) + "\n"
            break

    if not found_module:
        content += f"\n{module_header}\n{lesson_entry}\n"
    else:
        content = sections[0]
        for i in range(1, len(sections), 2):
            content += "\n" + sections[i] + sections[i+1]

    # Расчет прогресса
    all_lessons = 0
    for r, dirs, files in os.walk(root_dir):
        all_lessons += len([d for d in dirs if re.match(r'^l\d+$', d)])
    
    done_lessons = len(re.findall(r'- \[x\] l\d+', content))
    
    if all_lessons > 0:
        percent = int((done_lessons / all_lessons) * 100)
        bar = '█' * (20 * done_lessons // all_lessons) + '░' * (20 - (20 * done_lessons // all_lessons))
        progress_line = f"**Progress: [{bar}] {percent}%** ({done_lessons}/{all_lessons})"
        
        if "**Progress:**" in content:
            content = re.sub(r'\*\*Progress:.*?\)', progress_line, content)
        else:
            content = content.replace(course_header, f"{course_header}\n\n{progress_line}")

    with open(status_path, "w", encoding="utf-8") as f:
        f.write(content.strip() + "\n")
    print(f"\033[92m[STATUS.md updated: {lesson_name} | {percent}%]\033[0m")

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