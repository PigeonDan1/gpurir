#!/usr/bin/env python3
"""
项目测试脚本
"""

import sys
from pathlib import Path

# 添加 src 到路径
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

def test_imports():
    """测试所有依赖是否能正常导入"""
    print("测试依赖导入...")
    try:
        import numpy as np
        import soundfile as sf
        import gpuRIR
        from augmentor import AudioAugmentor
        print("✓ 所有依赖导入成功")
        return True
    except ImportError as e:
        print(f"✗ 导入失败: {e}")
        return False


def test_gpuRIR():
    """测试 gpuRIR 是否能正常工作"""
    print("\n测试 gpuRIR...")
    try:
        import numpy as np
        import gpuRIR
        
        # 简单测试
        room_sz = np.array([3, 3, 2.5])
        beta = gpuRIR.beta_SabineEstimation(room_sz, 0.3)
        nb_img = gpuRIR.t2n(0.5, room_sz)
        
        print(f"✓ gpuRIR 测试通过")
        print(f"  房间: {room_sz}, 反射系数: {beta[:3]}...")
        return True
    except Exception as e:
        print(f"✗ gpuRIR 测试失败: {e}")
        return False


def test_augmentor():
    """测试 AudioAugmentor 类"""
    print("\n测试 AudioAugmentor...")
    try:
        from augmentor import AudioAugmentor
        
        # 创建实例
        augmentor = AudioAugmentor(
            room_sz=(4, 3, 2.5),
            t60=0.3,
            snr_db=20,
            seed=42
        )
        
        print("✓ AudioAugmentor 创建成功")
        print(f"  房间: {augmentor.room_sz}")
        print(f"  T60: {augmentor.t60}s")
        print(f"  SNR: {augmentor.snr_db}dB")
        return True
    except Exception as e:
        print(f"✗ AudioAugmentor 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    print("="*50)
    print("项目测试")
    print("="*50)
    
    results = []
    results.append(("依赖导入", test_imports()))
    results.append(("gpuRIR", test_gpuRIR()))
    results.append(("AudioAugmentor", test_augmentor()))
    
    print("\n" + "="*50)
    print("测试结果")
    print("="*50)
    
    all_passed = True
    for name, passed in results:
        status = "✓ 通过" if passed else "✗ 失败"
        print(f"{name}: {status}")
        if not passed:
            all_passed = False
    
    print("="*50)
    
    if all_passed:
        print("\n✓ 所有测试通过！项目安装成功。")
        return 0
    else:
        print("\n✗ 部分测试失败，请检查安装。")
        return 1


if __name__ == "__main__":
    sys.exit(main())
