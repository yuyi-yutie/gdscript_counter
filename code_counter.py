#!/usr/bin/env python3
"""
游戏开发代码行数统计工具
支持：C++, C#, GDScript, TypeScript, Lua, Python, Java, Rust, Go等
"""

import os
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from datetime import datetime
import json
from pathlib import Path

class CodeCounterGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("游戏开发代码行数统计工具")
        self.root.geometry("500x600")
        
        # 语言配置文件
        self.language_config = self.load_language_config()
        
        # 当前选择的文件路径
        self.current_file = None
        
        self.setup_ui()
        
    def load_language_config(self):
        """加载语言配置文件"""
        return {
            "C++": {
                "extensions": [".cpp", ".cxx", ".cc", ".c", ".h", ".hpp", ".hxx", ".inl"],
                "comment_patterns": {
                    "single_line": ["//"],
                    "multi_line_start": ["/*"],
                    "multi_line_end": ["*/"]
                }
            },
            "C#": {
                "extensions": [".cs"],
                "comment_patterns": {
                    "single_line": ["//"],
                    "multi_line_start": ["/*"],
                    "multi_line_end": ["*/"],
                    "xml_doc": ["///"]
                }
            },
            "GDScript": {
                "extensions": [".gd"],
                "comment_patterns": {
                    "single_line": ["#"],
                    "multi_line_start": ['"""'],
                    "multi_line_end": ['"""']
                }
            },
            "TypeScript": {
                "extensions": [".ts", ".tsx"],
                "comment_patterns": {
                    "single_line": ["//"],
                    "multi_line_start": ["/*"],
                    "multi_line_end": ["*/"]
                }
            },
            "JavaScript": {
                "extensions": [".js", ".jsx"],
                "comment_patterns": {
                    "single_line": ["//"],
                    "multi_line_start": ["/*"],
                    "multi_line_end": ["*/"]
                }
            },
            "Python": {
                "extensions": [".py"],
                "comment_patterns": {
                    "single_line": ["#"],
                    "multi_line_start": ['"""', "'''"],
                    "multi_line_end": ['"""', "'''"]
                }
            },
            "Lua": {
                "extensions": [".lua"],
                "comment_patterns": {
                    "single_line": ["--"],
                    "multi_line_start": ["--[["],
                    "multi_line_end": ["]]"]
                }
            },
            "GLSL": {
                "extensions": [".glsl", ".frag", ".vert", ".tesc", ".tese", ".geom", ".comp"],
                "comment_patterns": {
                    "single_line": ["//"],
                    "multi_line_start": ["/*"],
                    "multi_line_end": ["*/"]
                }
            },
            "HLSL": {
                "extensions": [".hlsl", ".fx"],
                "comment_patterns": {
                    "single_line": ["//"],
                    "multi_line_start": ["/*"],
                    "multi_line_end": ["*/"]
                }
            },
            "Java": {
                "extensions": [".java"],
                "comment_patterns": {
                    "single_line": ["//"],
                    "multi_line_start": ["/*"],
                    "multi_line_end": ["*/"]
                }
            },
            "Rust": {
                "extensions": [".rs"],
                "comment_patterns": {
                    "single_line": ["//"],
                    "multi_line_start": ["/*"],
                    "multi_line_end": ["*/"]
                }
            },
            "Go": {
                "extensions": [".go"],
                "comment_patterns": {
                    "single_line": ["//"],
                    "multi_line_start": ["/*"],
                    "multi_line_end": ["*/"]
                }
            }
        }
    
    def setup_ui(self):
        """设置用户界面"""
        # 顶部标题
        title_label = tk.Label(
            self.root, 
            text="游戏开发代码行数统计工具",
            font=("Arial", 16, "bold"),
            pady=20
        )
        title_label.pack()
        
        # 文件选择区域
        file_frame = tk.Frame(self.root, pady=10)
        file_frame.pack(fill=tk.X, padx=20)
        
        tk.Label(file_frame, text="选择的文件:").pack(anchor=tk.W)
        
        self.file_label = tk.Label(
            file_frame, 
            text="未选择文件",
            relief=tk.SUNKEN,
            bg="white",
            anchor=tk.W,
            height=2
        )
        self.file_label.pack(fill=tk.X, pady=5)
        
        select_file_btn = tk.Button(
            file_frame,
            text="选择脚本文件",
            command=self.select_file,
            bg="#4CAF50",
            fg="white"
        )
        select_file_btn.pack(pady=5)
        
        # 项目目录区域
        project_frame = tk.Frame(self.root, pady=10)
        project_frame.pack(fill=tk.X, padx=20)
        
        tk.Label(project_frame, text="项目根目录:").pack(anchor=tk.W)
        
        self.project_entry = tk.Entry(project_frame)
        self.project_entry.pack(fill=tk.X, pady=5)
        
        browse_project_btn = tk.Button(
            project_frame,
            text="浏览目录",
            command=self.browse_project,
            bg="#2196F3",
            fg="white"
        )
        browse_project_btn.pack(pady=5)
        
        # 语言选择区域
        language_frame = tk.Frame(self.root, pady=10)
        language_frame.pack(fill=tk.X, padx=20)
        
        tk.Label(language_frame, text="选择要统计的语言:").pack(anchor=tk.W)
        
        # 语言选择下拉框
        self.language_var = tk.StringVar(value="C++")
        language_combo = ttk.Combobox(
            language_frame,
            textvariable=self.language_var,
            values=list(self.language_config.keys()),
            state="readonly"
        )
        language_combo.pack(fill=tk.X, pady=5)
        
        # 统计按钮
        count_frame = tk.Frame(self.root, pady=20)
        count_frame.pack()
        
        count_btn = tk.Button(
            count_frame,
            text="开始统计",
            command=self.start_counting,
            bg="#FF9800",
            fg="white",
            font=("Arial", 12, "bold"),
            width=15,
            height=2
        )
        count_btn.pack()
        
        # 底部信息
        info_label = tk.Label(
            self.root,
            text="支持语言: C++, C#, GDScript, TypeScript, JavaScript, Python, Lua, GLSL, HLSL, Java, Rust, Go",
            font=("Arial", 8),
            fg="gray"
        )
        info_label.pack(side=tk.BOTTOM, pady=10)
    
    def select_file(self):
        """选择脚本文件"""
        file_path = filedialog.askopenfilename(
            title="选择脚本文件",
            filetypes=[
                ("所有脚本文件", "*.cpp *.c *.h *.cs *.gd *.ts *.js *.py *.lua *.glsl *.hlsl *.java *.rs *.go"),
                ("C++文件", "*.cpp *.c *.h *.hpp"),
                ("C#文件", "*.cs"),
                ("GDScript文件", "*.gd"),
                ("TypeScript文件", "*.ts *.tsx"),
                ("所有文件", "*.*")
            ]
        )
        
        if file_path:
            self.current_file = file_path
            self.file_label.config(text=file_path)
            
            # 尝试自动填充项目目录
            if not self.project_entry.get():
                parent_dir = os.path.dirname(os.path.dirname(file_path))
                self.project_entry.insert(0, parent_dir)
            
            # 尝试根据文件扩展名自动选择语言
            ext = os.path.splitext(file_path)[1].lower()
            for lang, config in self.language_config.items():
                if ext in config["extensions"]:
                    self.language_var.set(lang)
                    break
    
    def browse_project(self):
        """浏览项目目录"""
        directory = filedialog.askdirectory(title="选择项目根目录")
        if directory:
            self.project_entry.delete(0, tk.END)
            self.project_entry.insert(0, directory)
    
    def start_counting(self):
        """开始统计"""
        if not self.project_entry.get():
            messagebox.showerror("错误", "请选择项目根目录")
            return
        
        if not os.path.exists(self.project_entry.get()):
            messagebox.showerror("错误", "项目目录不存在")
            return
        
        selected_language = self.language_var.get()
        
        # 开始统计
        try:
            results = self.count_code_lines(
                self.project_entry.get(),
                selected_language
            )
            
            self.show_results(results, selected_language)
            
        except Exception as e:
            messagebox.showerror("统计错误", f"发生错误: {str(e)}")
    
    def count_code_lines(self, project_path, language):
        """统计指定语言在项目中的代码行数"""
        config = self.language_config[language]
        extensions = config["extensions"]
        comment_patterns = config["comment_patterns"]
        
        total_files = 0
        total_lines = 0
        total_code_lines = 0
        total_comment_lines = 0
        total_blank_lines = 0
        
        # 遍历项目目录
        for root_dir, _, files in os.walk(project_path):
            for file in files:
                file_ext = os.path.splitext(file)[1].lower()
                
                if file_ext in extensions:
                    file_path = os.path.join(root_dir, file)
                    
                    try:
                        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                            file_stats = self.analyze_file(
                                f.readlines(), 
                                comment_patterns
                            )
                            
                            total_files += 1
                            total_lines += file_stats['total_lines']
                            total_code_lines += file_stats['code_lines']
                            total_comment_lines += file_stats['comment_lines']
                            total_blank_lines += file_stats['blank_lines']
                            
                    except Exception as e:
                        print(f"无法读取文件 {file_path}: {e}")
        
        return {
            'language': language,
            'total_files': total_files,
            'total_lines': total_lines,
            'code_lines': total_code_lines,
            'comment_lines': total_comment_lines,
            'blank_lines': total_blank_lines,
            'comment_ratio': total_comment_lines / total_code_lines * 100 if total_code_lines > 0 else 0
        }
    
    def analyze_file(self, lines, comment_patterns):
        """分析单个文件的代码行数"""
        total_lines = len(lines)
        code_lines = 0
        comment_lines = 0
        blank_lines = 0
        
        in_multiline_comment = False
        
        for line in lines:
            stripped = line.strip()
            
            # 检查是否为空行
            if not stripped:
                blank_lines += 1
                continue
            
            # 处理多行注释
            if in_multiline_comment:
                comment_lines += 1
                # 检查多行注释是否结束
                for end_pattern in comment_patterns.get('multi_line_end', []):
                    if end_pattern in stripped:
                        in_multiline_comment = False
                        # 如果注释结束符在同一行有其他内容，可能是代码
                        if stripped.split(end_pattern)[-1].strip():
                            code_lines += 1
                continue
            
            # 检查是否是多行注释开始
            is_multiline_start = False
            for start_pattern in comment_patterns.get('multi_line_start', []):
                if stripped.startswith(start_pattern):
                    is_multiline_start = True
                    break
            
            if is_multiline_start:
                comment_lines += 1
                # 检查是否在同一行结束
                end_found = False
                for end_pattern in comment_patterns.get('multi_line_end', []):
                    if end_pattern in stripped and stripped.index(end_pattern) > 0:
                        end_found = True
                        # 如果注释结束符后有内容，可能是代码
                        if stripped.split(end_pattern)[-1].strip():
                            code_lines += 1
                        break
                
                if not end_found:
                    in_multiline_comment = True
                continue
            
            # 检查是否是单行注释
            is_comment = False
            for comment_pattern in comment_patterns.get('single_line', []):
                if stripped.startswith(comment_pattern):
                    comment_lines += 1
                    is_comment = True
                    break
            
            if not is_comment:
                code_lines += 1
        
        return {
            'total_lines': total_lines,
            'code_lines': code_lines,
            'comment_lines': comment_lines,
            'blank_lines': blank_lines
        }
    
    def show_results(self, results, language):
        """显示统计结果"""
        result_window = tk.Toplevel(self.root)
        result_window.title(f"统计结果 - {language}")
        result_window.geometry("600x500")
        
        # 标题
        title_label = tk.Label(
            result_window,
            text=f"{language} 代码统计结果",
            font=("Arial", 14, "bold"),
            pady=10
        )
        title_label.pack()
        
        # 项目路径
        tk.Label(
            result_window,
            text=f"项目路径: {self.project_entry.get()}",
            font=("Arial", 10),
            pady=5
        ).pack()
        
        # 统计时间
        tk.Label(
            result_window,
            text=f"统计时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            font=("Arial", 10),
            pady=5
        ).pack()
        
        # 结果框架
        result_frame = tk.Frame(result_window, pady=20)
        result_frame.pack(fill=tk.BOTH, expand=True, padx=20)
        
        # 创建结果表格
        data = [
            ("统计项目", "数量"),
            ("总文件数", f"{results['total_files']} 个"),
            ("总行数", f"{results['total_lines']} 行"),
            ("代码行数", f"{results['code_lines']} 行"),
            ("注释行数", f"{results['comment_lines']} 行"),
            ("空行数", f"{results['blank_lines']} 行"),
            ("注释比例", f"{results['comment_ratio']:.2f}%"),
            ("有效代码比例", f"{results['code_lines']/results['total_lines']*100:.2f}%" if results['total_lines'] > 0 else "0.00%")
        ]
        
        for i, (label, value) in enumerate(data):
            # 交替行颜色
            bg_color = "#f0f0f0" if i % 2 == 0 else "#ffffff"
            
            row_frame = tk.Frame(result_frame, bg=bg_color)
            row_frame.pack(fill=tk.X, pady=1)
            
            tk.Label(
                row_frame,
                text=label,
                font=("Arial", 11, "bold"),
                bg=bg_color,
                width=20,
                anchor=tk.W
            ).pack(side=tk.LEFT, padx=10, pady=5)
            
            tk.Label(
                row_frame,
                text=value,
                font=("Arial", 11),
                bg=bg_color,
                anchor=tk.W
            ).pack(side=tk.LEFT, padx=10, pady=5)
        
        # 保存按钮
        button_frame = tk.Frame(result_window, pady=20)
        button_frame.pack()
        
        save_btn = tk.Button(
            button_frame,
            text="保存结果",
            command=lambda: self.save_results(results),
            bg="#9C27B0",
            fg="white",
            width=15
        )
        save_btn.pack(side=tk.LEFT, padx=10)
        
        close_btn = tk.Button(
            button_frame,
            text="关闭",
            command=result_window.destroy,
            width=15
        )
        close_btn.pack(side=tk.LEFT, padx=10)
    
    def save_results(self, results):
        """保存统计结果到文件"""
        file_path = filedialog.asksaveasfilename(
            title="保存统计结果",
            defaultextension=".json",
            filetypes=[
                ("JSON文件", "*.json"),
                ("文本文件", "*.txt"),
                ("所有文件", "*.*")
            ]
        )
        
        if file_path:
            try:
                # 添加项目信息和时间
                results['project_path'] = self.project_entry.get()
                results['statistics_time'] = datetime.now().isoformat()
                
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(results, f, indent=2, ensure_ascii=False)
                
                messagebox.showinfo("保存成功", f"结果已保存到:\n{file_path}")
                
            except Exception as e:
                messagebox.showerror("保存失败", f"无法保存文件: {str(e)}")
    
    def run(self):
        """运行GUI"""
        self.root.mainloop()

def main():
    """主函数"""
    app = CodeCounterGUI()
    app.run()

if __name__ == "__main__":
    main()