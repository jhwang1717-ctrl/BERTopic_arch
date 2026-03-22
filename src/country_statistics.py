"""
项目所在国家数据统计与可视化分析

统计项目在不同国家的分布情况，
生成饼图和柱状图进行可视化展示。
"""

import os
import logging
import pandas as pd
import plotly.express as px

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

INPUT_FILE = os.path.join(BASE_DIR, 'data', 'raw', 'New_data_cleaned_all.csv')
OUTPUT_DIR = os.path.join(BASE_DIR, 'results', 'statistics')

logging.basicConfig(level=logging.INFO, format='%(message)s')

TOP_N = 15


def load_data():
    """加载CSV数据文件"""
    logging.info(">> 正在读取数据文件...")
    try:
        df = pd.read_csv(INPUT_FILE, encoding='utf-8')
    except UnicodeDecodeError:
        try:
            df = pd.read_csv(INPUT_FILE, encoding='gbk')
        except Exception as e:
            logging.error(f"读取 CSV 失败: {e}")
            return None
    return df


def process_country_data(df):
    """处理国家数据"""
    if '位置' not in df.columns:
        logging.error("CSV 中找不到 '位置' 列，请检查表头是否准确！")
        return None

    df_country = df[['位置']].copy()
    df_country.columns = ['国家']

    df_country = df_country.dropna()
    df_country['国家'] = df_country['国家'].astype(str).str.strip()
    df_country = df_country[df_country['国家'] != '']

    if df_country.empty:
        logging.error("没有提取到有效的国家/位置数据！")
        return None

    return df_country


def calculate_statistics(df_country):
    """计算国家分布统计"""
    logging.info(">> 正在统计国家分布与计算比例...")

    stats_df = df_country['国家'].value_counts().reset_index()
    stats_df.columns = ['国家', '项目数量']

    total_projects = stats_df['项目数量'].sum()
    stats_df['占比(%)'] = (stats_df['项目数量'] / total_projects * 100).round(2)
    stats_df['展示比例'] = stats_df['占比(%)'].astype(str) + '%'

    print("\n" + "-" * 45)
    print(f"总计有效项目数量: {total_projects}")
    print("-" * 45)
    print(stats_df[['国家', '项目数量', '展示比例']].to_string(index=False))
    print("-" * 45 + "\n")

    return stats_df, total_projects


def save_statistics(stats_df):
    """保存统计结果到Excel"""
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)

    excel_path = os.path.join(OUTPUT_DIR, 'Country_Statistics.xlsx')
    stats_df.to_excel(excel_path, index=False)
    logging.info(f"统计表格已保存至: {excel_path}")


def prepare_plot_data(stats_df, total_projects):
    """准备可视化数据"""
    if len(stats_df) > TOP_N:
        top_df = stats_df.iloc[:TOP_N].copy()
        other_sum = stats_df.iloc[TOP_N:]['项目数量'].sum()
        other_row = pd.DataFrame({
            '国家': ['其他 (Others)'],
            '项目数量': [other_sum],
            '占比(%)': [(other_sum / total_projects * 100)],
            '展示比例': [f"{(other_sum / total_projects * 100):.2f}%"]
        })
        plot_df = pd.concat([top_df, other_row], ignore_index=True)
    else:
        plot_df = stats_df.copy()

    return plot_df


def create_visualizations(plot_df):
    """创建可视化图表"""
    logging.info(">> 正在生成可视化图表...")

    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)

    fig_pie = px.pie(
        plot_df,
        names='国家',
        values='项目数量',
        title='项目分布国家占比 (饼图)',
        hover_data=['展示比例'],
        hole=0.3
    )
    fig_pie.update_traces(textposition='inside', textinfo='percent+label')
    pie_path = os.path.join(OUTPUT_DIR, 'Country_Distribution_Pie.html')
    fig_pie.write_html(pie_path)

    plot_df = plot_df.sort_values(by='项目数量', ascending=True)
    fig_bar = px.bar(
        plot_df,
        x='项目数量',
        y='国家',
        orientation='h',
        title='项目分布国家数量 (横向柱状图)',
        text='展示比例',
        color='项目数量',
        color_continuous_scale='Blues'
    )
    fig_bar.update_traces(textposition='outside')
    fig_bar.update_layout(margin=dict(r=50))
    bar_path = os.path.join(OUTPUT_DIR, 'Country_Distribution_Bar.html')
    fig_bar.write_html(bar_path)

    logging.info(f"饼图已保存至: {pie_path}")
    logging.info(f"柱状图已保存至: {bar_path}")


def main():
    """主函数"""
    print("=" * 45)
    print("     项目所在国家数据统计与可视化分析")
    print("=" * 45 + "\n")

    df = load_data()
    if df is None:
        return

    df_country = process_country_data(df)
    if df_country is None:
        return

    stats_df, total_projects = calculate_statistics(df_country)
    save_statistics(stats_df)

    plot_df = prepare_plot_data(stats_df, total_projects)
    create_visualizations(plot_df)

    print("\n所有任务已结束！")


if __name__ == "__main__":
    main()
