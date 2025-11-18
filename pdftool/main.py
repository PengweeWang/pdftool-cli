#!/usr/bin/env python3
import argparse
import os
from PyPDF2 import PdfReader, PdfWriter
from PyPDF2.errors import PdfReadError
from PIL import Image  # 用于处理图片
from PIL import UnidentifiedImageError  # 处理无效图片的异常
import subprocess 

def merge_pdfs(input_files, output_file):
    """合并多个PDF文件"""
    pdf_writer = PdfWriter()
    
    for file in input_files:
        try:
            pdf_reader = PdfReader(file)
            for page in pdf_reader.pages:
                pdf_writer.add_page(page)
            print(f"已添加文件: {file}")
        except PdfReadError:
            print(f"错误: 无法读取文件 {file}，可能不是有效的PDF文件")
        except Exception as e:
            print(f"处理文件 {file} 时出错: {str(e)}")
    
    try:
        with open(output_file, 'wb') as out:
            pdf_writer.write(out)
        print(f"PDF合并完成，输出文件: {output_file}")
    except Exception as e:
        print(f"写入输出文件时出错: {str(e)}")


def split_pdf(input_file, output_dir, pages_per_file=1):
    """拆分PDF文件"""
    try:
        pdf_reader = PdfReader(input_file)
        total_pages = len(pdf_reader.pages)
        
        os.makedirs(output_dir, exist_ok=True)
        base_name = os.path.splitext(os.path.basename(input_file))[0]
        num_files = (total_pages + pages_per_file - 1) // pages_per_file
        
        for i in range(num_files):
            start_page = i * pages_per_file
            end_page = min(start_page + pages_per_file, total_pages)
            
            pdf_writer = PdfWriter()
            for page_num in range(start_page, end_page):
                pdf_writer.add_page(pdf_reader.pages[page_num])
            
            output_file = os.path.join(output_dir, f"{base_name}_part_{i+1}.pdf")
            with open(output_file, 'wb') as out:
                pdf_writer.write(out)
            
            print(f"已生成: {output_file} (页面 {start_page+1}-{end_page})")
        
        print(f"PDF拆分完成，共生成 {num_files} 个文件")
    
    except PdfReadError:
        print(f"错误: 无法读取文件 {input_file}，可能不是有效的PDF文件")
    except Exception as e:
        print(f"拆分PDF时出错: {str(e)}")


def extract_pages(input_file, output_file, pages):
    """从PDF中提取特定页面"""
    try:
        pdf_reader = PdfReader(input_file)
        total_pages = len(pdf_reader.pages)
        
        valid_pages = []
        for page in pages:
            if 1 <= page <= total_pages:
                valid_pages.append(page - 1)  # 转换为0-based索引
            else:
                print(f"警告: 无效的页面编号 {page}，已忽略")
        
        if not valid_pages:
            print("错误: 没有有效的页面可提取")
            return
        
        pdf_writer = PdfWriter()
        for page_num in valid_pages:
            pdf_writer.add_page(pdf_reader.pages[page_num])
        
        with open(output_file, 'wb') as out:
            pdf_writer.write(out)
        
        print(f"已提取页面 {[p+1 for p in valid_pages]} 到 {output_file}")
    
    except PdfReadError:
        print(f"错误: 无法读取文件 {input_file}，可能不是有效的PDF文件")
    except Exception as e:
        print(f"提取页面时出错: {str(e)}")


def convert_images_to_pdf(input_images, output_file):
    """
    将多张图片转换为PDF文件（每张图片对应一页）
    :param input_images: 输入图片文件列表（支持JPG、PNG、BMP等格式）
    :param output_file: 输出PDF文件路径
    """
    if not input_images:
        print("错误: 未提供图片文件")
        return
    
    # 确保输出目录存在
    output_dir = os.path.dirname(output_file)
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir, exist_ok=True)
    
    images = []
    try:
        for img_path in input_images:
            if not os.path.exists(img_path):
                print(f"警告: 图片文件不存在 {img_path}，已跳过")
                continue
            
            try:
                # 打开图片并转换为RGB模式（避免RGBA等模式保存PDF出错）
                with Image.open(img_path) as img:
                    if img.mode in ('RGBA', 'LA') or (img.mode == 'P' and 'transparency' in img.info):
                        # 处理透明图片：添加白色背景
                        background = Image.new(img.mode[:-1], img.size, (255, 255, 255))
                        background.paste(img, img.split()[-1])
                        img = background.convert('RGB')
                    else:
                        img = img.convert('RGB')
                    images.append(img)
                    print(f"已加载图片: {img_path}")
            except UnidentifiedImageError:
                print(f"警告: {img_path} 不是有效的图片文件，已跳过")
            except Exception as e:
                print(f"处理图片 {img_path} 时出错: {str(e)}，已跳过")
        
        if not images:
            print("错误: 没有有效的图片可转换为PDF")
            return
        
        # 保存为PDF（第一张图片作为基础，后续图片追加）
        images[0].save(
            output_file,
            "PDF",
            resolution=100.0,
            save_all=True,
            append_images=images[1:]
        )
        print(f"图片转PDF完成，输出文件: {output_file}")
    
    except Exception as e:
        print(f"转换图片为PDF时出错: {str(e)}")

