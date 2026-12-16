"""Print student surnames and two email columns as TSV. Requires openpyxl."""

import argparse
import csv
import re
import sys
from contextlib import closing
from zipfile import BadZipFile

from openpyxl import load_workbook
from openpyxl.utils import column_index_from_string
from openpyxl.utils.exceptions import InvalidFileException


def clean(value):
    return "" if value is None else " ".join(str(value).split())


def find_table(book, title=None):
    if title is not None and title not in book.sheetnames:
        raise ValueError(f"Лист не найден. Доступны: {', '.join(book.sheetnames)}")
    matches = []
    for sheet in book.worksheets:
        if title is not None and sheet.title != title:
            continue
        sheet.reset_dimensions()
        # Список кафедры без заголовков: A — номер, B — ПІБ, C и D — почта.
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
                        if h in {"прізвище", "прізвищестудента", "фамилия", "surname", "lastname"}]
            names = surnames or [i for i, h in enumerate(headers)
                                 if h.startswith(("піб", "піп", "фио", "пiб", "прізвищеімя", "fullname"))]
            emails = [i for i, h in enumerate(headers)
                      if any(key in h for key in ("mail", "пошт", "почт", "еладрес", "електроннаадрес", "мейл", "імейл"))]
            if len(names) == 1 and len(emails) == 2:
                data = sheet.iter_rows(min_row=number + 1, values_only=True)
                if any(len(r) > names[0] and clean(r[names[0]]) for r in data):
                    matches.append((sheet, number, names[0], bool(surnames), emails, False))
                break

    if len(matches) > 1:
        choices = ", ".join(match[0].title for match in matches)
        raise ValueError(f"Укажите лист через --sheet. Подходят: {choices}")
    if not matches:
        sheets = ", ".join(book.sheetnames)
        raise ValueError(f"Не найдены фамилия или ПІБ и два email с данными. Укажите --columns и --start-row. Листы: {sheets}")
    return matches[0]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("xlsx", help="Путь к списку студентов (.xlsx)")
    parser.add_argument("--sheet", help="Название листа")
    parser.add_argument("--columns", nargs=3, metavar=("NAME", "EMAIL1", "EMAIL2"),
                        help="Буквы колонок в Excel, например B F G")
    parser.add_argument("--start-row", type=int, help="Номер первой строки со студентами")
    parser.add_argument("--pib", action="store_true", help="В первой указанной колонке ПІБ")
    args = parser.parse_args()
    if args.columns:
        if not args.sheet or not args.start_row or args.start_row < 1:
            parser.error("Для --columns укажите --sheet и --start-row (от 1)")
    elif args.start_row is not None or args.pib:
        parser.error("--start-row и --pib требуют --columns")
    writer = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
    try:
        with closing(load_workbook(args.xlsx, read_only=True, data_only=True)) as book:
            numbered = False
            if args.columns:
                if args.sheet not in book.sheetnames:
                    raise ValueError(f"Листы: {', '.join(book.sheetnames)}")
                sheet = book[args.sheet]
                sheet.reset_dimensions()
                name, *emails = [column_index_from_string(c) - 1 for c in args.columns]
                if len({name, *emails}) != 3:
                    raise ValueError("Укажите три разные колонки")
                header = args.start_row - 1
                separate = not args.pib
            else:
                sheet, header, name, separate, emails, numbered = find_table(book, args.sheet)
            for row in sheet.iter_rows(min_row=header + 1, max_col=max(name, *emails) + 1, values_only=True):
                if numbered and not clean(row[0]).isdecimal():
                    continue
                surname = clean(row[name])
                if not surname:
                    continue
                if not separate:
                    # ПІБ: Прізвище Ім’я По батькові
                    surname = surname.split(",", 1)[0].split(" ", 1)[0]
                writer.writerow([surname, clean(row[emails[0]]), clean(row[emails[1]])])
    except (OSError, BadZipFile, InvalidFileException, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
