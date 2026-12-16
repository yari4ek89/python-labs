"""Print student surnames and two email columns as TSV. Requires openpyxl."""

import argparse
import csv
import re
import sys
from contextlib import closing
from zipfile import BadZipFile

from openpyxl import load_workbook
from openpyxl.utils.exceptions import InvalidFileException


def clean(value):
    return "" if value is None else " ".join(str(value).split())


def find_table(book):
    matches = []
    for sheet in book.worksheets:
        for number, row in enumerate(sheet.iter_rows(max_row=50, values_only=True), 1):
            headers = [re.sub(r"[\W_]", "", clean(v).casefold()) for v in row]
            surnames = [i for i, h in enumerate(headers)
                        if h in {"прізвище", "фамилия", "surname", "lastname"}]
            names = surnames or [i for i, h in enumerate(headers)
                                 if h.startswith(("піб", "фио", "прізвищеімя", "fullname"))]
            emails = [i for i, h in enumerate(headers)
                      if any(key in h for key in ("mail", "пошт", "почт", "еладрес"))]
            if len(names) == 1 and len(emails) == 2:
                matches.append((sheet, number, names[0], bool(surnames), emails))
                break

    if len(matches) != 1:
        sheets = ", ".join(book.sheetnames)
        raise ValueError(f"Ожидается один лист с фамилией или ПІБ и двумя email. Листы: {sheets}")
    return matches[0]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("xlsx", help="Путь к списку студентов (.xlsx)")
    args = parser.parse_args()
    writer = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
    try:
        with closing(load_workbook(args.xlsx, read_only=True, data_only=True)) as book:
            sheet, header, name, separate, emails = find_table(book)
            for row in sheet.iter_rows(min_row=header + 1, values_only=True):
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
