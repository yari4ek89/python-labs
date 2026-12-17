import re
from contextlib import closing
from zipfile import BadZipFile
import pandas as pd

from openpyxl import load_workbook
from openpyxl.utils.exceptions import InvalidFileException

def clean(value):
    return "" if value is None else " ".join(str(value).split())

def find_table(book, title=None):
    if title is not None and title not in book.sheetnames:
        raise ValueError(f"Лист не знайдено. Доступно: {', '.join(book.sheetnames)}")
    matches = []
    for sheet in book.worksheets:
        if title is not None and sheet.title != title:
            continue
        sheet.reset_dimensions()
        roster_title = False
        for number, row in enumerate(sheet.iter_rows(values_only=True), 1):
            if number == 2:
                roster_title = any("список студентів" in clean(v).casefold() for v in row)
            if number >= 4 and roster_title and len(row) >= 2:
                if clean(row[0]).isdecimal() and clean(row[1]):
                    matches.append((sheet, 3, 1, False, [2, 3], True))
                    break
            headers = [re.sub(r"[\W_]", "", clean(v).casefold()) for v in row]
            surnames = [i for i, h in enumerate(headers)
                        if h in {"прізвище", "прізвищестудента", "surname", "lastname"}]
            names = surnames or [i for i, h in enumerate(headers)
                                 if h.startswith(("піб", "піп", "пiб", "прізвищеімя", "fullname"))]
            emails = [i for i, h in enumerate(headers)
                      if any(key in h for key in ("mail", "пошт", "еладрес", "електроннаадрес", "мейл", "імейл"))]
            if len(names) == 1 and len(emails) == 2:
                data = sheet.iter_rows(min_row=number + 1, values_only=True)
                if any(len(r) > names[0] and clean(r[names[0]]) for r in data):
                    matches.append((sheet, number, names[0], bool(surnames), emails, False))
                break

    if len(matches) > 1:
        choices = ", ".join(match[0].title for match in matches)
        raise ValueError(f"Укажіть лист через --sheet. Підходять: {choices}")
    if not matches:
        sheets = ", ".join(book.sheetnames)
        raise ValueError(f"Не знайдені прізвища або ПІБ і два email з даними. Укажіть --columns і --start-row. Листи: {sheets}")
    return matches[0]


def read_students_email(path):
    try:
        with closing(load_workbook(path, read_only=True, data_only=True)) as book:
            numbered = False
            sheet, header, name, separate, emails, numbered = find_table(book)
            
            students = []
            for row in sheet.iter_rows(min_row=header + 1, max_col=max(name, *emails) + 1, values_only=True):
                if numbered and not clean(row[0]).isdecimal():
                    continue
                surname = clean(row[name])
                if not surname:
                    continue
                students.append({
                    "П.І.Б.": clean(row[name]),
                    "Email1": clean(row[emails[0]]),
                    "Email2": clean(row[emails[1]])
                })
            return pd.DataFrame(students)
    except (OSError, BadZipFile, InvalidFileException, ValueError) as error:
        raise error
