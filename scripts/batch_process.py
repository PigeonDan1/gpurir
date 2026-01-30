#!/usr/bin/env python3
"""
批量处理脚本：处理整个文件夹的音频
"""

import argparse
import sys
from pathlib import Path
from tqdm import tqdm

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
from augmentor import AudioAugmentor


def batch_process(input_dir: str,
                  output_dir: str,
                  room_sz=(5.0, 4.0, 3.0),
                  t60=0.5,
                  snr_db=15.0,
                  seed=42,
                  extensions=('.wav', '.flac')):
    """
    批量处理音频文件
    
    Args:
        input_dir: 输入目录
        output_dir: 输出目录
        room_sz: 房间尺寸
        t60: 混响时间
        snr_db: 信噪比
        seed: 随机种子（每个文件会使用 seed + file_index）
        extensions: 处理的文件扩展名
    """
    input_path = Path(input_dir)
    output_path = Path(output_dir)
    
    # 创建输出目录
    output_path.mkdir(parents=True, exist_ok=True)
    
    # 查找所有音频文件
    audio_files = []
    for ext in extensions:
        audio_files.extend(input_path.glob(f"*{ext}"))
    
    if not audio_files:
        print(f"未找到音频文件 (扩展名: {extensions})")
        return
    
    print(f"找到 {len(audio_files)} 个音频文件")
    print(f"输出目录: {output_path}")
    print(f"参数: room={room_sz}, T60={t60}s, SNR={snr_db}dB")
    print("-" * 50)
    
    # 处理每个文件
    success_count = 0
    for i, audio_file in enumerate(tqdm(audio_files, desc="处理中")):
        try:
            # 每个文件使用不同的种子（基于基础种子）
            file_seed = seed + i
            
            augmentor = AudioAugmentor(
                room_sz=room_sz,
                t60=t60,
                snr_db=snr_db,
                seed=file_seed
            )
            
            output_file = output_path / audio_file.name
            augmentor.process(str(audio_file), str(output_file))
            success_count += 1
            
        except Exception as e:
            print(f"\n处理失败: {audio_file} - {e}")
    
    print("-" * 50)
    print(f"处理完成: {success_count}/{len(audio_files)} 个文件")


def main():
    parser = argparse.ArgumentParser(
        description="批量音频混响和噪声增强"
    )
    
    parser.add_argument("-i", "--input-dir", required=True,
                       help="输入音频文件夹路径")
    parser.add_argument("-o", "--output-dir", required=True,
                       help="输出音频文件夹路径")
    parser.add_argument("--t60", type=float, default=0.5,
                       help="混响时间 (秒) (默认: 0.5)")
    parser.add_argument("--room", nargs=3, type=float,
                       default=[5.0, 4.0, 3.0],
                       help="房间尺寸: 长 宽 高 (默认: 5 4 3)")
    parser.add_argument("--snr", type=float, default=15.0,
                       help="信噪比 (dB) (默认: 15)")
    parser.add_argument("--seed", type=int, default=42,
                       help="基础随机种子 (默认: 42)")
    parser.add_argument("--ext", nargs="+", default=['.wav', '.flac'],
                       help="处理的文件扩展名 (默认: .wav .flac)")
    
    args = parser.parse_args()
    
    batch_process(
        input_dir=args.input_dir,
        output_dir=args.output_dir,
        room_sz=tuple(args.room),
        t60=args.t60,
        snr_db=args.snr,
        seed=args.seed,
        extensions=tuple(args.ext)
    )


if __name__ == "__main__":
    main()
