"""
建筑材料主题建模与时间演化分析管线

使用 BERTopic 对建筑材料文本进行主题聚类分析，
生成可视化图表并分析主题的时间演化趋势。
"""

import os
import math
import logging
import pandas as pd
from bertopic import BERTopic
from umap import UMAP
from hdbscan import HDBSCAN
from sklearn.feature_extraction.text import CountVectorizer

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

INPUT_FILE = os.path.join(BASE_DIR, 'data', 'raw', 'New_data_cleaned_all.csv')
PROCESSED_DIR = os.path.join(BASE_DIR, 'data', 'processed')
RESULTS_DIR = os.path.join(BASE_DIR, 'results', 'pipeline')

START_YEAR = 2010
END_YEAR = 2024

BERTOPIC_PARAMS = {
    "n_neighbors": 15,
    "n_components": 5,
    "min_cluster_size": 10,
    "top_n_topics": 15
}

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)


def get_year_from_date(date_val):
    """从日期值中提取年份"""
    if pd.isna(date_val):
        return None
    try:
        date_str = str(date_val).strip()
        if '/' in date_str:
            return int(date_str.split('/')[0])
        elif '-' in date_str:
            return int(date_str.split('-')[0])
        else:
            return int(date_str[:4])
    except Exception:
        return None


def step1_preprocessing():
    """数据预处理：读取并清洗CSV数据"""
    logging.info("--- [Step 1] 开始读取并清洗 CSV 数据 ---")

    if not os.path.exists(PROCESSED_DIR):
        os.makedirs(PROCESSED_DIR)

    try:
        df = pd.read_csv(INPUT_FILE, encoding='utf-8')
    except UnicodeDecodeError:
        try:
            df = pd.read_csv(INPUT_FILE, encoding='gbk')
        except Exception as e:
            logging.error(f"读取 CSV 编码失败: {e}")
            return False
    except FileNotFoundError:
        logging.error(f"找不到文件: {INPUT_FILE}，请检查路径。")
        return False

    if 'date' not in df.columns or '材料' not in df.columns:
        logging.error("CSV 中找不到 'date' 或 '材料' 列，请检查表头！")
        return False

    df['year'] = df['date'].apply(get_year_from_date)
    df_filtered = df[
        (df['year'] >= START_YEAR) & (df['year'] <= END_YEAR)
    ].copy()

    df_filtered = df_filtered.dropna(subset=['材料', 'year'])
    df_filtered['材料'] = df_filtered['材料'].astype(str).str.strip()
    df_filtered = df_filtered[df_filtered['材料'] != '']

    if df_filtered.empty:
        logging.error("在 2010-2024 年份范围内没有提取到有效的材料数据！")
        return False

    docs_df = pd.DataFrame({
        'text': df_filtered['材料'],
        'year': df_filtered['year'].astype(int)
    })

    out_path = os.path.join(PROCESSED_DIR, 'materials_2010_2024.jsonl')
    docs_df.to_json(out_path, orient='records', lines=True, force_ascii=False)

    logging.info(f"数据清洗完成。有效条目: {len(docs_df)} 条")
    return True


