#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import argparse
from pathlib import Path
import time
from datetime import datetime

class GDScriptLineCounter:
    def __init__(self):
        self.exclude_dirs = {'.git', '.godot', 'addons', 'node_modules', '.import', '.mono'}
        self.exclude_files = set()
        self.stats = {
            'total_files': 0,
            'total_lines': 0,
            'code_lines': 0,
            'code_with_comment_lines': 0,
            'empty_lines': 0,
            'comment_lines': 0,
            'largest_file': {'path': '', 'lines': 0},
            'smallest_file': {'path': '', 'lines': float('inf')}
        }
        
    def should_exclude(self, path):
        """检查路径是否应该被排除"""
        path_parts = Path(path).parts
        
        # 检查是否在排除目录中
        for part in path_parts:
            if part in self.exclude_dirs:
                return True
        
        # 检查是否是被排除的文件
        if os.path.basename(path) in self.exclude_files:
            return True
            
        return False
    
    def analyze_line(self, line):
        """分析单行代码的类型"""
        line = line.rstrip('\n')
        stripped = line.strip()
        
        if not stripped:  # 空行
            return 'empty'
        elif stripped.startswith('#'):  # 注释行
            return 'comment'
        else:  # 代码行
            # 检查行尾注释
            if '#' in line:
                code_part = line.split('#')[0].strip()
                if code_part:  # 有代码的行尾注释
                    return 'code_with_comment'
            return 'code'
    
    def count_lines_in_file(self, file_path):
        """统计单个文件的代码行数"""
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
            
            # 初始化统计字典
            line_stats = {
                'total': len(lines),
                'code': 0,
                'code_with_comment': 0,
                'empty': 0,
                'comments': 0
            }
            
            for line in lines:
                line_type = self.analyze_line(line)
                # 根据返回的类型增加对应的计数
                if line_type == 'empty':
                    line_stats['empty'] += 1
                elif line_type == 'comment':
                    line_stats['comments'] += 1
                elif line_type == 'code':
                    line_stats['code'] += 1
                elif line_type == 'code_with_comment':
                    line_stats['code_with_comment'] += 1
            
            # 计算纯代码行
            line_stats['pure_code'] = line_stats['code'] + line_stats['code_with_comment']
            
            return line_stats
            
        except Exception as e:
            print(f"⚠️  读取文件 {file_path} 时出错: {str(e)}")
            return None
    
    def find_gdscript_files(self, start_dir):
        """递归查找所有 GDScript 文件"""
        gd_files = []
        start_path = Path(start_dir).resolve()
        
        print(f"🔍 扫描目录: {start_path}")
        print("正在搜索 .gd 文件...")
        
        for root, dirs, files in os.walk(start_path):
            # 修改 dirs 列表来排除目录
            dirs[:] = [d for d in dirs if d not in self.exclude_dirs]
            
            for file in files:
                if file.endswith('.gd'):
                    full_path = Path(root) / file
                    if not self.should_exclude(full_path):
                        gd_files.append(full_path)
        
        return gd_files
    
    def find_project_root(self, start_dir=None):
        """智能查找 Godot 项目根目录"""
        if start_dir is None:
            start_dir = os.path.dirname(os.path.abspath(__file__))
        
        current_dir = Path(start_dir).resolve()
        
        # 在当前目录及其父目录中查找 project.godot
        while current_dir != current_dir.parent:  # 直到根目录
            project_file = current_dir / 'project.godot'
            if project_file.exists():
                print(f"✅ 在 {current_dir} 找到 project.godot")
                return str(current_dir)
            
            # 如果没有找到，检查是否有 .gd 文件
            gd_files = list(current_dir.glob('**/*.gd'))
            if gd_files and len(gd_files) > 0:
                print(f"✅ 在 {current_dir} 找到 GDScript 文件，设为项目根目录")
                return str(current_dir)
            
            # 向上级目录查找
            current_dir = current_dir.parent
        
        # 如果都没找到，返回脚本所在目录
        print(f"⚠️  未找到明确的项目根目录，使用: {start_dir}")
        return start_dir
    
    def scan_project(self, project_dir=None):
        """扫描整个项目"""
        if project_dir is None:
            # 智能查找项目根目录
            project_dir = self.find_project_root()
        else:
            project_dir = os.path.abspath(project_dir)
        
        print("\n" + "=" * 70)
        print("🎮 GDScript 脚本行数统计工具")
        print("=" * 70)
        print(f"📂 项目目录: {project_dir}")
        
        if not os.path.exists(project_dir):
            print(f"❌ 目录不存在: {project_dir}")
            return False
        
        # 查找所有 .gd 文件
        gd_files = self.find_gdscript_files(project_dir)
        
        if not gd_files:
            print("❌ 未找到任何 .gd 文件！")
            print(f"请确保将脚本放在 Godot 项目目录下，当前目录: {project_dir}")
            
            # 显示当前目录的内容
            print("\n当前目录内容:")
            try:
                for item in os.listdir(project_dir)[:10]:  # 只显示前10个
                    print(f"  - {item}")
                if len(os.listdir(project_dir)) > 10:
                    print(f"  ... 还有 {len(os.listdir(project_dir)) - 10} 个文件/文件夹")
            except:
                pass
                
            return False
        
        print(f"✅ 找到 {len(gd_files)} 个 GDScript 文件")
        print("-" * 70)
        
        # 重置统计
        self.stats = {
            'total_files': 0,
            'total_lines': 0,
            'code_lines': 0,
            'code_with_comment_lines': 0,
            'empty_lines': 0,
            'comment_lines': 0,
            'largest_file': {'path': '', 'lines': 0},
            'smallest_file': {'path': '', 'lines': float('inf')},
            'file_details': []
        }
        
        # 统计每个文件
        for i, file_path in enumerate(gd_files, 1):
            try:
                relative_path = file_path.relative_to(project_dir)
            except ValueError:
                relative_path = file_path
            
            stats = self.count_lines_in_file(file_path)
            
            if stats:
                self.stats['total_files'] += 1
                self.stats['total_lines'] += stats['total']
                self.stats['code_lines'] += stats['code']
                self.stats['code_with_comment_lines'] += stats['code_with_comment']
                self.stats['empty_lines'] += stats['empty']
                self.stats['comment_lines'] += stats['comments']
                
                # 更新最大/最小文件
                if stats['total'] > self.stats['largest_file']['lines']:
                    self.stats['largest_file'] = {'path': str(relative_path), 'lines': stats['total']}
                if stats['total'] < self.stats['smallest_file']['lines']:
                    self.stats['smallest_file'] = {'path': str(relative_path), 'lines': stats['total']}
                
                # 保存文件详情
                self.stats['file_details'].append({
                    'path': str(relative_path),
                    'stats': stats
                })
                
                # 显示进度
                if i % 10 == 0 or i == len(gd_files):
                    print(f"📊 已处理 {i}/{len(gd_files)} 个文件...")
        
        return True
    
    def display_summary(self):
        """显示统计摘要"""
        print("\n" + "=" * 70)
        print("📈 统计摘要")
        print("=" * 70)
        
        total_files = self.stats['total_files']
        total_lines = self.stats['total_lines']
        pure_code_lines = self.stats['code_lines'] + self.stats['code_with_comment_lines']
        
        if total_lines == 0:
            print("没有可统计的数据")
            return
        
        print(f"📁 文件总数: {total_files}")
        print(f"📄 总行数: {total_lines}")
        print(f"👨‍💻 纯代码行数: {pure_code_lines} ({pure_code_lines/total_lines*100:.1f}%)")
        print(f"💬 带注释的代码行: {self.stats['code_with_comment_lines']}")
        print(f"📝 注释行数: {self.stats['comment_lines']} ({self.stats['comment_lines']/total_lines*100:.1f}%)")
        print(f"⬜ 空行数: {self.stats['empty_lines']} ({self.stats['empty_lines']/total_lines*100:.1f}%)")
        print(f"📏 代码密度: {pure_code_lines/max(total_lines, 1)*100:.1f}%")
        
        if self.stats['largest_file']['lines'] > 0:
            print(f"📈 最大文件: {self.stats['largest_file']['path']} ({self.stats['largest_file']['lines']} 行)")
        if self.stats['smallest_file']['lines'] < float('inf'):
            print(f"📉 最小文件: {self.stats['smallest_file']['path']} ({self.stats['smallest_file']['lines']} 行)")
        
        # 平均统计
        avg_lines = total_lines / total_files if total_files > 0 else 0
        print(f"📊 平均每个文件: {avg_lines:.1f} 行")
        
        print("-" * 70)
        
        # 显示文件类型分布
        if total_files > 0:
            print("📋 文件大小分布:")
            size_groups = {'tiny': 0, 'small': 0, 'medium': 0, 'large': 0, 'huge': 0}
            for file_info in self.stats['file_details']:
                lines = file_info['stats']['total']
                if lines <= 10:
                    size_groups['tiny'] += 1
                elif lines <= 50:
                    size_groups['small'] += 1
                elif lines <= 200:
                    size_groups['medium'] += 1
                elif lines <= 500:
                    size_groups['large'] += 1
                else:
                    size_groups['huge'] += 1
            
            print(f"  微型文件(≤10行): {size_groups['tiny']} ({size_groups['tiny']/total_files*100:.1f}%)")
            print(f"  小型文件(≤50行): {size_groups['small']} ({size_groups['small']/total_files*100:.1f}%)")
            print(f"  中型文件(≤200行): {size_groups['medium']} ({size_groups['medium']/total_files*100:.1f}%)")
            print(f"  大型文件(≤500行): {size_groups['large']} ({size_groups['large']/total_files*100:.1f}%)")
            print(f"  巨型文件(>500行): {size_groups['huge']} ({size_groups['huge']/total_files*100:.1f}%)")
        
        print("=" * 70)
    
    def save_report(self, project_dir):
        """保存详细报告到文件"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            report_file = os.path.join(project_dir, f'gdscript_stats_{timestamp}.txt')
            
            with open(report_file, 'w', encoding='utf-8') as f:
                f.write("GDScript 脚本统计报告\n")
                f.write("=" * 60 + "\n")
                f.write(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"项目目录: {project_dir}\n")
                f.write("=" * 60 + "\n\n")
                
                f.write("汇总统计:\n")
                f.write("-" * 60 + "\n")
                f.write(f"文件总数: {self.stats['total_files']}\n")
                f.write(f"总行数: {self.stats['total_lines']}\n")
                f.write(f"纯代码行数: {self.stats['code_lines'] + self.stats['code_with_comment_lines']}\n")
                f.write(f"注释行数: {self.stats['comment_lines']}\n")
                f.write(f"带注释的代码行: {self.stats['code_with_comment_lines']}\n")
                f.write(f"空行数: {self.stats['empty_lines']}\n\n")
                
                f.write("最大文件:\n")
                f.write(f"  {self.stats['largest_file']['path']} - {self.stats['largest_file']['lines']} 行\n\n")
                
                f.write("最小文件:\n")
                f.write(f"  {self.stats['smallest_file']['path']} - {self.stats['smallest_file']['lines']} 行\n\n")
                
                f.write("文件大小分布:\n")
                size_groups = {'tiny': 0, 'small': 0, 'medium': 0, 'large': 0, 'huge': 0}
                for file_info in self.stats['file_details']:
                    lines = file_info['stats']['total']
                    if lines <= 10:
                        size_groups['tiny'] += 1
                    elif lines <= 50:
                        size_groups['small'] += 1
                    elif lines <= 200:
                        size_groups['medium'] += 1
                    elif lines <= 500:
                        size_groups['large'] += 1
                    else:
                        size_groups['huge'] += 1
                
                f.write(f"  微型文件(≤10行): {size_groups['tiny']}\n")
                f.write(f"  小型文件(≤50行): {size_groups['small']}\n")
                f.write(f"  中型文件(≤200行): {size_groups['medium']}\n")
                f.write(f"  大型文件(≤500行): {size_groups['large']}\n")
                f.write(f"  巨型文件(>500行): {size_groups['huge']}\n\n")
                
                f.write("详细文件列表:\n")
                f.write("-" * 60 + "\n")
                
                # 按行数排序
                sorted_files = sorted(self.stats['file_details'], 
                                    key=lambda x: x['stats']['total'], 
                                    reverse=True)
                
                for file_info in sorted_files:
                    stats = file_info['stats']
                    pure_code = stats['code'] + stats['code_with_comment']
                    f.write(f"{file_info['path']}:\n")
                    f.write(f"  总行数: {stats['total']:5d} | ")
                    f.write(f"代码: {pure_code:5d} | ")
                    f.write(f"空行: {stats['empty']:4d} | ")
                    f.write(f"注释: {stats['comments']:4d}\n")
            
            print(f"✅ 详细报告已保存到: {report_file}")
            return report_file
            
        except Exception as e:
            print(f"❌ 保存报告时出错: {e}")
            return None
    
    def export_csv(self, project_dir):
        """导出为 CSV 文件"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            csv_file = os.path.join(project_dir, f'gdscript_stats_{timestamp}.csv')
            
            with open(csv_file, 'w', encoding='utf-8') as f:
                f.write("文件路径,总行数,纯代码行,带注释代码行,注释行,空行\n")
                
                for file_info in self.stats['file_details']:
                    stats = file_info['stats']
                    pure_code = stats['code'] + stats['code_with_comment']
                    f.write(f'"{file_info["path"]}",{stats["total"]},{stats["code"]},'
                           f'{stats["code_with_comment"]},{stats["comments"]},{stats["empty"]}\n')
            
            print(f"✅ CSV 文件已导出: {csv_file}")
            return csv_file
            
        except Exception as e:
            print(f"❌ 导出 CSV 时出错: {e}")
            return None

