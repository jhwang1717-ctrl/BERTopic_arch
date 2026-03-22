# BERTopic 建筑材料主题分析

基于 BERTopic 的建筑材料主题建模与演化分析项目。本项目对 2010-2024 年间的建筑材料数据进行主题聚类分析，揭示建筑材料的发展趋势和演化规律。

## 项目结构

```
bertopic_arch/
├── src/                    # 源代码目录
│   ├── pipeline.py         # 主题建模主流程
│   └── country_statistics.py # 国家分布统计分析
├── tests/                  # 测试代码目录
├── docs/                   # 文档目录
├── data/                   # 数据目录
│   ├── raw/               # 原始数据
│   └── processed/         # 处理后的数据
├── results/               # 结果输出目录
│   ├── pipeline/          # 主题建模结果
│   └── statistics/        # 统计分析结果
├── requirements.txt       # 依赖包列表
└── README.md             # 项目说明
```

## 功能特性

- **数据预处理**: 清洗和过滤建筑材料数据，提取时间信息
- **主题建模**: 使用 BERTopic 进行文本主题聚类
- **可视化分析**: 
  - 主题散点图
  - 主题词条形图
  - 主题相似度矩阵热力图
  - 层次聚类树状图
  - 主题时间演化趋势图
- **国家分布统计**: 分析项目所在国家的分布情况

## 安装

### 环境要求

- Python >= 3.8
- pip 或 conda

### 安装依赖

```bash
# 克隆仓库
git clone https://github.com/your-username/bertopic_arch.git
cd bertopic_arch

# 创建虚拟环境 (推荐)
python -m venv venv
source venv/bin/activate  # Linux/macOS
# 或 venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt
```

## 使用方法

### 1. 准备数据

将原始数据文件 `New_data_cleaned_all.csv` 放置在 `data/raw/` 目录下。数据文件应包含以下列：
- `date`: 日期信息
- `材料`: 材料描述文本
- `位置`: 项目所在国家/地区

### 2. 运行主题建模

```bash
python src/pipeline.py
```

该脚本将执行以下步骤：
1. 读取并清洗 CSV 数据
2. 过滤 2010-2024 年的数据
3. 训练 BERTopic 模型
4. 生成可视化图表并保存到 `results/pipeline/` 目录

### 3. 运行国家统计

```bash
python src/country_statistics.py
```

该脚本将生成项目国家分布的饼图和柱状图，保存到 `results/statistics/` 目录。

## 参数配置

主要参数在 `src/pipeline.py` 中配置：

```python
BERTOPIC_PARAMS = {
    "n_neighbors": 15,       # UMAP 邻居数
    "n_components": 5,       # UMAP 降维维度
    "min_cluster_size": 10,  # HDBSCAN 最小簇大小
    "top_n_topics": 15       # 分析的热门主题数量
}

START_YEAR = 2010  # 分析起始年份
END_YEAR = 2024    # 分析结束年份
```

## 输出结果

### 主题建模结果 (`results/pipeline/`)

| 文件名 | 描述 |
|--------|------|
| `topic_info.xlsx` | 主题信息汇总表 |
| `visualize_topics_scatter.html` | 主题散点图 |
| `visualize_barchart.html` | 主题词条形图 |
| `visualize_similarity_matrix.html` | 主题相似度矩阵 |
| `visualize_hierarchy.html` | 层次聚类树 |
| `visualize_time_evolution_combined.html` | 时间演化趋势图 |
| `Individual_Topic_Trends/` | 各主题独立趋势图 |

### 统计分析结果 (`results/statistics/`)

| 文件名 | 描述 |
|--------|------|
| `Country_Statistics.xlsx` | 国家分布统计表 |
| `Country_Distribution_Pie.html` | 国家分布饼图 |
| `Country_Distribution_Bar.html` | 国家分布柱状图 |

## 技术栈

- **BERTopic**: 主题建模
- **UMAP**: 降维
- **HDBSCAN**: 聚类
- **Plotly**: 可视化
- **Pandas**: 数据处理

## 许可证

MIT License

## 贡献

欢迎提交 Issue 和 Pull Request。
