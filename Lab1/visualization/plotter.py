import matplotlib.pyplot as plt


def plot_data(data, ax, title):
    ax.set_title(title)
    ax.set_xlabel('Дата')
    ax.set_ylabel('Кількість боргів')
    ax.grid(True, alpha=0.3)
    if data.empty:
        ax.text(0.5, 0.5, 'Немає даних за заданими межами',
                ha='center', va='center', transform=ax.transAxes)
        return
    data.T.plot(ax=ax, marker='o')
    ax.legend(fontsize=8, loc='upper right')


def read_bound(prompt, minimum=0):
    while True:
        try:
            value = int(input(prompt))
            if value >= minimum:
                return value
        except ValueError:
            pass
        print(f'Введіть ціле число не менше {minimum}.')


def plot_all(students, disciplines, groups):
    modes = {
        '1': (students, 'Динаміка заборгованостей за студентами'),
        '2': (groups, 'Динаміка заборгованостей за групами'),
        '3': (disciplines, 'Динаміка заборгованостей за дисциплінами'),
    }
    while True:
        choice = input('Графік: 1 - студенти, 2 - групи, 3 - дисципліни: ').strip()
        if choice in modes:
            break
        print('Оберіть 1, 2 або 3.')
    data, title = modes[choice]
    latest = data.iloc[:, -1]
    lower = read_bound('Кількість боргів від: ')
    if choice == '1':
        upper = read_bound('Кількість боргів до: ', lower)
        data = data[latest.between(lower, upper)]
    else:
        data = data[latest >= lower]
    fig, ax = plt.subplots(figsize=(12, 6), layout='constrained')
    plot_data(data, ax, title)
    plt.show()
    return fig
