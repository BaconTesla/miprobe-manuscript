# 生境数据处理

## 项目概述

本项目用于处理生境数据，将基因组与生境信息对应起来，并建立短肽与基因组之间的关系。

## 数据来源

数据位置：`/mnt/sata2/biome/biome`

包含4个数据库的生境注释信息：
- AllTheBacteria
- MGnify Genomes
- MGnify Proteins
- GMSC

所有数据都按照长度分文件存储，存储格式为`parquet`或`csv`/`tsv`文件。

## 处理目标

### 基因组与生境对应

为了将每个基因组的分类学和生境信息对应起来，需要对已有的生境信息做如下处理：
1. 将数据进行展开，得到每个基因组对应的生境ID

### 短肽与基因组对应

为了将短肽和基因组对应起来（为了绘制稀释度曲线），需要做如下处理：
1. 将数据展开，得到每一个短肽对应的基因组列表
2. 将数据展开，得到每一个基因组对应的短肽列表

## 脚本说明

本项目包含四个主要脚本，分别处理不同数据库的生境数据：

### 1. AllTheBacteria处理脚本

- 文件：`allthebacteria/allthebacteria.py`
- 功能：处理AllTheBacteria数据库的生境数据
- 输入：CSV格式的length文件
- 输出：
  - `map_orf_genome/length_{length}.json`：每个长度的ORF到基因组映射
  - `map_genome_biome.json`：基因组到生境的映射

### 2. MGnify Genomes处理脚本

- 文件：`mgnifygenomes/mgnifygenomes.py`
- 功能：处理MGnify Genomes数据库的生境数据
- 输入：TSV格式的length文件
- 输出：
  - `map_orf_genome/length_{length}.json`：每个长度的ORF到基因组映射
  - `map_genome_biome.json`：基因组到生境的映射

### 3. MGnify Proteins处理脚本

- 文件：`mgnifyproteins/mgnifyproteins.py`
- 功能：处理MGnify Proteins数据库的生境数据
- 输入：Parquet格式的length文件
- 输出：
  - `map_orf_genome/length_{length}.json`：每个长度的ORF到基因组映射
  - `map_genome_biome.json`：基因组到生境的映射

### 4. GMSC处理脚本

- 文件：`gmsc/gmsc.py`
- 功能：处理GMSC数据库的生境数据
- 输入：Parquet格式的length文件
- 输出：
  - `map_orf_genome/length_{length}.json`：每个长度的ORF到基因组映射
  - `map_genome_biome.json`：基因组到生境的映射

## 使用方法

每个脚本都可以独立运行，处理对应数据库的生境数据：

```bash
# 处理AllTheBacteria数据
python allthebacteria/allthebacteria.py

# 处理MGnify Genomes数据
python mgnifygenomes/mgnifygenomes.py

# 处理MGnify Proteins数据
python mgnifyproteins/mgnifyproteins.py

# 处理GMSC数据
python gmsc/gmsc.py
```

## 输出文件格式

### map_orf_genome文件

```json
{
    "orf_id1": ["genome1", "genome2", ...],
    "orf_id2": ["genome3", "genome4", ...],
    ...
}
```

### map_genome_biome文件

```json
{
    "genome1": ["biome1", "biome2", ...],
    "genome2": ["biome3", "biome4", ...],
    ...
}
```