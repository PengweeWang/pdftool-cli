from setuptools import setup, find_packages

setup(
    # 包元数据
    name="pdftool-cli",
    version="0.1.0",
    author="PonyWee",
    description="A command-line tool for PDF processing (merge, split, extract, image2pdf, vector2pdf)",

    packages=find_packages(), 

    # Python版本要求
    python_requires=">=3.7",

    # 依赖库
    install_requires=[
        "PyPDF2>=3.0.0",
        "Pillow>=9.0.0",
    ],

    # 命令行入口（安装后可直接用pdftool命令）
    entry_points={
        "console_scripts": [
            "pdftool = pdftool.main:main",  # 命令=模块.函数
        ],
    },
)