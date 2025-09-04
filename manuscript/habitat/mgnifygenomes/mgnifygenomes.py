#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MGnify Genomes数据处理脚本

此脚本用于处理MGnify Genomes数据库的生境数据，生成两个映射关系：
1. ORF到基因组的映射（map_orf_genome）
2. 基因组到生境的映射（map_genome_biome）
"""

import pandas as pd
import json
from pathlib import Path
from collections import defaultdict


def process_file(filepath: Path) -> tuple[dict, dict]:
    """
    读取并处理单个TSV文件，返回orf_genome和genome_biome的映射关系。
    
    Args:
        filepath: 输入文件路径
        
    Returns:
        tuple: (map_orf_genome, map_genome_biome_part)
            - map_orf_genome: ORF到基因组的映射字典
            - map_genome_biome_part: 基因组到生境的映射字典
    """
    # 读取TSV文件
    df = pd.read_csv(filepath, dtype=str)
    
    # 获取第一列作为id_vars，其余列为value_vars
    id_col = df.columns[0]
    value_cols = df.columns[1:]
    
    # --- 数据处理 ---
    # 1. 宽表转长表，忽略没有biome_record的行
    df_long = df.melt(id_vars=[id_col], value_vars=value_cols, value_name='record').dropna(subset=['record'])

    # 2. 向量化拆分'record'列，获取biome_id和genomes
    split_records = df_long['record'].str.split(';')
    
    # 3. 提取biome_id和genomes
    df_long['biome_id'] = split_records.str[0]
    df_long['genomes'] = split_records.str[1:]
    
    # 4. 展开'genomes'列表，使得每行只有一个genome
    df_tidy = df_long.explode('genomes').dropna(subset=['genomes'])
    df_tidy.rename(columns={id_col: 'orf_id', 'genomes': 'genome'}, inplace=True)
    
    # --- 构建映射字典 ---
    # 5. 构建map_orf_genome
    map_orf_genome = df_tidy.groupby('orf_id')['genome'].apply(list).to_dict()
    
    # 6. 构建map_genome_biome_part
    map_genome_biome_part = df_tidy.groupby('genome')['biome_id'].apply(set).to_dict()
    
    return map_orf_genome, map_genome_biome_part


def main():
    """
    主函数：处理所有length文件并保存结果。
    """
    # 定义路径
    base_data_path = Path('/mnt/sata2/biome/biome/MGnify')
    result_path = Path('/home/jovyan/work/habitat/mgnifygenomes/result')
    orf_genome_path = result_path / 'map_orf_genome'
    
    # 确保输出目录存在
    orf_genome_path.mkdir(parents=True, exist_ok=True)
    
    # 初始化全局映射字典
    map_genome_biome_total = defaultdict(set)
    
    # 处理所有length文件
    for length in range(6, 101):
        file_path = base_data_path / f'length_{length}.tsv'
        print(f"Processing {file_path}...")

        if not file_path.exists():
            print(f"Warning: File not found, skipping: {file_path}")
            continue

        # 处理单个文件
        map_orf_genome, map_genome_biome_part = process_file(file_path)
        
        # 合并全局的map_genome_biome
        for genome, biomes_set in map_genome_biome_part.items():
            map_genome_biome_total[genome].update(biomes_set)

        # 保存map_orf_genome字典
        path_map_orf_genome = orf_genome_path / f'length_{length}.json'
        with open(path_map_orf_genome, 'w', encoding='utf-8') as f:
            json.dump(map_orf_genome, f, indent=4)

    # 将set转换为list以便JSON序列化
    final_map_genome_biome = {genome: list(biomes) for genome, biomes in map_genome_biome_total.items()}
    
    path_map_genome_biome = result_path / 'map_genome_biome.json'
    with open(path_map_genome_biome, 'w', encoding='utf-8') as f:
        json.dump(final_map_genome_biome, f, indent=4)

    print("All files processed and results saved.")


if __name__ == "__main__":
    main()