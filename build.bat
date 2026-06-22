@echo off
chcp 65001 >nul
echo ========================================
echo  数字人问答系统 - 打包脚本
echo ========================================
echo.
echo [1/2] 安装依赖...
pip install -r requirements.txt -q
echo.
echo [2/2] 开始打包...
python build_exe.py
echo.
echo 打包完成! 输出目录: dist\
pause
