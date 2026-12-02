import matplotlib.pyplot as plt


def plot_data(data, ax, title):
    data = data.sort_values(by=data.columns[-1], ascending=False).head(5)
    data.T.plot(ax=ax, marker='o')
    ax.set_title(title)
    ax.set_xlabel('Дата')
    ax.set_ylabel('Кількість боргів')
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=8, loc='upper right')


def plot_all(students, disciplines, groups):
    fig, axes = plt.subplots(3, 1, figsize=(12, 10), layout='constrained')
    plot_data(disciplines, axes[0], 'Динаміка заборгованостей за дисциплінами')
    plot_data(groups, axes[1], 'Динаміка заборгованостей за групами')
    plot_data(students, axes[2], 'Динаміка заборгованостей за студентами')
    plt.show()
    return fig
