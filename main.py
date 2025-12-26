import pyodbc
import tkinter as tk
from tkinter import ttk, messagebox
import json
import csv
import pandas as pd
from tkinter import filedialog

# ====== БД ======
SERVER = 'BUHHOME\\SQLEXPRESS'
DATABASE = 'StrukovDBS'

conn = pyodbc.connect(
    f"DRIVER={{ODBC Driver 17 for SQL Server}};"
    f"SERVER={SERVER};"
    f"DATABASE={DATABASE};"
    f"Trusted_Connection=yes;"
)
cursor = conn.cursor()

# ====== ОКНО ======
root = tk.Tk()
root.title("ИС ВУЗа")
root.geometry("850x500")

notebook = ttk.Notebook(root)
notebook.pack(expand=True, fill="both")

tab = ttk.Frame(notebook)
notebook.add(tab, text="Студенты")

# ====== ФОРМА ======
form = ttk.LabelFrame(tab, text="Добавление студента")
form.pack(fill="x", padx=10, pady=10)

ttk.Label(form, text="ФИО").grid(row=0, column=0, padx=5, pady=5)
entry_name = ttk.Entry(form, width=30)
entry_name.grid(row=0, column=1, padx=5, pady=5)

ttk.Label(form, text="Дата рождения (ГГГГ-ММ-ДД)").grid(row=1, column=0, padx=5, pady=5)
entry_bd = ttk.Entry(form, width=30)
entry_bd.grid(row=1, column=1, padx=5, pady=5)

ttk.Label(form, text="Группа").grid(row=2, column=0, padx=5, pady=5)
combo_group = ttk.Combobox(form, state="readonly", width=28)
combo_group.grid(row=2, column=1, padx=5, pady=5)

# ====== ЗАГРУЗКА ГРУПП ======
cursor.execute("SELECT Group_ID, Group_Name FROM Groupp")
groups = cursor.fetchall()
# g[0] = Group_ID, g[1] = Group_Name
group_map = {g[1]: g[0] for g in groups}
combo_group["values"] = list(group_map.keys())

# ====== ТАБЛИЦА ======
frame_table = ttk.LabelFrame(tab, text="Список студентов")
frame_table.pack(expand=True, fill="both", padx=10, pady=10)

columns = ("id", "name", "bd", "group")
tree = ttk.Treeview(frame_table, columns=columns, show="headings")

tree.heading("id", text="ID")
tree.heading("name", text="ФИО")
tree.heading("bd", text="Дата рождения")
tree.heading("group", text="Группа")

tree.column("id", width=50, anchor="center")
tree.column("name", width=250)
tree.column("bd", width=120, anchor="center")
tree.column("group", width=100, anchor="center")

tree.pack(expand=True, fill="both")

# ====== ФУНКЦИИ ======
def load_students():
    tree.delete(*tree.get_children())
    cursor.execute("""
        SELECT s.Student_ID, s.Student_Name, s.Student_BD, g.Group_Name
        FROM Student s
        JOIN Groupp g ON s.Group_ID = g.Group_ID
    """)
    for row in cursor.fetchall():
        # конвертируем дату в строку
        student_id, name, bd, group_name = row
        bd_str = bd.strftime("%Y-%m-%d") if bd else ""
        tree.insert("", "end", values=(student_id, name, bd_str, group_name))

def add_student():
    name = entry_name.get()
    bd = entry_bd.get()
    group_name = combo_group.get()

    if not name or not bd or not group_name:
        messagebox.showerror("Ошибка", "Заполните все поля")
        return

    group_id = group_map[group_name]

    cursor.execute("""
        INSERT INTO Student (Student_Name, Student_BD, Group_ID)
        VALUES (?, ?, ?)
    """, name, bd, group_id)

    conn.commit()
    load_students()

    entry_name.delete(0, tk.END)
    entry_bd.delete(0, tk.END)
    combo_group.set("")

ttk.Button(form, text="Добавить", command=add_student).grid(
    row=3, column=0, columnspan=2, pady=10
)

