#!/usr/bin/env python3
"""
使用示例：展示如何使用 AudioAugmentor
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from augmentor import AudioAugmentor, process_audio


def example_1_basic():
    """示例1: 基础用法"""
    print("示例 1: 基础用法")
    print("-" * 50)
    
    # 创建增强器（使用默认参数）
    augmentor = AudioAugmentor()
    
    # 处理音频
    info = augmentor.process(
        input_path="input.wav",
        output_path="output_basic.wav"
    )
    
    print(f"房间: {info['room_size']}")
    print(f"T60: {info['t60']}s")
    print(f"SNR: {info['snr_db']}dB\n")


def example_2_custom_params():
    """示例2: 自定义参数"""
    print("示例 2: 自定义参数")
    print("-" * 50)
    
    # 创建自定义增强器
    augmentor = AudioAugmentor(
        room_sz=(10, 8, 3.5),  # 大房间
        t60=0.8,                # 强混响
        snr_db=20,              # 低噪声
        seed=123                # 固定随机种子
    )
    
    info = augmentor.process(
        input_path="input.wav",
        output_path="output_custom.wav"
    )
    
    print(f"房间: {info['room_size']}")
    print(f"T60: {info['t60']}s (强混响)")
    print(f"SNR: {info['snr_db']}dB (低噪声)\n")


def example_3_convenient_function():
    """示例3: 使用便捷函数"""
    print("示例 3: 便捷函数")
    print("-" * 50)
    
    # 一行代码处理
    info = process_audio(
        input_path="input.wav",
        output_path="output_quick.wav",
        room_sz=(4, 3, 2.5),
        t60=0.3,
        snr_db=10,
        seed=42
    )
    
    print(f"快速处理完成")
    print(f"房间: {info['room_size']}")
    print(f"时长: {info['duration']:.2f}s\n")


def example_4_same_seed():
    """示例4: 相同种子产生相同结果"""
    print("示例 4: 可复现性")
    print("-" * 50)
    
    # 使用相同种子
    augmentor1 = AudioAugmentor(seed=42)
    augmentor2 = AudioAugmentor(seed=42)
    
    print("使用相同种子 (seed=42):")
    print("两次处理会产生完全相同的混响效果")
    print("这在实验对比中非常重要\n")


if __name__ == "__main__":
    print("="*50)
    print("gpuRIR 音频增强示例")
    print("="*50 + "\n")
    
    # 运行所有示例
    example_1_basic()
    example_2_custom_params()
    example_3_convenient_function()
    example_4_same_seed()
    
    print("="*50)
    print("提示: 将 'input.wav' 替换为你的实际音频文件路径")
    print("="*50)
