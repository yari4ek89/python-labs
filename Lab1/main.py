from readers.excel_reader import find_files, read_all
from analysis.debt_analyzer import analyze_students
from visualization.plotter import plot_all
from utils.student_emails import read_students_email

export_name = "Предмети.csv"

files = read_all(find_files("dolg_stud"))
result, result_disciplines, result_groups = analyze_students(files)

emails = read_students_email("Списки_Студентів+Іноз_з_бази_на_14_09_2026.xlsx")
students = result.reset_index().merge(
    emails, on="П.І.Б", how="left", validate="many_to_one"
)

result_disciplines.to_csv(export_name, encoding="utf-8-sig")
print(f"Таблицю дисциплін було збережено у {export_name}")
print(students.to_string(index=False) + "\n")
print(result_disciplines.to_string() + "\n")
print(result_groups.to_string())
plot_all(result, result_disciplines, result_groups)