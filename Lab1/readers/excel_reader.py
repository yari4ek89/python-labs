from pathlib import Path
import pandas as pd
from datetime import datetime

def get_date(path):
    try:
        path = path.stem.removeprefix("dolg_stud_")
        result = datetime.strptime(path, "%d.%m.%Y")
        return result
    except ValueError as e:
        raise ValueError("Помилка при форматуванні дати пов'язана з назвою файлу") from e

def find_files(path):
    p = Path(path)
    if p.is_dir():
        files = list(p.glob("dolg_stud_*.xls"))
        if not files:
            raise ValueError("Жодного файлу немає")
        files = sorted(files, key=get_date)
        return files
    else:
        raise FileNotFoundError(f"Папки {path} не існує")

def read_all(files):
    data = {}
    if not files:
        raise ValueError("Список файлів порожній")
    for file in files:
        date = file.stem.removeprefix("dolg_stud_")
        try:
            data[date] = pd.read_excel(file)
        except FileNotFoundError:
            print("Файл не існує, був видалений або переміщений")
            continue
        except PermissionError:
            print(f"Немає прав на прочитання файлу: {file.name}")
            continue
        except ValueError:
            print("Pandas не може визначити формат або прочитати вміст")
            continue
        except ImportError:
            raise ImportError("Не встановлена необхідна бібліотека, наприклад xlrd")
        except OSError as e:
            print(f"Інші помилки вводу-виводу: {e}")
            continue
    if not data:
        raise ValueError("Не вдалося прочитати жодного файлу")
    return data