def convert_vector_to_pdf(input_files, output_file):
    """
    将矢量图（SVG、EPS等）转换为PDF，保持矢量特性（依赖inkscape）
    :param input_files: 输入矢量图文件列表
    :param output_file: 输出PDF文件路径
    """
    if not input_files:
        print("错误: 未提供矢量图文件")
        return

    # 检查inkscape是否安装
    try:
        subprocess.run(
            ["inkscape", "--version"],
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("错误: 未找到inkscape，请先安装并确保其在系统PATH中")
        return

    # 确保输出目录存在
    output_dir = os.path.dirname(output_file)
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir, exist_ok=True)

    # 临时PDF列表（每个矢量图转换为单独的临时PDF）
    temp_pdfs = []
    try:
        for idx, vec_path in enumerate(input_files):
            if not os.path.exists(vec_path):
                print(f"警告: 文件不存在 {vec_path}，已跳过")
                continue

            # 生成临时PDF路径
            temp_pdf = f"temp_{idx}_{os.path.basename(vec_path)}.pdf"
            temp_pdfs.append(temp_pdf)

            # 调用inkscape转换：矢量图 -> 单页PDF（保持矢量）
            cmd = [
                "inkscape",
                vec_path,
                "--export-type=pdf",
                f"--export-filename={temp_pdf}"
            ]
            result = subprocess.run(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )

            if result.returncode != 0:
                print(f"警告: 转换 {vec_path} 失败，错误：{result.stderr}，已跳过")
                temp_pdfs.remove(temp_pdf)
            else:
                print(f"已转换矢量图: {vec_path} -> {temp_pdf}")

        if not temp_pdfs:
            print("错误: 没有有效的矢量图可转换为PDF")
            return

        # 合并所有临时PDF为最终输出
        merge_pdfs(temp_pdfs, output_file)

    finally:
        # 清理临时文件
        for temp in temp_pdfs:
            if os.path.exists(temp):
                os.remove(temp)
        print("临时文件已清理")

def main():
    parser = argparse.ArgumentParser(description='PDF处理工具 - 支持合并、拆分、提取页面、图片转PDF、矢量图转PDF')
    subparsers = parser.add_subparsers(dest='command', help='可用命令')
    
    # 合并命令
    merge_parser = subparsers.add_parser('merge', help='合并多个PDF文件')
    merge_parser.add_argument('input_files', nargs='+', help='要合并的PDF文件列表')
    merge_parser.add_argument('-o', '--output', required=True, help='输出PDF文件路径')
    
    # 拆分命令
    split_parser = subparsers.add_parser('split', help='拆分PDF文件')
    split_parser.add_argument('input_file', help='要拆分的PDF文件')
    split_parser.add_argument('-o', '--output-dir', required=True, help='输出目录')
    split_parser.add_argument('-p', '--pages-per-file', type=int, default=1, 
                             help='每个输出文件包含的页数，默认1页')
    
    # 提取命令
    extract_parser = subparsers.add_parser('extract', help='从PDF中提取特定页面')
    extract_parser.add_argument('input_file', help='要提取页面的PDF文件')
    extract_parser.add_argument('-o', '--output', required=True, help='输出PDF文件路径')
    extract_parser.add_argument('-p', '--pages', nargs='+', type=int, required=True, 
                               help='要提取的页面编号（空格分隔，如: 1 3 5）')
    
    # 新增：图片转PDF命令
    img2pdf_parser = subparsers.add_parser('img2pdf', help='将多张图片转换为PDF文件（每张图片一页）')
    img2pdf_parser.add_argument('input_images', nargs='+', help='要转换的图片文件列表（支持JPG、PNG等）')
    img2pdf_parser.add_argument('-o', '--output', required=True, help='输出PDF文件路径')
    
    vector_parser = subparsers.add_parser('vec2pdf', help='将矢量图（SVG、EPS等）转换为PDF（保持矢量特性，依赖inkscape）')
    vector_parser.add_argument('input_files', nargs='+', help='要转换的矢量图文件列表（支持SVG、EPS等）')
    vector_parser.add_argument('-o', '--output', required=True, help='输出PDF文件路径')
    
    args = parser.parse_args()
    
    if args.command == 'merge':
        merge_pdfs(args.input_files, args.output)
    elif args.command == 'split':
        if args.pages_per_file < 1:
            print("错误: 每页文件包含的页数必须大于0")
            return
        split_pdf(args.input_file, args.output_dir, args.pages_per_file)
    elif args.command == 'extract':
        extract_pages(args.input_file, args.output, args.pages)
    elif args.command == 'img2pdf':
        convert_images_to_pdf(args.input_images, args.output)
    elif args.command == 'vec2pdf':
        convert_vector_to_pdf(args.input_files, args.output)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()