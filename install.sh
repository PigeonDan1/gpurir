#!/bin/bash

# gpuRIR Audio Augmentation Tool - 一键安装脚本
# 适用于 Linux 系统

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

print_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_step() {
    echo -e "${BLUE}[STEP]${NC} $1"
}

# 检查 conda
check_conda() {
    print_step "1. 检查 Conda 安装"
    if ! command -v conda &> /dev/null; then
        print_error "未检测到 Conda"
        print_info "请先安装 Miniconda: https://docs.conda.io/en/latest/miniconda.html"
        exit 1
    fi
    print_info "Conda 已安装: $(conda --version)"
}

# 查找 CUDA
setup_cuda() {
    print_step "2. 配置 CUDA 环境"
    
    # 常见 CUDA 路径
    CUDA_PATHS=(
        "/usr/local/cuda"
        "/usr/local/cuda-11.4"
        "/usr/local/cuda-11.8"
        "/usr/local/cuda-12.0"
        "$HOME/cuda"
    )
    
    for path in "${CUDA_PATHS[@]}"; do
        if [ -f "$path/bin/nvcc" ]; then
            export CUDA_HOME="$path"
            break
        fi
    done
    
    # 使用环境变量
    if [ -n "$CUDA_HOME" ] && [ -f "$CUDA_HOME/bin/nvcc" ]; then
        export PATH="$CUDA_HOME/bin:$PATH"
        export LD_LIBRARY_PATH="$CUDA_HOME/lib64:$LD_LIBRARY_PATH"
        export CUDACXX="$CUDA_HOME/bin/nvcc"
        print_info "CUDA 配置成功: $CUDA_HOME"
        nvcc --version | grep release
    else
        print_warn "未找到系统 CUDA"
        print_info "尝试通过 Conda 安装 CUDA 工具包..."
        conda install -c nvidia cuda-toolkit -y || {
            print_error "CUDA 安装失败，请手动安装"
            exit 1
        }
    fi
}

# 创建环境
create_environment() {
    print_step "3. 创建 Conda 环境"
    
    ENV_NAME="gpurir"
    
    # 检查环境是否已存在
    if conda env list | grep -q "^${ENV_NAME} "; then
        print_warn "环境 ${ENV_NAME} 已存在"
        read -p "是否删除并重新创建? [y/N] " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            conda env remove -n ${ENV_NAME} -y
        else
            print_info "使用现有环境"
            source $(conda info --base)/etc/profile.d/conda.sh
            conda activate ${ENV_NAME}
            return 0
        fi
    fi
    
    # 创建新环境
    conda create -n ${ENV_NAME} python=3.8 -y
    source $(conda info --base)/etc/profile.d/conda.sh
    conda activate ${ENV_NAME}
    
    print_info "环境 ${ENV_NAME} 创建并激活成功"
}

# 安装依赖
install_dependencies() {
    print_step "4. 安装 Python 依赖"
    
    pip install --upgrade pip
    pip install numpy scipy soundfile tqdm
    
    print_info "基础依赖安装完成"
}

# 安装 gpuRIR
install_gpurir() {
    print_step "5. 安装 gpuRIR"
    
    pip install https://github.com/DavidDiazGuerra/gpuRIR/zipball/master || {
        print_error "gpuRIR 安装失败"
        exit 1
    }
    
    print_info "gpuRIR 安装成功"
}

# 验证安装
verify_installation() {
    print_step "6. 验证安装"
    
    python -c "
import gpuRIR
import numpy as np
from augmentor import AudioAugmentor
print('✓ 所有依赖导入成功')
" || {
        print_error "验证失败"
        exit 1
    }
    
    print_info "安装验证通过"
}

# 创建激活脚本
create_activation_script() {
    print_step "7. 创建环境激活脚本"
    
    cat > activate_gpurir.sh << 'EOF'
#!/bin/bash
# gpuRIR 环境快速激活脚本

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

echo "激活 gpuRIR 环境..."
source $(conda info --base)/etc/profile.d/conda.sh
conda activate gpurir

# 设置 CUDA
if [ -f "/usr/local/cuda/bin/nvcc" ]; then
    export CUDA_HOME="/usr/local/cuda"
    export PATH="$CUDA_HOME/bin:$PATH"
    export LD_LIBRARY_PATH="$CUDA_HOME/lib64:$LD_LIBRARY_PATH"
    export CUDACXX="$CUDA_HOME/bin/nvcc"
fi

echo "✓ 环境已激活"
echo "Python: $(python --version)"
echo "CUDA: $(nvcc --version 2>/dev/null | grep release || echo 'Not found')"
echo ""
echo "快速开始:"
echo "  python scripts/add_reverb.py -i input.wav -o output.wav"
echo ""
echo "查看帮助:"
echo "  python scripts/add_reverb.py --help"
EOF
    
    chmod +x activate_gpurir.sh
    print_info "激活脚本已创建: activate_gpurir.sh"
}

# 显示完成信息
show_completion() {
    echo ""
    echo "=========================================="
    echo "    安装完成！"
    echo "=========================================="
    echo ""
    echo "使用方法:"
    echo "  1. 激活环境: source activate_gpurir.sh"
    echo "  2. 处理音频: python scripts/add_reverb.py -i input.wav -o output.wav"
    echo "  3. 批量处理: python scripts/batch_process.py -i input_dir -o output_dir"
    echo ""
    echo "查看帮助:"
    echo "  python scripts/add_reverb.py --help"
    echo "  python scripts/batch_process.py --help"
    echo ""
    echo "项目结构:"
    echo "  scripts/add_reverb.py    - 单文件处理"
    echo "  scripts/batch_process.py - 批量处理"
    echo "  examples/demo.py         - 使用示例"
    echo "  src/                     - 核心代码"
    echo ""
    echo "=========================================="
}

# 主函数
main() {
    echo "=========================================="
    echo "  gpuRIR Audio Augmentation Tool"
    echo "  一键安装脚本"
    echo "=========================================="
    echo ""
    
    cd "$(dirname "$0")"
    
    check_conda
    setup_cuda
    create_environment
    install_dependencies
    install_gpurir
    verify_installation
    create_activation_script
    show_completion
}

# 运行
main "$@"