# ====== Вкладка Оценки ======
tab_grades = ttk.Frame(notebook)
notebook.add(tab_grades, text="Оценки")

# ====== ФОРМА ДОБАВЛЕНИЯ ОЦЕНКИ ======
form_grade = ttk.LabelFrame(tab_grades, text="Добавление оценки")
form_grade.pack(fill="x", padx=10, pady=10)

ttk.Label(form_grade, text="Студент").grid(row=0, column=0, padx=5, pady=5)
combo_student = ttk.Combobox(form_grade, state="readonly", width=28)
combo_student.grid(row=0, column=1, padx=5, pady=5)

ttk.Label(form_grade, text="Предмет").grid(row=1, column=0, padx=5, pady=5)
combo_subject = ttk.Combobox(form_grade, state="readonly", width=28)
combo_subject.grid(row=1, column=1, padx=5, pady=5)

ttk.Label(form_grade, text="Оценка").grid(row=2, column=0, padx=5, pady=5)
entry_grade = ttk.Entry(form_grade, width=30)
entry_grade.grid(row=2, column=1, padx=5, pady=5)

# ====== ЗАГРУЗКА СТУДЕНТОВ И ПРЕДМЕТОВ ======
def load_students_subjects():
    cursor.execute("SELECT Student_ID, Student_Name FROM Student")
    students = cursor.fetchall()
    student_map = {s[1]: s[0] for s in students}
    combo_student["values"] = list(student_map.keys())

    cursor.execute("SELECT Subj_ID, Subj_Name FROM Subjectt")
    subjects = cursor.fetchall()
    subject_map = {s[1]: s[0] for s in subjects}
    combo_subject["values"] = list(subject_map.keys())

    return student_map, subject_map

student_map, subject_map = load_students_subjects()

# ====== ТАБЛИЦА ОЦЕНОК ======
frame_grade_table = ttk.LabelFrame(tab_grades, text="Список оценок")
frame_grade_table.pack(expand=True, fill="both", padx=10, pady=10)

columns_grade = ("id", "student", "subject", "grade")
tree_grade = ttk.Treeview(frame_grade_table, columns=columns_grade, show="headings")

tree_grade.heading("id", text="ID")
tree_grade.heading("student", text="Студент")
tree_grade.heading("subject", text="Предмет")
tree_grade.heading("grade", text="Оценка")

tree_grade.column("id", width=50, anchor="center")
tree_grade.column("student", width=200)
tree_grade.column("subject", width=150)
tree_grade.column("grade", width=80, anchor="center")

tree_grade.pack(expand=True, fill="both")

# ====== ФУНКЦИИ ======
def load_grades():
    tree_grade.delete(*tree_grade.get_children())
    cursor.execute("""
        SELECT g.Grade_ID, s.Student_Name, sub.Subj_Name, g.Grade_Number
        FROM Grade g
        JOIN Student s ON g.Student_ID = s.Student_ID
        JOIN Subjectt sub ON g.Subj_ID = sub.Subj_ID
    """)
    for row in cursor.fetchall():
        grade_id, student_name, subj_name, grade_num = row
        tree_grade.insert("", "end", values=(grade_id, student_name, subj_name, grade_num))

def add_grade():
    student_name = combo_student.get()
    subject_name = combo_subject.get()
    grade_value = entry_grade.get()

    if not student_name or not subject_name or not grade_value:
        messagebox.showerror("Ошибка", "Заполните все поля")
        return

    try:
        grade_value = int(grade_value)
    except ValueError:
        messagebox.showerror("Ошибка", "Оценка должна быть числом")
        return

    student_id = student_map[student_name]
    subject_id = subject_map[subject_name]

    cursor.execute("""
        INSERT INTO Grade (Grade_Number, Student_ID, Subj_ID, Teacher_ID)
        VALUES (?, ?, ?, 1)  -- Teacher_ID временно = 1, можно потом добавить выбор преподавателя
    """, grade_value, student_id, subject_id)
    conn.commit()
    load_grades()

    combo_student.set("")
    combo_subject.set("")
    entry_grade.delete(0, tk.END)

