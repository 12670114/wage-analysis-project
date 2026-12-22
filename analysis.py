"""賃金集計処理。元のExcelファイルは変更しない。"""
import pandas as pd

SHEET = '分かりやすくしたやつ(グラフ用)'


def load_data(path):
    df = pd.read_excel(path, sheet_name=SHEET, header=2)
    df = df.rename(columns={'産業・業種': '業界'})
    df = df[df['業界'].notna() & (df['業界'] != '産業計')].copy()
    columns = [c for c in df.columns if '・' in str(c) and ('大学' in str(c))]
    data = df.melt(id_vars='業界', value_vars=columns, var_name='区分', value_name='平均賃金')
    data['平均賃金'] = pd.to_numeric(data['平均賃金'], errors='coerce')
    data = data.dropna(subset=['平均賃金'])
    data[['性別', '学歴']] = data['区分'].str.split('・', n=1, expand=True)
    return data


def analyze(data, gender='男女', education='大学卒', industry='すべて'):
    subset = data[(data['性別'] == gender) & (data['学歴'] == education)].copy()
    if industry != 'すべて':
        subset = subset[subset['業界'] == industry]
    if subset.empty:
        return None, pd.DataFrame(columns=['業界', '平均賃金'])
    return float(subset['平均賃金'].mean()), subset[['業界', '平均賃金']].sort_values('平均賃金', ascending=False)