def main():
    """主函数"""
    print("正在启动 GDScript 行数统计工具...")
    
    # 自动检测最佳的项目目录
    script_dir = os.path.dirname(os.path.abspath(__file__))
    print(f"📜 脚本位置: {script_dir}")
    
    parser = argparse.ArgumentParser(description='GDScript 脚本行数统计工具')
    parser.add_argument('-d', '--dir', help='指定要扫描的目录（默认为脚本所在目录）')
    parser.add_argument('-e', '--exclude', nargs='+', help='要排除的目录（用空格分隔）')
    parser.add_argument('--csv', action='store_true', help='导出 CSV 文件')
    parser.add_argument('--no-report', action='store_true', help='不生成文本报告')
    parser.add_argument('--auto', action='store_true', help='自动模式，不询问直接扫描')
    
    args = parser.parse_args()
    
    # 创建计数器实例
    counter = GDScriptLineCounter()
    
    # 设置排除目录
    if args.exclude:
        counter.exclude_dirs.update(args.exclude)
    
    # 确定扫描目录
    if args.dir:
        scan_dir = os.path.abspath(args.dir)
    else:
        # 使用脚本所在目录
        scan_dir = script_dir
    
    print(f"📂 扫描目录: {scan_dir}")
    
    # 检查目录是否存在
    if not os.path.exists(scan_dir):
        print(f"❌ 目录不存在: {scan_dir}")
        if os.name == 'nt':
            input("\n按 Enter 键退出...")
        sys.exit(1)
    
    # 执行扫描
    start_time = time.time()
    
    if not counter.scan_project(scan_dir):
        if os.name == 'nt':
            input("\n按 Enter 键退出...")
        sys.exit(1)
    
    # 显示统计结果
    counter.display_summary()
    
    # 保存报告
    if not args.no_report:
        counter.save_report(scan_dir)
    
    # 导出 CSV
    if args.csv:
        counter.export_csv(scan_dir)
    
    # 显示耗时
    elapsed_time = time.time() - start_time
    print(f"⏱️  耗时: {elapsed_time:.2f} 秒")
    print("=" * 70)
    
    # 保持窗口打开（仅限 Windows）
    if os.name == 'nt':
        input("\n按 Enter 键退出...")

if __name__ == "__main__":
    main()