from readers.excel_reader import find_files, read_all
from analysis.debt_analyzer import analyze_students
from visualization.plotter import plot_all
from utils.student_emails import read_students_email

export_disciplines_name = "Предмети.csv"
export_students_name = "Студенти.csv"

files = read_all(find_files("dolg_stud"))
result, result_disciplines, result_groups = analyze_students(files)

#print(result.reset_index()["П.І.Б."].head())
emails = read_students_email("Списки_Студентів+Іноз_з_бази_на_14_09_2026.xlsx")
#print(emails["П.І.Б."].head())
students = result.reset_index()
students["key"] = students["П.І.Б."].str.casefold()
emails["key"] = emails["П.І.Б."].str.casefold()
students = students.merge(
    emails.drop(columns="П.І.Б."), on="key", how="left", validate="many_to_one"
)
students = students.drop(columns="key")
students[["Email1", "Email2"]] = students[["Email1", "Email2"]].fillna("")

result_disciplines.to_csv(export_disciplines_name, encoding="utf-8-sig")
students.to_csv(export_students_name, index=False, encoding="utf-8-sig")
print(f"Таблицю дисциплін було збережено у {export_disciplines_name}")
print(f"Таблицю студентів було збережено у {export_students_name}")
print(students.to_string(index=False) + "\n")
print(result_disciplines.to_string() + "\n")
print(result_groups.to_string())
plot_all(result, result_disciplines, result_groups)