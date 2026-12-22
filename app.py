"""Gradioの表示処理。統計計算はanalysis.pyを利用。"""
import gradio as gr
import matplotlib.pyplot as plt
from matplotlib import font_manager
from analysis import load_data, analyze

DATA = None


def show(file_path, gender, education, industry):
    global DATA
    if not file_path:
        return 'Excelファイルをアップロードしてください。', None, None
    try:
        DATA = load_data(file_path)
        value, table = analyze(DATA, gender, education, industry)
        if value is None:
            return '該当するデータがありません。', None, table
        fig, ax = plt.subplots(figsize=(9, max(4, len(table) * .32)))
        # 日本語フォントがない環境でも動作させる
        fonts = [f.name for f in font_manager.fontManager.ttflist]
        for name in ['Noto Sans CJK JP', 'IPAexGothic', 'IPAGothic', 'Yu Gothic']:
            if name in fonts:
                plt.rcParams['font.family'] = name
                break
        ax.barh(table['業界'].iloc[::-1], table['平均賃金'].iloc[::-1], color='#4285b4')
        ax.set_xlabel('推定平均月額賃金（万円）')
        ax.set_title(f'{gender}・{education} の業界別比較')
        fig.tight_layout()
        return f'対象業界数: {len(table)} / 業界別推定平均賃金の単純平均: {value:.1f} 万円/月', fig, table
    except Exception as exc:
        return f'読み込みエラー: {exc}', None, None


with gr.Blocks(title='業界別賃金分析') as demo:
    gr.Markdown('# データサイエンス学生のための業界別賃金分析')
    gr.Markdown('e-Stat由来の加工済みExcelを使った推定値の比較です。個人の予測賃金ではありません。')
    file = gr.File(label='Excelファイル（.xlsx）', file_types=['.xlsx'], type='filepath')
    with gr.Row():
        gender = gr.Dropdown(['男女', '男性', '女性'], value='男女', label='性別')
        education = gr.Dropdown(['大学卒', '大学院卒'], value='大学卒', label='学歴')
    industry = gr.Dropdown(['すべて'], value='すべて', label='業界')
    button = gr.Button('分析する', variant='primary')
    result = gr.Textbox(label='集計結果')
    plot = gr.Plot(label='業界別グラフ')
    table = gr.Dataframe(label='集計表')

    def update_industries(path):
        if not path:
            return gr.update(choices=['すべて'], value='すべて')
        try:
            df = load_data(path)
            return gr.update(choices=['すべて'] + sorted(df['業界'].unique().tolist()), value='すべて')
        except Exception:
            return gr.update(choices=['すべて'], value='すべて')

    file.change(update_industries, inputs=file, outputs=industry)
    button.click(show, inputs=[file, gender, education, industry], outputs=[result, plot, table])

if __name__ == '__main__':
    demo.launch()