ttk.Button(form_grade, text="Добавить оценку", command=add_grade).grid(
    row=3, column=0, columnspan=2, pady=10
)

# ====== Вкладка Зачетка ======
tab_gradebook = ttk.Frame(notebook)
notebook.add(tab_gradebook, text="Зачетка")

# ====== Форма выставления оценки ======
form_book = ttk.LabelFrame(tab_gradebook, text="Добавление записи в зачетку")
form_book.pack(fill="x", padx=10, pady=10)

ttk.Label(form_book, text="Студент").grid(row=0, column=0, padx=5, pady=5)
combo_student_book = ttk.Combobox(form_book, state="readonly", width=28)
combo_student_book.grid(row=0, column=1, padx=5, pady=5)

ttk.Label(form_book, text="Предмет").grid(row=1, column=0, padx=5, pady=5)
combo_subject_book = ttk.Combobox(form_book, state="readonly", width=28)
combo_subject_book.grid(row=1, column=1, padx=5, pady=5)

ttk.Label(form_book, text="Преподаватель").grid(row=2, column=0, padx=5, pady=5)
combo_teacher_book = ttk.Combobox(form_book, state="readonly", width=28)
combo_teacher_book.grid(row=2, column=1, padx=5, pady=5)

ttk.Label(form_book, text="Оценка").grid(row=3, column=0, padx=5, pady=5)
entry_grade_book = ttk.Entry(form_book, width=30)
entry_grade_book.grid(row=3, column=1, padx=5, pady=5)

# ====== Загрузка студентов, предметов и преподавателей ======
def load_students_subjects_teachers():
    cursor.execute("SELECT Student_ID, Student_Name FROM Student")
    students = cursor.fetchall()
    student_map_book = {s[1]: s[0] for s in students}
    combo_student_book["values"] = list(student_map_book.keys())

    cursor.execute("SELECT Subj_ID, Subj_Name FROM Subjectt")
    subjects = cursor.fetchall()
    subject_map_book = {s[1]: s[0] for s in subjects}
    combo_subject_book["values"] = list(subject_map_book.keys())

    cursor.execute("SELECT Teacher_ID, Teacher_Name FROM Teacher")
    teachers = cursor.fetchall()
    teacher_map_book = {t[1]: t[0] for t in teachers}
    combo_teacher_book["values"] = list(teacher_map_book.keys())

    return student_map_book, subject_map_book, teacher_map_book

student_map_book, subject_map_book, teacher_map_book = load_students_subjects_teachers()

# ====== Таблица зачетки ======
frame_book_table = ttk.LabelFrame(tab_gradebook, text="Зачетка")
frame_book_table.pack(expand=True, fill="both", padx=10, pady=10)

columns_book = ("id", "student", "subject", "teacher", "grade")
tree_book = ttk.Treeview(frame_book_table, columns=columns_book, show="headings")

tree_book.heading("id", text="ID")
tree_book.heading("student", text="Студент")
tree_book.heading("subject", text="Предмет")
tree_book.heading("teacher", text="Преподаватель")
tree_book.heading("grade", text="Оценка")

tree_book.column("id", width=50, anchor="center")
tree_book.column("student", width=200)
tree_book.column("subject", width=150)
tree_book.column("teacher", width=150)
tree_book.column("grade", width=80, anchor="center")

tree_book.pack(expand=True, fill="both")

# ====== Фильтр по студенту ======
def filter_book_by_student(event=None):
    selected_student = combo_student_filter.get()
    tree_book.delete(*tree_book.get_children())

    query = """
        SELECT gb.Book_ID, s.Student_Name, sub.Subj_Name, t.Teacher_Name, gb.Book_Grade
        FROM Gradebook gb
        JOIN Student s ON gb.Student_ID = s.Student_ID
        JOIN Subjectt sub ON gb.Subj_ID = sub.Subj_ID
        JOIN Teacher t ON gb.Teacher_ID = t.Teacher_ID
    """
    params = ()
    if selected_student:
        query += " WHERE s.Student_Name = ?"
        params = (selected_student,)

    cursor.execute(query, params)
    for row in cursor.fetchall():
        book_id, student_name, subj_name, teacher_name, grade_num = row
        tree_book.insert("", "end", values=(book_id, student_name, subj_name, teacher_name, grade_num))

