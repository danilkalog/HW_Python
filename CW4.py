
import pandas as pd

bad_words = ['?', '-', 'unknown', 'none', 'None', 'N/A', 'null', ' ', '  ']
df = pd.read_csv('dirty_customers.csv', na_values=bad_words)
clean = df.copy()

print('Пропуски в каждом столбце:')
print(df.isna().sum())
print('Дубликаты строк:', df.duplicated().sum())
print('Страны:', df['country'].unique())
print('Статусы:', df['account_status'].unique())
print('Имена:', df['full_name'].unique())
print('Возраст: мин =', df['age'].min(), ' макс =', df['age'].max())
print('Сумма заказа: мин =', df['order_amount'].min(), ' макс =', df['order_amount'].max())
print('Заметки:', df['notes'].unique())
print('Даты:', df['signup_date'].unique()[:15])

un1 = df['country'].unique()
usa_list = [un1[0], un1[2], un1[4], un1[6]]
uk_list = [un1[1], un1[3], un1[5]]
un2 = df['account_status'].unique()

clean = clean.drop(columns=['unused_flag'])
clean = clean.drop_duplicates()
clean = clean.reset_index(drop=True)

name_fix = {'Bob Smit': 'Bob Smith', 'Alice Johnso': 'Alice Johnson',
            'Frank Mille': 'Frank Miller', 'David Brow': 'David Brown',
            'Jack Anderso': 'Jack Anderson', 'Ivy Taylo': 'Ivy Taylor',
            'Hank Moor': 'Hank Moore', 'Eve Davi': 'Eve Davis',
            'Carol Whit': 'Carol White', 'Grace Wilso': 'Grace Wilson'}

notes_fix = {'ReciÃ©ved partial refund': 'Received partial refund',
             'urgent\x00 escalation': 'urgent escalation',
             '�� corrupted note �': 'undefined',
             'lorem ipsum dolor sit amet': 'undefined',
             'sample': 'undefined',
             'test': 'undefined'}

for i in range(len(clean)):
  country = str(clean.loc[i, 'country']).strip()
  if country in usa_list:
    clean.loc[i, 'country'] = 'USA'
  elif country in uk_list:
    clean.loc[i, 'country'] = 'UK'

  age = clean.loc[i, 'age']
  if age < 18 or age > 100:
    clean.loc[i, 'age'] = None

  name = ' '.join(str(clean.loc[i, 'full_name']).split()).title()
  if name in name_fix:
    name = name_fix[name]
  clean.loc[i, 'full_name'] = name

  status = str(clean.loc[i, 'account_status']).strip().capitalize()
  if status in un2:
    clean.loc[i, 'account_status'] = status
  else:
    clean.loc[i, 'account_status'] = None

  amount = clean.loc[i, 'order_amount']
  if amount < 0 or amount >= 1000000.0:
    clean.loc[i, 'order_amount'] = None

  email = clean.loc[i, 'email']
  if pd.notna(email):
    clean.loc[i, 'email'] = email.strip().lower()

  note = clean.loc[i, 'notes']
  if note in notes_fix:
    clean.loc[i, 'notes'] = notes_fix[note]

clean['age'] = clean['age'].fillna(clean['age'].mean()).round().astype(int)
clean['order_amount'] = clean['order_amount'].fillna(clean['order_amount'].median())
clean['email'] = clean['email'].fillna('undefined')
clean['notes'] = clean['notes'].fillna('undefined')

date = clean['signup_date']
d1 = pd.to_datetime(date, format='%Y-%m-%d', errors='coerce')
d2 = pd.to_datetime(date, format='%d-%m-%Y', errors='coerce')
d3 = pd.to_datetime(date, format='%m/%d/%Y', errors='coerce')
d4 = pd.to_datetime(date, format='%B %d, %Y', errors='coerce')
clean['signup_date'] = d1.fillna(d2).fillna(d3).fillna(d4)

print()
print(clean.head(10))


clean.to_csv('clean_customers.csv', index=False)