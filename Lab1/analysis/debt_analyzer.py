from datetime import datetime
import re
import pandas as pd


def group_key(group):
    return tuple((0, int(part)) if part.isdigit() else (1, part.casefold())
                 for part in re.split(r'(\d+)', str(group)))


def analyze_students(data):
    tables = []
    dates = sorted(data, key=lambda date: datetime.strptime(date, '%d.%m.%Y'))
    for date in dates:
        current = data[date].copy()
        current['Кількість боргів'] = pd.to_numeric(
            current['Кількість боргів'].replace(r'^\s*[-–—−]\s*$', 0, regex=True),
            errors='raise')
        current['Дата'] = date
        tables.append(current)

    result = pd.concat(tables, ignore_index=True)
    result['Назва дисциплін'] = result['Назва дисциплін'].str.split(', ')
    result_disciplines = result.explode('Назва дисциплін')
    result_disciplines = result_disciplines.dropna(subset=['Назва дисциплін'])
    result_disciplines = result_disciplines[
        result_disciplines['Назва дисциплін'].str.strip() != ''
    ]
    result_disciplines = pd.pivot_table(
        result_disciplines, index='Назва дисциплін', columns='Дата',
        values='П.І.Б.', aggfunc='count'
    ).reindex(columns=dates).fillna(0).sort_index(key=lambda idx: idx.str.casefold())

    result = pd.pivot_table(result, index=['Група', 'П.І.Б.'],
                            columns='Дата', values='Кількість боргів')
    result = result.reindex(columns=dates).fillna(0)
    result = result.sort_values(by=dates[-1], ascending=False, kind='stable')
    result_groups = result.groupby(level='Група').sum()
    result_groups = result_groups.reindex(sorted(result_groups.index, key=group_key))
    return result, result_disciplines, result_groups
