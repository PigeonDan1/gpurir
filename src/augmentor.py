#!/usr/bin/env python3
"""
核心功能模块：混响和噪声处理
"""

import numpy as np
import soundfile as sf
import gpuRIR
from typing import Tuple, Optional


class AudioAugmentor:
    """音频增强器：添加混响和噪声"""
    
    def __init__(self, 
                 room_sz: Tuple[float, float, float] = (5.0, 4.0, 3.0),
                 t60: float = 0.5,
                 snr_db: float = 15.0,
                 seed: int = 42,
                 margin: float = 0.5,
                 min_src_mic_dist: float = 1.0):
        """
        初始化音频增强器
        
        Args:
            room_sz: 房间尺寸 (长, 宽, 高) 单位：米
            t60: 混响时间 (秒)
            snr_db: 信噪比 (dB)，越高噪声越小
            seed: 随机种子
            margin: 声源/麦克风离墙的最小距离 (米)
            min_src_mic_dist: 声源和麦克风的最小距离 (米)
        """
        self.room_sz = np.array(room_sz, dtype=np.float32)
        self.t60 = t60
        self.snr_db = snr_db
        self.seed = seed
        self.margin = margin
        self.min_src_mic_dist = min_src_mic_dist
        self.rng = np.random.default_rng(seed)
        
    def _sample_position(self) -> np.ndarray:
        """在房间内随机采样一个位置"""
        return self.rng.uniform(
            self.margin, 
            self.room_sz - self.margin, 
            size=3
        ).astype(np.float32)
    
    def _generate_rir(self, fs: int) -> np.ndarray:
        """
        生成房间脉冲响应 (RIR)
        
        Args:
            fs: 采样率
            
        Returns:
            RIR 数组
        """
        # 计算反射系数
        beta = gpuRIR.beta_SabineEstimation(self.room_sz, self.t60)
        
        # 计算 RIR 长度和镜像源数量
        Tmax = min(2.0, self.t60 * 2.5)
        nb_img = gpuRIR.t2n(Tmax, self.room_sz)
        
        # 随机放置麦克风
        pos_mic = self._sample_position()
        
        # 随机放置声源，确保与麦克风有足够距离
        pos_src = self._sample_position()
        attempts = 0
        max_attempts = 50
        
        while np.linalg.norm(pos_src - pos_mic) < self.min_src_mic_dist and attempts < max_attempts:
            pos_src = self._sample_position()
            attempts += 1
        
        # 生成 RIR
        pos_src_arr = pos_src.reshape(1, 3)
        pos_rcv_arr = pos_mic.reshape(1, 3)
        
        RIRs = gpuRIR.simulateRIR(
            room_sz=self.room_sz,
            beta=beta,
            pos_src=pos_src_arr,
            pos_rcv=pos_rcv_arr,
            nb_img=nb_img,
            Tmax=Tmax,
            fs=fs
        )
        
        return RIRs[0, 0, :].astype(np.float32)
    
    def _apply_reverb(self, x: np.ndarray, rir: np.ndarray) -> np.ndarray:
        """
        应用混响（频域卷积）
        
        Args:
            x: 输入信号
            rir: 房间脉冲响应
            
        Returns:
            混响后的信号
        """
        n = int(2 ** np.ceil(np.log2(len(x) + len(rir) - 1)))
        X = np.fft.rfft(x, n)
        H = np.fft.rfft(rir, n)
        y = np.fft.irfft(X * H, n)
        return y[:len(x)]
    
    def _add_noise(self, x: np.ndarray) -> np.ndarray:
        """
        添加白噪声
        
        Args:
            x: 输入信号
            
        Returns:
            加噪后的信号
        """
        # 生成白噪声
        noise = self.rng.standard_normal(len(x)).astype(np.float32)
        
        # 计算信号和噪声功率
        p_signal = np.mean(x**2) + 1e-12
        p_noise = np.mean(noise**2) + 1e-12
        
        # 根据 SNR 调整噪声幅度
        scale = np.sqrt(p_signal / (p_noise * (10 ** (self.snr_db / 10.0))))
        noise_scaled = noise * scale
        
        return x + noise_scaled
    
    def _normalize(self, x: np.ndarray, peak: float = 0.95) -> np.ndarray:
        """峰值归一化"""
        max_val = np.max(np.abs(x)) + 1e-12
        return (x / max_val) * peak
    
    def process(self, input_path: str, output_path: str) -> dict:
        """
        处理音频文件：添加混响和噪声
        
        Args:
            input_path: 输入音频文件路径
            output_path: 输出音频文件路径
            
        Returns:
            处理信息的字典
        """
        # 读取音频
        x, fs = sf.read(input_path, dtype="float32")
        
        # 转换为单声道
        if x.ndim > 1:
            x = x.mean(axis=1)
        
        # 生成 RIR
        rir = self._generate_rir(fs)
        
        # 添加混响
        x_reverb = self._apply_reverb(x, rir)
        
        # 添加噪声
        x_noisy = self._add_noise(x_reverb)
        
        # 归一化
        x_final = self._normalize(x_noisy)
        
        # 保存
        sf.write(output_path, x_final, fs)
        
        # 返回处理信息
        info = {
            'input_file': input_path,
            'output_file': output_path,
            'sample_rate': fs,
            'duration': len(x) / fs,
            'room_size': self.room_sz.tolist(),
            't60': self.t60,
            'snr_db': self.snr_db,
            'rir_length': len(rir),
            'seed': self.seed
        }
        
        return info


def process_audio(input_path: str,
                  output_path: str,
                  room_sz: Tuple[float, float, float] = (5.0, 4.0, 3.0),
                  t60: float = 0.5,
                  snr_db: float = 15.0,
                  seed: int = 42) -> dict:
    """
    便捷的音频处理函数
    
    Args:
        input_path: 输入音频路径
        output_path: 输出音频路径
        room_sz: 房间尺寸 (长, 宽, 高)
        t60: 混响时间 (秒)
        snr_db: 信噪比 (dB)
        seed: 随机种子
        
    Returns:
        处理信息字典
    """
    augmentor = AudioAugmentor(
        room_sz=room_sz,
        t60=t60,
        snr_db=snr_db,
        seed=seed
    )
    return augmentor.process(input_path, output_path)
