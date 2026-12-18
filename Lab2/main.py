import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


FEATURES = ["AT", "V", "AP", "RH"]
TARGET = "PE"
DEFAULT_CSV = Path(__file__).resolve().parent / "data" / "power_plant.csv"


class MinMaxScaler:
    def __init__(self, train):
        self.minimum = train.min(axis=0)
        self.span = train.max(axis=0) - self.minimum

    def transform(self, values):
        centered = values - self.minimum
        return np.divide(
            centered, self.span, out=np.zeros_like(centered, dtype=float), where=self.span != 0
        )

    def inverse_transform(self, values):
        return values * self.span + self.minimum


def load_csv(path):
    columns = FEATURES + [TARGET]
    frame = pd.read_csv(path, usecols=columns)
    values = frame[columns].to_numpy(dtype=float)
    if len(values) < 2 or not np.isfinite(values).all():
        raise ValueError("CSV має містити щонайменше два рядки скінченних чисел.")
    return values


def split_data(values, seed):
    indices = np.random.default_rng(seed).permutation(len(values))
    test_count = max(1, round(len(values) * 0.05))
    return values[indices[test_count:]], values[indices[:test_count]]


def mse(actual, predicted):
    return float(np.mean((actual - predicted) ** 2))


class Perceptron:
    def __init__(self, hidden_neurons=5, seed=42):
        rng = np.random.default_rng(seed)
        self.w1 = rng.uniform(-0.5, 0.5, (4, hidden_neurons))
        self.b1 = np.zeros(hidden_neurons)
        self.w2 = rng.uniform(-0.5, 0.5, (hidden_neurons, 3))
        self.b2 = np.zeros(3)
        self.w3 = rng.uniform(-0.5, 0.5, (3, 1))
        self.b3 = np.zeros(1)

    @staticmethod
    def sigmoid(z):
        return np.exp(-np.logaddexp(0, -z))

    def forward(self, x):
        hidden = self.sigmoid(x @ self.w1 + self.b1)
        hidden2 = self.sigmoid(hidden @ self.w2 + self.b2)
        output = self.sigmoid(hidden2 @ self.w3 + self.b3)
        return hidden, hidden2, output

    def predict(self, x):
        return self.forward(x)[2]

    def backward(self, x, y, hidden, hidden2, output):
        delta_out = (2 / len(x)) * (output - y) * output * (1 - output)
        delta_hidden2 = (delta_out @ self.w3.T) * hidden2 * (1 - hidden2)
        delta_hidden = (delta_hidden2 @ self.w2.T) * hidden * (1 - hidden)
        dw1 = x.T @ delta_hidden
        db1 = delta_hidden.sum(axis=0)
        dw2 = hidden.T @ delta_hidden2
        db2 = delta_hidden2.sum(axis=0)
        dw3 = hidden2.T @ delta_out
        db3 = delta_out.sum(axis=0)
        return dw1, db1, dw2, db2, dw3, db3

    def fit(self, x, y, learning_rate, max_epochs, target_mse, seed=42):
        rng = np.random.default_rng(seed)
        history = []
        batch_size = 128
        step_epoch = 50
        for _ in range(max_epochs):
            indices = rng.permutation(len(x))
            for start in range(0, len(x), batch_size):
                batch = indices[start:start + batch_size]
                x_batch, y_batch = x[batch], y[batch]
                hidden, hidden2, output = self.forward(x_batch)
                dw1, db1, dw2, db2, dw3, db3 = self.backward(x_batch, y_batch, hidden, hidden2, output)
                self.w1 -= learning_rate * dw1
                self.b1 -= learning_rate * db1
                self.w2 -= learning_rate * dw2
                self.b2 -= learning_rate * db2
                self.w3 -= learning_rate * dw3
                self.b3 -= learning_rate * db3

            error = mse(y, self.predict(x))
            history.append(error)
            if len(history) % step_epoch == 0:
                print(f"Епоха {len(history)}: навчальна MSE = {history[-1]}")
            if error <= target_mse:
                break
        return history


def save_plots(history, actual, predicted, output_dir):
    output_dir.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(7, 4), layout="constrained")
    ax.plot(range(1, len(history) + 1), history, color="#176985", marker="." if len(history) == 1 else None)
    ax.set(title="Помилка на навчальній вибірці", xlabel="Епоха", ylabel="MSE (нормована PE)")
    ax.grid(alpha=0.25)
    fig.savefig(output_dir / "training_error.png", dpi=160)
    plt.close(fig)

    lower = float(min(actual.min(), predicted.min()))
    upper = float(max(actual.max(), predicted.max()))
    fig, ax = plt.subplots(figsize=(6, 6), layout="constrained")
    ax.scatter(actual.ravel(), predicted.ravel(), s=16, alpha=0.55, color="#176985", label="Тестові приклади")
    ax.plot([lower, upper], [lower, upper], "--", color="#ae542d", label="Точний прогноз")
    ax.set(title="Фактична та прогнозована потужність", xlabel="Фактична PE, МВт", ylabel="Прогнозована PE, МВт")
    ax.set_aspect("equal", adjustable="box")
    ax.grid(alpha=0.25)
    ax.legend()
    fig.savefig(output_dir / "actual_vs_predicted.png", dpi=160)
    plt.close(fig)