# ====== Combobox для фильтра ======
filter_frame = ttk.Frame(tab_gradebook)
filter_frame.pack(fill="x", padx=10, pady=5)
ttk.Label(filter_frame, text="Показать зачетку студента:").pack(side="left", padx=5)
combo_student_filter = ttk.Combobox(filter_frame, state="readonly", width=28)
combo_student_filter.pack(side="left", padx=5)
combo_student_filter["values"] = list(student_map_book.keys())
combo_student_filter.bind("<<ComboboxSelected>>", filter_book_by_student)

# ====== Добавление записи в зачетку ======
def add_gradebook_entry():
    student_name = combo_student_book.get()
    subject_name = combo_subject_book.get()
    teacher_name = combo_teacher_book.get()
    grade_value = entry_grade_book.get()

    if not student_name or not subject_name or not teacher_name or not grade_value:
        messagebox.showerror("Ошибка", "Заполните все поля")
        return

    try:
        grade_value = int(grade_value)
    except ValueError:
        messagebox.showerror("Ошибка", "Оценка должна быть числом")
        return

    student_id = student_map_book[student_name]
    subject_id = subject_map_book[subject_name]
    teacher_id = teacher_map_book[teacher_name]

    cursor.execute("""
        INSERT INTO Gradebook (Book_Grade, Student_ID, Subj_ID, Teacher_ID)
        VALUES (?, ?, ?, ?)
    """, grade_value, student_id, subject_id, teacher_id)
    conn.commit()

    # обновляем таблицу (с учетом фильтра)
    filter_book_by_student()

    combo_student_book.set("")
    combo_subject_book.set("")
    combo_teacher_book.set("")
    entry_grade_book.delete(0, tk.END)

ttk.Button(form_book, text="Добавить в зачетку", command=add_gradebook_entry).grid(
    row=4, column=0, columnspan=2, pady=10
)

# ====== Инициализация таблицы ======
filter_book_by_student()

# ====== Вкладка Расписание ======
tab_schedule = ttk.Frame(notebook)
notebook.add(tab_schedule, text="Расписание")

# ====== Форма добавления записи ======
form_schedule = ttk.LabelFrame(tab_schedule, text="Добавление записи в расписание")
form_schedule.pack(fill="x", padx=10, pady=10)

ttk.Label(form_schedule, text="Группа").grid(row=0, column=0, padx=5, pady=5)
combo_group_schedule = ttk.Combobox(form_schedule, state="readonly", width=28)
combo_group_schedule.grid(row=0, column=1, padx=5, pady=5)

ttk.Label(form_schedule, text="Предмет").grid(row=1, column=0, padx=5, pady=5)
combo_subject_schedule = ttk.Combobox(form_schedule, state="readonly", width=28)
combo_subject_schedule.grid(row=1, column=1, padx=5, pady=5)

ttk.Label(form_schedule, text="Тип занятия").grid(row=2, column=0, padx=5, pady=5)
combo_type_schedule = ttk.Combobox(form_schedule, state="readonly", width=28)
combo_type_schedule.grid(row=2, column=1, padx=5, pady=5)

ttk.Label(form_schedule, text="Дата (ГГГГ-ММ-ДД)").grid(row=3, column=0, padx=5, pady=5)
entry_date_schedule = ttk.Entry(form_schedule, width=30)
entry_date_schedule.grid(row=3, column=1, padx=5, pady=5)

ttk.Label(form_schedule, text="Время (HH:MM)").grid(row=4, column=0, padx=5, pady=5)
entry_time_schedule = ttk.Entry(form_schedule, width=30)
entry_time_schedule.grid(row=4, column=1, padx=5, pady=5)