def step2_topic_modeling():
    """主题建模：训练BERTopic模型并生成可视化"""
    logging.info("--- [Step 2] 开始进行文本聚类与可视化分析 ---")

    data_path = os.path.join(PROCESSED_DIR, 'materials_2010_2024.jsonl')
    output_dir = os.path.join(RESULTS_DIR, 'Materials_Evolution_2010_2024')

    if not os.path.exists(data_path):
        logging.error("找不到预处理后的数据文件。")
        return

    df = pd.read_json(data_path, lines=True)
    docs = df['text'].tolist()
    timestamps = df['year'].tolist()

    if len(docs) < 10:
        logging.error(f"数据量过少（{len(docs)}条），无法进行聚类分析。")
        return

    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    current_n_neighbors = min(BERTOPIC_PARAMS["n_neighbors"], len(docs) - 1)
    current_n_neighbors = max(2, current_n_neighbors)
    current_n_components = min(BERTOPIC_PARAMS["n_components"], len(docs) - 2)
    current_n_components = max(2, current_n_components)
    current_min_cluster = min(
        BERTOPIC_PARAMS["min_cluster_size"],
        max(2, len(docs) // 10)
    )

    vectorizer_model = CountVectorizer(stop_words=["未知", "无"])
    umap_model = UMAP(
        n_neighbors=current_n_neighbors,
        n_components=current_n_components,
        metric='cosine',
        random_state=42
    )
    hdbscan_model = HDBSCAN(
        min_cluster_size=current_min_cluster,
        metric='euclidean',
        cluster_selection_method='eom',
        prediction_data=True
    )

    logging.info(">> 正在训练 BERTopic 模型，这可能需要一点时间...")
    try:
        topic_model = BERTopic(
            language="chinese (simplified)",
            vectorizer_model=vectorizer_model,
            umap_model=umap_model,
            hdbscan_model=hdbscan_model,
            calculate_probabilities=True,
            verbose=False
        )
        topics, probs = topic_model.fit_transform(docs)
    except Exception as e:
        logging.error(f"模型训练失败: {e}")
        return

    logging.info(">> 正在重置主题编号 (使图表从 Topic 1 开始)...")
    topic_info = topic_model.get_topic_info()
    custom_labels = []
    max_topic = topic_info['Topic'].max()

    for t in range(-1, max_topic + 1):
        if t == -1:
            custom_labels.append("离群值_未分类词汇")
        else:
            words = [word for word, _ in topic_model.get_topic(t)[:4]]
            custom_labels.append(f"{t + 1}_{'_'.join(words)}")

    topic_model.set_topic_labels(custom_labels)

    logging.info(">> 正在生成可视化图表...")
    freq = topic_model.get_topic_info()
    freq.to_excel(os.path.join(output_dir, "topic_info.xlsx"), index=False)

    try:
        logging.info("  -> 生成主题散点图...")
        topic_model.visualize_topics(
            custom_labels=True
        ).write_html(
            os.path.join(output_dir, "visualize_topics_scatter.html")
        )

        logging.info("  -> 生成主题词条形图 (已优化排版防重叠)...")
        fig_bar = topic_model.visualize_barchart(
            top_n_topics=BERTOPIC_PARAMS["top_n_topics"],
            custom_labels=True
        )

        for annotation in fig_bar['layout']['annotations']:
            annotation['font'] = dict(size=11)

        rows = math.ceil(BERTOPIC_PARAMS["top_n_topics"] / 4)
        fig_bar.update_layout(
            height=300 * rows,
            margin=dict(t=80, b=50, l=50, r=50)
        )
        fig_bar.write_html(os.path.join(output_dir, "visualize_barchart.html"))

        logging.info("  -> 生成主题相似度矩阵 (Similarity Matrix)...")
        fig_heatmap = topic_model.visualize_heatmap(
            n_clusters=BERTOPIC_PARAMS["top_n_topics"] - 1,
            custom_labels=True
        )
        fig_heatmap.update_layout(
            xaxis=dict(tickangle=-45),
            yaxis=dict(tickangle=0),
            margin=dict(b=120)
        )
        fig_heatmap.write_html(
            os.path.join(output_dir, "visualize_similarity_matrix.html")
        )

        logging.info("  -> 生成层次聚类树 (Hierarchical Clustering)...")
        if len(freq) > 3:
            fig_hierarchy = topic_model.visualize_hierarchy(
                top_n_topics=BERTOPIC_PARAMS["top_n_topics"],
                custom_labels=True
            )
            fig_hierarchy.write_html(
                os.path.join(output_dir, "visualize_hierarchical_clustering.html")
            )

        logging.info("  -> 生成时间演化图并拆分单条折线...")
        topics_over_time = topic_model.topics_over_time(
            docs, timestamps, nr_bins=None
        )
        topics_over_time.to_excel(
            os.path.join(output_dir, "time_evolution_data.xlsx"),
            index=False
        )

        fig_time = topic_model.visualize_topics_over_time(
            topics_over_time,
            top_n_topics=BERTOPIC_PARAMS["top_n_topics"],
            custom_labels=True
        )
        fig_time.write_html(
            os.path.join(output_dir, "visualize_time_evolution_combined.html")
        )

        indiv_trend_dir = os.path.join(output_dir, "Individual_Topic_Trends")
        os.makedirs(indiv_trend_dir, exist_ok=True)
        valid_topics = [
            t for t in freq['Topic'].tolist()
            if t != -1
        ][:BERTOPIC_PARAMS["top_n_topics"]]

        for t in valid_topics:
            try:
                fig_single = topic_model.visualize_topics_over_time(
                    topics_over_time,
                    topics=[t],
                    custom_labels=True
                )
                topic_name = custom_labels[t + 1]
                safe_name = "".join([
                    c if c.isalnum() or c in ['_', '-'] else '_'
                    for c in topic_name
                ])
                fig_single.write_html(
                    os.path.join(indiv_trend_dir, f"Trend_{safe_name}.html")
                )
            except Exception as e:
                logging.warning(f"生成主题 {t} 的独立折线图失败: {e}")

    except Exception as e:
        logging.warning(f"部分图表生成失败: {e}")

    logging.info(f"全部分析完成！图表已保存至文件夹: {output_dir}")


def main():
    """主函数"""
    print("=" * 45)
    print("  材料文本聚类与时间演化分析管线")
    print("=" * 45)

    if step1_preprocessing():
        step2_topic_modeling()


if __name__ == "__main__":
    main()