def manual_prediction(model, x_scaler, y_scaler):
    prompts = [
        "AT — температура повітря, °C",
        "V — вакуум у системі відведення пари, см рт. ст.",
        "AP — атмосферний тиск, мбар",
        "RH — відносна вологість, %",
    ]
    print("\nВведіть чотири значення. Enter без значення завершує роботу.")
    values = []
    for prompt in prompts:
        while True:
            try:
                raw = input(f"{prompt}: ").strip()
                if not raw:
                    return
                value = float(raw.replace(",", "."))
                if not np.isfinite(value):
                    raise ValueError
            except (EOFError, KeyboardInterrupt):
                print()
                return
            except ValueError:
                print("Введіть скінченне число, наприклад 14.96.")
                continue
            values.append(value)
            break
    x = x_scaler.transform(np.array([values]))
    prediction = y_scaler.inverse_transform(model.predict(x)).item()
    print(f"Прогнозована потужність PE: {prediction:.2f} МВт")


def main():
    parser = argparse.ArgumentParser(description="Прогноз потужності електростанції персептроном 4–H–1.")
    parser.add_argument("--csv", type=Path, default=DEFAULT_CSV, help="шлях до CSV")
    parser.add_argument("--hidden", type=int, default=5, help="кількість прихованих нейронів")
    parser.add_argument("--learning-rate", type=float, default=0.5, help="швидкість навчання")
    parser.add_argument("--epochs", type=int, default=1000, help="максимум епох")
    parser.add_argument("--target-mse", type=float, default=0.0035, help="поріг навчальної MSE")
    parser.add_argument("--seed", type=int, default=42, help="початкове число генератора")
    parser.add_argument("--output-dir", type=Path, default=Path("results"), help="каталог графіків")
    parser.add_argument("--no-input", action="store_true", help="пропустити ручне введення")
    args = parser.parse_args()

    if min(args.hidden, args.epochs) < 1 or args.seed < 0:
        parser.error("Кількість епох і нейронів має бути додатною, seed — невід’ємним.")
    if not np.isfinite(args.learning_rate) or not 0 < args.learning_rate <= 1:
        parser.error("Швидкість навчання має бути в інтервалі (0, 1].")
    if not np.isfinite(args.target_mse) or args.target_mse < 0:
        parser.error("Поріг MSE має бути скінченним невід’ємним числом.")
    try:
        train, test = split_data(load_csv(args.csv), args.seed)
    except (OSError, ValueError) as error:
        parser.error(f"Не вдалося прочитати CSV: {error}")

    x_scaler = MinMaxScaler(train[:, :4])
    y_scaler = MinMaxScaler(train[:, 4:])
    x_train = x_scaler.transform(train[:, :4])
    y_train = y_scaler.transform(train[:, 4:])
    x_test = x_scaler.transform(test[:, :4])
    y_test = test[:, 4:]

    model = Perceptron(args.hidden, args.seed)
    initial_error = mse(y_train, model.predict(x_train))
    history = model.fit(x_train, y_train, args.learning_rate, args.epochs, args.target_mse, args.seed)
    y_pred_scaled = model.predict(x_test)
    test_error_scaled = mse(y_scaler.transform(y_test), y_pred_scaled)
    y_pred = y_scaler.inverse_transform(y_pred_scaled)
    test_error = mse(y_test, y_pred)
    baseline_error = mse(y_test, train[:, 4:].mean())

    print(f"Архітектура: 4–{args.hidden}-3–1")
    print(f"Рядків: {len(train) + len(test)} | Навчання: {len(train)} | Тест: {len(test)}")
    print(f"Навчальна MSE: {initial_error:.6f} → {history[-1]:.6f}")
    reason = "досягнуто порога MSE" if history[-1] <= args.target_mse else "досягнуто ліміту епох"
    print(f"Епох: {len(history)} ({reason})")
    print(f"Тестова MSE (нормована PE): {test_error_scaled:.6f}")
    print(f"Тестова MSE: {test_error:.2f} МВт² | RMSE: {np.sqrt(test_error):.2f} МВт")
    print(f"Тестова RMSE прогнозу середнім навчальним PE: {np.sqrt(baseline_error):.2f} МВт")
    save_plots(history, y_test, y_pred, args.output_dir)
    print(f"Графіки: {args.output_dir.resolve()}")
    if not args.no_input:
        manual_prediction(model, x_scaler, y_scaler)


if __name__ == "__main__":
    main()
