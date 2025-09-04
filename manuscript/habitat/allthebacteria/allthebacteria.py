#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AllTheBacteria数据处理脚本

此脚本用于处理AllTheBacteria数据库的生境数据，生成两个映射关系：
1. ORF到基因组的映射（map_orf_genome）
2. 基因组到生境的映射（map_genome_biome）
"""

import pandas as pd
import json
from pathlib import Path
from collections import defaultdict


def process_file(filepath: Path) -> tuple[dict, dict]:
    """
    读取并处理单个length文件，返回orf_genome和genome_biome的映射关系。
    
    Args:
        filepath: 输入文件路径
        
    Returns:
        tuple: (map_orf_genome, map_genome_biome_part)
            - map_orf_genome: ORF到基因组的映射字典
            - map_genome_biome_part: 基因组到生境的映射字典
    """
    df = pd.read_csv(filepath, dtype=str)
    df.dropna(inplace=True)
    
    # 修正列名
    df.rename(columns={'id': 'orf_id', 'AllTheBac': 'biome_record'}, inplace=True)

    # --- 数据处理 ---
    # 1. 向量化拆分'biome_record'列
    df['biome_record'] = df['biome_record'].str.split('##')
    
    # 2. 将列表展开为多行
    df_exploded = df.explode('biome_record')
    
    # 3. 再次向量化拆分，直接生成'biome'和'genome'两列
    df_exploded[['biome', 'genome']] = df_exploded['biome_record'].str.split(';', expand=True)

    # --- 构建映射字典 ---
    # 4. 构建map_orf_genome
    map_orf_genome = df_exploded.groupby('orf_id')['genome'].apply(list).to_dict()

    # 5. 构建map_genome_biome_part
    map_genome_biome_part = df_exploded.groupby('genome')['biome'].apply(list).to_dict()
    
    return map_orf_genome, map_genome_biome_part


def main():
    """
    主函数：处理所有length文件并保存结果。
    """
    # 定义路径
    base_data_path = Path('/mnt/sata2/biome/biome/AllTheBacteria')
    result_path = Path('/home/jovyan/work/habitat/allthebacteria/result')
    orf_genome_path = result_path / 'map_orf_genome'
    
    # 确保输出目录存在
    orf_genome_path.mkdir(parents=True, exist_ok=True)
    (result_path / 'map_genome_biome').parent.mkdir(parents=True, exist_ok=True)
    
    # 初始化全局映射字典
    map_genome_biome_total = defaultdict(list)
    
    # 处理所有length文件
    for length in range(6, 101):
        file_path = base_data_path / f'length_{length}.csv'
        print(f"Processing {file_path}...")

        if not file_path.exists():
            print(f"Warning: File not found, skipping: {file_path}")
            continue

        # 处理单个文件
        map_orf_genome, map_genome_biome_part = process_file(file_path)
        
        # 合并全局的map_genome_biome
        for genome, biomes in map_genome_biome_part.items():
            map_genome_biome_total[genome].extend(biomes)

        # 保存map_orf_genome字典
        path_map_orf_genome = orf_genome_path / f'length_{length}.json'
        with open(path_map_orf_genome, 'w', encoding='utf-8') as f:
            json.dump(map_orf_genome, f, indent=4)

    # 去重并保存map_genome_biome字典
    for genome in map_genome_biome_total:
        map_genome_biome_total[genome] = list(set(map_genome_biome_total[genome]))

    path_map_genome_biome = result_path / 'map_genome_biome.json'
    with open(path_map_genome_biome, 'w', encoding='utf-8') as f:
        json.dump(map_genome_biome_total, f, indent=4)

    print("All files processed and results saved.")


if __name__ == "__main__":
    main()