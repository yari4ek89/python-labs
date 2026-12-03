from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

folder = Path(__file__).resolve().parent
df = pd.read_csv(folder / 'NN_data(Sheet1).csv', sep=';', decimal=',')

fig, ax = plt.subplots(1, 2, figsize=(11, 5), layout='constrained')
ax[0].scatter(df['CPU GHz'], df['Price'], color='blue')
ax[0].set(xlabel='CPU GHz', ylabel='Price', title='Price від CPU GHz')
ax[1].scatter(df['RAM'], df['Price'], color='green')
ax[1].set(xlabel='RAM', ylabel='Price', title='Price від RAM')
for a in ax:
    a.grid(alpha=0.3)

fig2, ax2 = plt.subplots(figsize=(9, 6))
ax2.scatter(df['Video RAM'], df['Price'], color='blue')
ax2.set(xlabel='Video RAM', ylabel='Price', title='Price від Video RAM та HDD')
ax2.grid(alpha=0.3)
inset = ax2.inset_axes([0.48, 0.08, 0.47, 0.40])
inset.scatter(df['HDD'], df['Price'], color='red', s=12)
inset.set(xlabel='HDD', ylabel='Price', title='Price від HDD')
inset.tick_params(labelsize=8)
inset.grid(alpha=0.3)

print('Налаштування графіка Price від CPU GHz (Enter — стандартне значення)')
title = input('Назва графіка: ') or 'Price від CPU GHz'
color = input('Колір точок (blue, red, green...): ') or 'blue'
marker = input('Форма точок (o, x, s, ^): ') or 'o'
size = float(input('Розмір точок: ') or '30')
xlabel = input('Назва осі X: ') or 'CPU GHz'
ylabel = input('Назва осі Y: ') or 'Price'
ax[0].collections[0].remove()
ax[0].scatter(df['CPU GHz'], df['Price'], c=color, marker=marker, s=size)
ax[0].set(title=title, xlabel=xlabel, ylabel=ylabel)
filename = input('Назва PNG-файлу: ') or 'graph.png'
if not filename.lower().endswith('.png'):
    filename += '.png'
fig.savefig(folder / filename, dpi=150, bbox_inches='tight')
print('Графік збережено:', folder / filename)
plt.show()