# ====== Загрузка данных для Combobox ======
def load_groups_subjects_types():
    # Группы
    cursor.execute("SELECT Group_ID, Group_Name FROM Groupp")
    groups = cursor.fetchall()
    group_map_schedule = {g[1]: g[0] for g in groups}
    combo_group_schedule["values"] = list(group_map_schedule.keys())

    # Предметы
    cursor.execute("SELECT Subj_ID, Subj_Name FROM Subjectt")
    subjects = cursor.fetchall()
    subject_map_schedule = {s[1]: s[0] for s in subjects}
    combo_subject_schedule["values"] = list(subject_map_schedule.keys())

    # Типы занятий
    cursor.execute("SELECT Typ_ID, Typ_Name FROM Subj_Type")
    types = cursor.fetchall()
    type_map_schedule = {t[1]: t[0] for t in types}
    combo_type_schedule["values"] = list(type_map_schedule.keys())

    return group_map_schedule, subject_map_schedule, type_map_schedule

group_map_schedule, subject_map_schedule, type_map_schedule = load_groups_subjects_types()

# ====== Таблица расписания ======
frame_schedule_table = ttk.LabelFrame(tab_schedule, text="Расписание")
frame_schedule_table.pack(expand=True, fill="both", padx=10, pady=10)

columns_schedule = ("id", "group", "subject", "type", "date", "time")
tree_schedule = ttk.Treeview(frame_schedule_table, columns=columns_schedule, show="headings")

tree_schedule.heading("id", text="ID")
tree_schedule.heading("group", text="Группа")
tree_schedule.heading("subject", text="Предмет")
tree_schedule.heading("type", text="Тип занятия")
tree_schedule.heading("date", text="Дата")
tree_schedule.heading("time", text="Время")

tree_schedule.column("id", width=50, anchor="center")
tree_schedule.column("group", width=150)
tree_schedule.column("subject", width=150)
tree_schedule.column("type", width=150)
tree_schedule.column("date", width=100, anchor="center")
tree_schedule.column("time", width=80, anchor="center")

tree_schedule.pack(expand=True, fill="both")

# ====== Фильтры по группе и дате ======
filter_frame_schedule = ttk.Frame(tab_schedule)
filter_frame_schedule.pack(fill="x", padx=10, pady=5)

ttk.Label(filter_frame_schedule, text="Фильтр по группе:").pack(side="left", padx=5)
combo_group_filter = ttk.Combobox(filter_frame_schedule, state="readonly", width=20)
combo_group_filter.pack(side="left", padx=5)
combo_group_filter["values"] = list(group_map_schedule.keys())
combo_group_filter.bind("<<ComboboxSelected>>", lambda e: load_schedule())

ttk.Label(filter_frame_schedule, text="Фильтр по дате:").pack(side="left", padx=5)
entry_date_filter = ttk.Entry(filter_frame_schedule, width=12)
entry_date_filter.pack(side="left", padx=5)
entry_date_filter.bind("<Return>", lambda e: load_schedule())

# ====== Функции ======
def load_schedule():
    tree_schedule.delete(*tree_schedule.get_children())

    query = """
        SELECT Sch_ID, g.Group_Name, sub.Subj_Name, t.Typ_Name, Sch_Day, Sch_Time
        FROM Schedule s
        JOIN Groupp g ON s.Group_ID = g.Group_ID
        JOIN Subjectt sub ON s.Subj_ID = sub.Subj_ID
        JOIN Subj_Type t ON s.Typ_ID = t.Typ_ID
    """
    params = []
    filters = []
    group_selected = combo_group_filter.get()
    date_selected = entry_date_filter.get()

    if group_selected:
        filters.append("g.Group_Name = ?")
        params.append(group_selected)
    if date_selected:
        filters.append("Sch_Day = ?")
        params.append(date_selected)

    if filters:
        query += " WHERE " + " AND ".join(filters)

    cursor.execute(query, params)
    for row in cursor.fetchall():
        sch_id, group_name, subj_name, type_name, sch_day, sch_time = row
        sch_day_str = sch_day.strftime("%Y-%m-%d") if sch_day else ""
        sch_time_str = str(sch_time) if sch_time else ""
        tree_schedule.insert("", "end", values=(sch_id, group_name, subj_name, type_name, sch_day_str, sch_time_str))

