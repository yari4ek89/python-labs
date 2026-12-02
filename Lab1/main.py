from readers.excel_reader import find_files, read_all
from analysis.debt_analyzer import analyze_students
from visualization.plotter import plot_all

files = read_all(find_files("dolg_stud"))
result, result_disciplines, result_groups = analyze_students(files)
print(result.to_string() + "\n")
print(result_disciplines.to_string() + "\n")
print(result_groups.to_string())
plot_all(result, result_disciplines, result_groups)