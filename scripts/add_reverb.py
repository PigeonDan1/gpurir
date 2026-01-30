#!/usr/bin/env python3
"""
命令行工具：添加混响和噪声
Usage:
    python add_reverb.py -i input.wav -o output.wav
    python add_reverb.py -i input.wav -o output.wav --t60 0.8 --snr 20
"""

import argparse
import sys
from pathlib import Path

# 添加 src 到路径
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from augmentor import AudioAugmentor


def main():
    parser = argparse.ArgumentParser(
        description="语音混响和噪声增强工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 默认参数处理
  python add_reverb.py -i input.wav -o output.wav
  
  # 强混响 (T60=0.8s) + 低噪声 (SNR=20dB)
  python add_reverb.py -i input.wav -o output.wav --t60 0.8 --snr 20
  
  # 小房间 + 高噪声
  python add_reverb.py -i input.wav -o output.wav --room 3 3 2.5 --snr 5
  
  # 指定随机种子（保证可复现）
  python add_reverb.py -i input.wav -o output.wav --seed 123
        """
    )
    
    # 输入输出参数
    parser.add_argument("-i", "--input", required=True,
                       help="输入音频文件路径 (支持 .wav, .flac 等)")
    parser.add_argument("-o", "--output", required=True,
                       help="输出音频文件路径")
    
    # 混响参数
    parser.add_argument("--t60", type=float, default=0.5,
                       help="混响时间 T60 (秒)，范围: 0.1-2.0 (默认: 0.5)")
    parser.add_argument("--room", nargs=3, type=float, 
                       default=[5.0, 4.0, 3.0],
                       metavar=("LENGTH", "WIDTH", "HEIGHT"),
                       help="房间尺寸: 长 宽 高 (米) (默认: 5 4 3)")
    
    # 噪声参数
    parser.add_argument("--snr", type=float, default=15.0,
                       help="信噪比 SNR (dB)，越高噪声越小 (默认: 15)")
    
    # 其他参数
    parser.add_argument("--seed", type=int, default=42,
                       help="随机种子，用于可复现性 (默认: 42)")
    parser.add_argument("-v", "--verbose", action="store_true",
                       help="显示详细信息")
    parser.add_argument("--version", action="version", version="%(prog)s 1.0.0")
    
    args = parser.parse_args()
    
    # 验证输入文件
    if not Path(args.input).exists():
        print(f"错误: 输入文件不存在: {args.input}")
        sys.exit(1)
    
    # 验证参数范围
    if args.t60 <= 0 or args.t60 > 3.0:
        print(f"警告: T60 值 {args.t60} 超出合理范围 (0.1-3.0s)")
    
    if args.snr < -10 or args.snr > 50:
        print(f"警告: SNR 值 {args.snr}dB 超出合理范围 (-10 到 50dB)")
    
    # 创建增强器
    augmentor = AudioAugmentor(
        room_sz=tuple(args.room),
        t60=args.t60,
        snr_db=args.snr,
        seed=args.seed
    )
    
    # 处理音频
    try:
        info = augmentor.process(args.input, args.output)
        
        if args.verbose:
            print("\n" + "="*50)
            print("处理完成!")
            print("="*50)
            print(f"输入文件: {info['input_file']}")
            print(f"输出文件: {info['output_file']}")
            print(f"采样率: {info['sample_rate']} Hz")
            print(f"时长: {info['duration']:.2f}s")
            print(f"房间尺寸: {info['room_size']} m")
            print(f"混响时间 T60: {info['t60']:.2f}s")
            print(f"信噪比 SNR: {info['snr_db']:.1f}dB")
            print(f"RIR 长度: {info['rir_length']} 样本")
            print(f"随机种子: {info['seed']}")
            print("="*50)
        else:
            print(f"✓ 处理完成: {args.output}")
            
    except Exception as e:
        print(f"错误: 处理失败 - {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