def add_schedule_entry():
    group_name = combo_group_schedule.get()
    subj_name = combo_subject_schedule.get()
    type_name = combo_type_schedule.get()
    sch_day = entry_date_schedule.get()
    sch_time = entry_time_schedule.get()

    if not group_name or not subj_name or not type_name or not sch_day or not sch_time:
        messagebox.showerror("Ошибка", "Заполните все поля")
        return

    group_id = group_map_schedule[group_name]
    subj_id = subject_map_schedule[subj_name]
    type_id = type_map_schedule[type_name]

    cursor.execute("""
        INSERT INTO Schedule (Sch_Day, Sch_Time, Subj_ID, Group_ID, Typ_ID)
        VALUES (?, ?, ?, ?, ?)
    """, sch_day, sch_time, subj_id, group_id, type_id)
    conn.commit()
    load_schedule()

    combo_group_schedule.set("")
    combo_subject_schedule.set("")
    combo_type_schedule.set("")
    entry_date_schedule.delete(0, tk.END)
    entry_time_schedule.delete(0, tk.END)

ttk.Button(form_schedule, text="Добавить запись", command=add_schedule_entry).grid(
    row=5, column=0, columnspan=2, pady=10
)

# ====== Инициализация таблицы ======
load_schedule()

# ====== Функции для экспорта ======
def export_csv(data, columns, filename):
    """Экспорт в CSV с utf-8-sig"""
    with open(filename, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(columns)
        writer.writerows(data)

def export_json(data, filename):
    """Экспорт в JSON"""
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

def export_excel(data, columns, filename):
    """Экспорт в XLSX"""
    df = pd.DataFrame(data, columns=columns)
    df.to_excel(filename, index=False)

def export_table(tree, table_name):
    """Экспорт данных из Treeview"""
    rows = [tree.item(i)["values"] for i in tree.get_children()]
    if not rows:
        messagebox.showinfo("Инфо", "Нет данных для экспорта")
        return

    # Запрос имени файла
    file_path = filedialog.asksaveasfilename(
        defaultextension=".csv",
        filetypes=[
            ("CSV файл", "*.csv"),
            ("JSON файл", "*.json"),
            ("Excel файл", "*.xlsx")
        ],
        initialfile=table_name
    )
    if not file_path:
        return

    ext = file_path.split(".")[-1].lower()
    columns = [tree.heading(c)["text"] for c in tree["columns"]]

    if ext == "csv":
        export_csv(rows, columns, file_path)
    elif ext == "json":
        data = [dict(zip(columns, r)) for r in rows]
        export_json(data, file_path)
    elif ext == "xlsx":
        export_excel(rows, columns, file_path)

    messagebox.showinfo("Готово", f"Таблица '{table_name}' экспортирована!")

# ====== Вкладка выгрузки ======
tab_export = ttk.Frame(notebook)
notebook.add(tab_export, text="Выгрузка")

ttk.Label(tab_export, text="Выберите таблицу для экспорта:").pack(pady=5)

ttk.Button(tab_export, text="Экспорт Студенты", command=lambda: export_table(tree, "Студенты")).pack(pady=5)
ttk.Button(tab_export, text="Экспорт Оценки", command=lambda: export_table(tree_grade, "Оценки")).pack(pady=5)
ttk.Button(tab_export, text="Экспорт Зачетка", command=lambda: export_table(tree_book, "Зачетка")).pack(pady=5)
ttk.Button(tab_export, text="Экспорт Расписание", command=lambda: export_table(tree_schedule, "Расписание")).pack(pady=5)

load_grades()


load_students()
root.mainloop()