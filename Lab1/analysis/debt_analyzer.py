from readers.excel_reader import find_files, read_all
from datetime import datetime
import pandas as pd

def analyze_students(data):
    tables = []
    for date, df in data.items():
        current = df.copy()
        current["Дата"] = date
        tables.append(current)

    result = pd.concat(tables, ignore_index=True)

    result["Назва дисциплін"] = result["Назва дисциплін"].str.split(", ")
    result_disciplines = result.explode("Назва дисциплін")
    result_disciplines = result_disciplines.dropna(
    subset=["Назва дисциплін"]
    )
    result_disciplines = result_disciplines[
        result_disciplines["Назва дисциплін"].str.strip() != ""
    ]
    result_disciplines = pd.pivot_table(
        result_disciplines,
        index="Назва дисциплін",
        columns="Дата",
        values="П.І.Б.",
        aggfunc="count"
    )
    result_disciplines = result_disciplines.fillna(0)
    
    result = pd.pivot_table(result, index=["Група", "П.І.Б."], columns="Дата", values="Кількість боргів")
    result = result.fillna(0)
    dates = sorted(
        result.columns,
        key=lambda date: datetime.strptime(date, "%d.%m.%Y")
    )

    result = result[dates]
    result_disciplines = result_disciplines[dates]
    result_groups = result.groupby(level="Група").sum()
    return result, result_disciplines, result_groups