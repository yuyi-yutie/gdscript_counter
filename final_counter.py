import os
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import json
import csv
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Tuple, Set, Optional
import threading
import re
from collections import defaultdict
import math

class CodeComplexityAnalyzer:
    """代码复杂度分析器"""
    
    @staticmethod
    def calculate_cyclomatic_complexity(code: str, language: str) -> int:
        """计算圈复杂度（McCabe复杂度）"""
        complexity = 1
        
        # 控制流关键字
        flow_keywords = {
            'C++': ['if', 'else', 'for', 'while', 'do', 'case', 'catch', '&&', '||', '?'],
            'C#': ['if', 'else', 'for', 'foreach', 'while', 'do', 'case', 'catch', '&&', '||', '?'],
            'JavaScript': ['if', 'else', 'for', 'while', 'do', 'case', 'catch', '&&', '||', '?'],
            'TypeScript': ['if', 'else', 'for', 'while', 'do', 'case', 'catch', '&&', '||', '?'],
            'Python': ['if', 'elif', 'else', 'for', 'while', 'except', 'and', 'or'],
            'GDScript': ['if', 'elif', 'else', 'for', 'while'],
            'Java': ['if', 'else', 'for', 'while', 'do', 'case', 'catch', '&&', '||', '?'],
            'C': ['if', 'else', 'for', 'while', 'do', 'case', '&&', '||', '?']
        }
        
        keywords = flow_keywords.get(language, flow_keywords['C++'])
        
        for keyword in keywords:
            # 避免匹配到字符串中的关键字
            pattern = r'\b' + re.escape(keyword) + r'\b'
            matches = re.findall(pattern, code)
            complexity += len(matches)
        
        return complexity
    
    @staticmethod
    def calculate_halstead_metrics(code: str, language: str) -> Dict:
        """计算Halstead软件科学度量"""
        # 运算符和操作数模式
        operators = {
            'C++': ['+', '-', '*', '/', '%', '=', '==', '!=', '<', '>', '<=', '>=', 
                   '&&', '||', '!', '&', '|', '^', '~', '<<', '>>', '++', '--',
                   '+=', '-=', '*=', '/=', '%=', '&=', '|=', '^=', '<<=', '>>=',
                   '->', '.', '::', 'new', 'delete', 'sizeof', 'throw', 'try', 'catch'],
            'Python': ['+', '-', '*', '/', '%', '**', '//', '=', '==', '!=', '<', '>', 
                      '<=', '>=', 'and', 'or', 'not', 'is', 'in', '+=', '-=', '*=', '/=',
                      '%=', '**=', '//=', '&', '|', '^', '~', '<<', '>>'],
            'C#': ['+', '-', '*', '/', '%', '=', '==', '!=', '<', '>', '<=', '>=',
                  '&&', '||', '!', '&', '|', '^', '~', '<<', '>>', '++', '--',
                  '+=', '-=', '*=', '/=', '%=', '&=', '|=', '^=', '<<=', '>>=',
                  '??', '?.', '->', '.', 'new', 'typeof', 'sizeof', 'nameof', 'throw']
        }
        
        # 提取操作数（变量、常量）
        operand_patterns = {
            'C++': r'\b[a-zA-Z_][a-zA-Z0-9_]*\b|\b\d+\b|\b0x[0-9a-fA-F]+\b|\b".*?"\b|\b\'.*?\'\b',
            'Python': r'\b[a-zA-Z_][a-zA-Z0-9_]*\b|\b\d+\b|\b".*?"\b|\b\'.*?\'\b',
            'C#': r'\b[a-zA-Z_][a-zA-Z0-9_]*\b|\b\d+\b|\b".*?"\b|\b\'.*?\'\b'
        }
        
        lang_ops = operators.get(language, operators['C++'])
        lang_pattern = operand_patterns.get(language, operand_patterns['C++'])
        
        # 统计运算符
        op_counts = {}
        for op in lang_ops:
            if op in ['++', '--', '+=', '-=', '*=', '/=', '%=', '&=', '|=', '^=', '<<=', '>>=', '->']:
                # 多字符运算符
                count = code.count(op)
                if count > 0:
                    op_counts[op] = count
            else:
                # 单字符或特殊运算符
                pattern = r'\b' + re.escape(op) + r'\b' if op.isalpha() else re.escape(op)
                count = len(re.findall(pattern, code))
                if count > 0:
                    op_counts[op] = count
        
        # 统计操作数
        operands = re.findall(lang_pattern, code)
        operand_counts = {}
        for operand in operands:
            if operand not in ['true', 'false', 'null', 'None', 'this', 'self']:
                operand_counts[operand] = operand_counts.get(operand, 0) + 1
        
        # 计算Halstead度量
        n1 = len(op_counts)  # 不同运算符数量
        n2 = len(operand_counts)  # 不同操作数数量
        N1 = sum(op_counts.values())  # 运算符总数
        N2 = len(operands)  # 操作数总数
        
        # 避免除零错误
        if n1 == 0 or n2 == 0:
            return {
                'vocabulary': 0,
                'length': 0,
                'volume': 0,
                'difficulty': 0,
                'effort': 0
            }
        
        vocabulary = n1 + n2
        length = N1 + N2
        volume = length * math.log2(vocabulary) if vocabulary > 0 else 0
        difficulty = (n1 / 2) * (N2 / n2) if n2 > 0 else 0
        effort = difficulty * volume
        
        return {
            'vocabulary': vocabulary,
            'length': length,
            'volume': volume,
            'difficulty': difficulty,
            'effort': effort
        }


class GameDevCodeCounter:
    """游戏开发代码行数统计工具"""
    
    # 支持的编程语言及其文件扩展名
    LANGUAGE_CONFIG = {
        "C++": [".cpp", ".h", ".hpp", ".cc", ".cxx", ".hh"],
        "C": [".c", ".h"],
        "C#": [".cs"],
        "GDScript": [".gd"],
        "TypeScript": [".ts", ".tsx"],
        "JavaScript": [".js", ".jsx"],
        "Python": [".py"],
        "Lua": [".lua"],
        "HLSL": [".hlsl", ".fx", ".fxh"],
        "GLSL": [".glsl", ".vert", ".frag", ".comp"],
        "Java": [".java"],
        "Kotlin": [".kt"],
        "Swift": [".swift"],
        "Ruby": [".rb"],
        "Rust": [".rs"],
        "Go": [".go"],
        "PHP": [".php"],
        "Shell": [".sh", ".bash"],
        "Batch": [".bat", ".cmd"],
        "Markdown": [".md"],
        "XML": [".xml"],
        "JSON": [".json"],
        "YAML": [".yaml", ".yml"],
        "INI": [".ini", ".cfg"],
        "Text": [".txt"],
        "All Supported Languages": []
    }
    
    # 注释标记
    COMMENT_MARKERS = {
        "C++": ["//", "/*", "*/"],
        "C": ["//", "/*", "*/"],
        "C#": ["//", "/*", "*/"],
        "GDScript": ["#"],
        "TypeScript": ["//", "/*", "*/"],
        "JavaScript": ["//", "/*", "*/"],
        "Python": ["#"],
        "Lua": ["--", "--[[", "]]"],
        "HLSL": ["//", "/*", "*/"],
        "GLSL": ["//", "/*", "*/"],
        "Java": ["//", "/*", "*/"],
        "Kotlin": ["//", "/*", "*/"],
        "Swift": ["//", "/*", "*/"],
        "Ruby": ["#"],
        "Rust": ["//", "/*", "*/"],
        "Go": ["//", "/*", "*/"],
        "PHP": ["//", "#", "/*", "*/"],
        "Shell": ["#"],
        "Batch": ["REM", "::"],
        "Markdown": [],
        "XML": ["<!--", "-->"],
        "JSON": [],
        "YAML": ["#"],
        "INI": [";", "#"],
        "Text": []
    }
    
    # 代码质量评估阈值
    QUALITY_THRESHOLDS = {
        "comment_density": {  # 注释密度（注释行/代码行）
            "excellent": 0.3,  # 30%以上
            "good": 0.2,       # 20-30%
            "fair": 0.1,       # 10-20%
            "poor": 0.05,      # 5-10%
            "very_poor": 0     # 5%以下
        },
        "blank_line_density": {  # 空行密度（空行/总行）
            "excellent": 0.2,    # 20%左右
            "good": 0.15,        # 15-20%
            "fair": 0.1,         # 10-15%
            "poor": 0.05,        # 5-10%
            "very_poor": 0       # 5%以下
        },
        "cyclomatic_complexity": {  # 圈复杂度
            "excellent": 5,        # 1-5
            "good": 10,           # 6-10
            "fair": 20,           # 11-20
            "poor": 50,           # 21-50
            "very_poor": 999      # 50以上
        },
        "file_size": {  # 文件大小（行数）
            "excellent": 200,     # 200行以下
            "good": 500,          # 201-500行
            "fair": 1000,         # 501-1000行
            "poor": 2000,         # 1001-2000行
            "very_poor": 9999     # 2000行以上
        }
    }
    
    def __init__(self):
        self.root_path = ""
        self.selected_language = ""
        self.results = {}
        self.complexity_analyzer = CodeComplexityAnalyzer()
        
    def analyze_code_quality(self, file_path: str, language: str, stats: Dict) -> Dict:
        """分析代码质量"""
        quality_metrics = {
            "score": 0,
            "comment_density_score": 0,
            "blank_line_density_score": 0,
            "complexity_score": 0,
            "file_size_score": 0,
            "issues": [],
            "suggestions": []
        }
        
        total_lines = stats["total"]
        code_lines = stats["code"]
        comment_lines = stats["comment"]
        blank_lines = stats["blank"]
        
        # 1. 注释密度分析
        if code_lines > 0:
            comment_density = comment_lines / code_lines
            quality_metrics["comment_density"] = comment_density
            
            if comment_density >= self.QUALITY_THRESHOLDS["comment_density"]["excellent"]:
                quality_metrics["comment_density_score"] = 100
                quality_metrics["comment_density_rating"] = "优秀"
            elif comment_density >= self.QUALITY_THRESHOLDS["comment_density"]["good"]:
                quality_metrics["comment_density_score"] = 80
                quality_metrics["comment_density_rating"] = "良好"
            elif comment_density >= self.QUALITY_THRESHOLDS["comment_density"]["fair"]:
                quality_metrics["comment_density_score"] = 60
                quality_metrics["comment_density_rating"] = "一般"
                quality_metrics["issues"].append("注释不足")
                quality_metrics["suggestions"].append("建议增加代码注释以提高可读性")
            elif comment_density >= self.QUALITY_THRESHOLDS["comment_density"]["poor"]:
                quality_metrics["comment_density_score"] = 40
                quality_metrics["comment_density_rating"] = "较差"
                quality_metrics["issues"].append("注释严重不足")
                quality_metrics["suggestions"].append("强烈建议增加代码注释")
            else:
                quality_metrics["comment_density_score"] = 20
                quality_metrics["comment_density_rating"] = "极差"
                quality_metrics["issues"].append("几乎没有注释")
                quality_metrics["suggestions"].append("必须添加代码注释")
        
        # 2. 空行密度分析
        if total_lines > 0:
            blank_line_density = blank_lines / total_lines
            quality_metrics["blank_line_density"] = blank_line_density
            
            if (self.QUALITY_THRESHOLDS["blank_line_density"]["good"] <= blank_line_density <= 
                self.QUALITY_THRESHOLDS["blank_line_density"]["excellent"]):
                quality_metrics["blank_line_density_score"] = 100
                quality_metrics["blank_line_density_rating"] = "优秀"
            elif blank_line_density >= self.QUALITY_THRESHOLDS["blank_line_density"]["fair"]:
                quality_metrics["blank_line_density_score"] = 70
                quality_metrics["blank_line_density_rating"] = "良好"
            elif blank_line_density >= self.QUALITY_THRESHOLDS["blank_line_density"]["poor"]:
                quality_metrics["blank_line_density_score"] = 50
                quality_metrics["blank_line_density_rating"] = "一般"
                quality_metrics["suggestions"].append("适当增加空行以提高代码可读性")
            else:
                quality_metrics["blank_line_density_score"] = 30
                quality_metrics["blank_line_density_rating"] = "较差"
                quality_metrics["issues"].append("空行过少")
                quality_metrics["suggestions"].append("建议增加空行分隔逻辑块")
        
        # 3. 文件大小分析
        quality_metrics["file_size"] = total_lines
        
        if total_lines <= self.QUALITY_THRESHOLDS["file_size"]["excellent"]:
            quality_metrics["file_size_score"] = 100
            quality_metrics["file_size_rating"] = "优秀"
        elif total_lines <= self.QUALITY_THRESHOLDS["file_size"]["good"]:
            quality_metrics["file_size_score"] = 80
            quality_metrics["file_size_rating"] = "良好"
        elif total_lines <= self.QUALITY_THRESHOLDS["file_size"]["fair"]:
            quality_metrics["file_size_score"] = 60
            quality_metrics["file_size_rating"] = "一般"
            quality_metrics["issues"].append("文件较大")
            quality_metrics["suggestions"].append("考虑将大文件拆分为多个小文件")
        elif total_lines <= self.QUALITY_THRESHOLDS["file_size"]["poor"]:
            quality_metrics["file_size_score"] = 40
            quality_metrics["file_size_rating"] = "较差"
            quality_metrics["issues"].append("文件过大")
            quality_metrics["suggestions"].append("建议重构并拆分文件")
        else:
            quality_metrics["file_size_score"] = 20
            quality_metrics["file_size_rating"] = "极差"
            quality_metrics["issues"].append("文件过于庞大")
            quality_metrics["suggestions"].append("必须进行重构和拆分")
        
        # 4. 代码密度分析
        if total_lines > 0:
            code_density = code_lines / total_lines
            quality_metrics["code_density"] = code_density
            
            if 0.6 <= code_density <= 0.8:
                quality_metrics["code_density_rating"] = "优秀"
            elif 0.5 <= code_density <= 0.9:
                quality_metrics["code_density_rating"] = "良好"
            else:
                quality_metrics["code_density_rating"] = "一般"
                quality_metrics["suggestions"].append("代码密度偏高或偏低，建议调整")
        
        # 计算综合评分
        scores = [
            quality_metrics["comment_density_score"],
            quality_metrics["blank_line_density_score"],
            quality_metrics["file_size_score"]
        ]
        valid_scores = [s for s in scores if s > 0]
        
        if valid_scores:
            quality_metrics["score"] = sum(valid_scores) / len(valid_scores)
            
            if quality_metrics["score"] >= 90:
                quality_metrics["overall_rating"] = "优秀"
            elif quality_metrics["score"] >= 70:
                quality_metrics["overall_rating"] = "良好"
            elif quality_metrics["score"] >= 50:
                quality_metrics["overall_rating"] = "一般"
            else:
                quality_metrics["overall_rating"] = "待改进"
        
        return quality_metrics
    
    def count_lines(self, file_path: str, language: str) -> Dict[str, int]:
        """统计单个文件的代码行数"""
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
                content = ''.join(lines)  # 用于复杂度分析
        except Exception as e:
            print(f"无法读取文件 {file_path}: {e}")
            return {"total": 0, "code": 0, "comment": 0, "blank": 0, "files": 0}
        
        total_lines = len(lines)
        code_lines = 0
        comment_lines = 0
        blank_lines = 0
        
        comment_markers = self.COMMENT_MARKERS.get(language, [])
        in_block_comment = False
        
        for line in lines:
            stripped_line = line.strip()
            
            # 空行判断
            if not stripped_line:
                blank_lines += 1
                continue
            
            # 处理块注释
            if language in ["C++", "C", "C#", "TypeScript", "JavaScript", "Java", 
                          "Kotlin", "Rust", "Go", "HLSL", "GLSL", "Swift"]:
                if "/*" in stripped_line and "*/" in stripped_line:
                    comment_lines += 1
                    # 检查是否有代码在同一行
                    parts = stripped_line.split("/*")
                    if len(parts) > 0 and parts[0].strip():
                        code_lines += 1
                elif "/*" in stripped_line:
                    comment_lines += 1
                    in_block_comment = True
                    # 检查注释前是否有代码
                    parts = stripped_line.split("/*")
                    if len(parts) > 0 and parts[0].strip():
                        code_lines += 1
                elif "*/" in stripped_line:
                    comment_lines += 1
                    in_block_comment = False
                    # 检查注释后是否有代码
                    parts = stripped_line.split("*/")
                    if len(parts) > 1 and parts[1].strip():
                        code_lines += 1
                elif in_block_comment:
                    comment_lines += 1
                elif stripped_line.startswith("//"):
                    comment_lines += 1
                else:
                    code_lines += 1
                    
            elif language in ["Python", "GDScript", "Ruby", "Shell", "YAML", "INI"]:
                if stripped_line.startswith("#"):
                    comment_lines += 1
                else:
                    code_lines += 1
                    
            elif language == "Lua":
                if stripped_line.startswith("--"):
                    comment_lines += 1
                else:
                    code_lines += 1
                    
            elif language == "PHP":
                if stripped_line.startswith("//") or stripped_line.startswith("#") or stripped_line.startswith("/*"):
                    comment_lines += 1
                else:
                    code_lines += 1
                    
            elif language == "Batch":
                if stripped_line.upper().startswith("REM") or stripped_line.startswith("::"):
                    comment_lines += 1
                else:
                    code_lines += 1
                    
            elif language in ["XML", "HTML"]:
                if stripped_line.startswith("<!--"):
                    comment_lines += 1
                else:
                    code_lines += 1
                    
            else:
                # 对于其他语言，简单统计非空行为代码行
                code_lines += 1
        
        # 分析代码复杂度（仅对代码较多的文件）
        complexity_metrics = {}
        if code_lines > 10 and language in ["C++", "C", "C#", "Python", "Java", "JavaScript", "TypeScript"]:
            try:
                complexity = self.complexity_analyzer.calculate_cyclomatic_complexity(content, language)
                halstead = self.complexity_analyzer.calculate_halstead_metrics(content, language)
                complexity_metrics = {
                    "cyclomatic_complexity": complexity,
                    **halstead
                }
            except:
                pass
        
        return {
            "total": total_lines,
            "code": code_lines,
            "comment": comment_lines,
            "blank": blank_lines,
            "files": 1,
            "complexity": complexity_metrics
        }
    
    def scan_project(self, root_path: str, language: str) -> Dict:
        """扫描项目并统计代码行数"""
        results = {
            "total_files": 0,
            "total_lines": 0,
            "code_lines": 0,
            "comment_lines": 0,
            "blank_lines": 0,
            "file_details": [],
            "by_extension": {},
            "quality_analysis": {
                "overall_score": 0,
                "file_scores": [],
                "issues_count": 0,
                "suggestions_count": 0
            },
            "complexity_stats": {
                "avg_complexity": 0,
                "max_complexity": 0,
                "complex_files": 0
            },
            "density_metrics": {
                "avg_code_density": 0,
                "avg_comment_density": 0,
                "avg_blank_density": 0
            }
        }
        
        if language == "All Supported Languages":
            extensions = []
            for lang_exts in self.LANGUAGE_CONFIG.values():
                extensions.extend(lang_exts)
            extensions = list(set(extensions))
        else:
            extensions = self.LANGUAGE_CONFIG.get(language, [])
        
        total_complexity = 0
        complex_files = []
        file_scores = []
        issues_count = 0
        suggestions_count = 0
        
        for root, dirs, files in os.walk(root_path):
            # 忽略常见的不需要扫描的目录
            ignore_dirs = ['.git', '.svn', '.vs', 'node_modules', 'bin', 'obj', 
                          'build', 'dist', '__pycache__', '.idea', '.vscode',
                          '.gradle', '.mvn', 'target', 'out', 'Debug', 'Release']
            dirs[:] = [d for d in dirs if d not in ignore_dirs]
            
            for file in files:
                file_ext = Path(file).suffix.lower()
                
                if extensions and file_ext not in extensions:
                    continue
                
                file_path = os.path.join(root, file)
                relative_path = os.path.relpath(file_path, root_path)
                
                # 确定文件的语言
                if language == "All Supported Languages":
                    file_language = self.get_language_by_extension(file_ext)
                    if not file_language:
                        continue
                else:
                    file_language = language
                
                file_stats = self.count_lines(file_path, file_language)
                
                # 质量分析
                quality_metrics = self.analyze_code_quality(file_path, file_language, file_stats)
                
                # 更新质量统计数据
                file_scores.append(quality_metrics.get("score", 0))
                issues_count += len(quality_metrics.get("issues", []))
                suggestions_count += len(quality_metrics.get("suggestions", []))
                
                # 复杂度统计
                if "complexity" in file_stats and "cyclomatic_complexity" in file_stats["complexity"]:
                    complexity = file_stats["complexity"]["cyclomatic_complexity"]
                    total_complexity += complexity
                    if complexity > 10:  # 圈复杂度大于10认为是复杂文件
                        complex_files.append({
                            "path": relative_path,
                            "complexity": complexity
                        })
                
                # 更新总统计
                results["total_files"] += 1
                results["total_lines"] += file_stats["total"]
                results["code_lines"] += file_stats["code"]
                results["comment_lines"] += file_stats["comment"]
                results["blank_lines"] += file_stats["blank"]
                
                # 记录文件详情
                file_detail = {
                    "path": relative_path,
                    "language": file_language,
                    "total": file_stats["total"],
                    "code": file_stats["code"],
                    "comment": file_stats["comment"],
                    "blank": file_stats["blank"],
                    "quality_score": quality_metrics.get("score", 0),
                    "quality_rating": quality_metrics.get("overall_rating", "N/A"),
                    "issues": quality_metrics.get("issues", []),
                    "suggestions": quality_metrics.get("suggestions", []),
                    "complexity": file_stats.get("complexity", {})
                }
                results["file_details"].append(file_detail)
                
                # 按扩展名统计
                if file_ext not in results["by_extension"]:
                    results["by_extension"][file_ext] = {
                        "files": 0,
                        "total": 0,
                        "code": 0,
                        "comment": 0,
                        "blank": 0
                    }
                
                ext_stats = results["by_extension"][file_ext]
                ext_stats["files"] += 1
                ext_stats["total"] += file_stats["total"]
                ext_stats["code"] += file_stats["code"]
                ext_stats["comment"] += file_stats["comment"]
                ext_stats["blank"] += file_stats["blank"]
        
        # 计算总体质量分数
        if file_scores:
            results["quality_analysis"]["overall_score"] = sum(file_scores) / len(file_scores)
            results["quality_analysis"]["file_scores"] = file_scores
            results["quality_analysis"]["issues_count"] = issues_count
            results["quality_analysis"]["suggestions_count"] = suggestions_count
        
        # 计算复杂度统计
        if complex_files:
            results["complexity_stats"]["avg_complexity"] = total_complexity / results["total_files"]
            results["complexity_stats"]["max_complexity"] = max(c["complexity"] for c in complex_files)
            results["complexity_stats"]["complex_files"] = len(complex_files)
            results["complexity_stats"]["complex_file_details"] = sorted(
                complex_files, key=lambda x: x["complexity"], reverse=True)[:10]  # 前10个最复杂的文件
        
        # 计算密度指标
        if results["total_lines"] > 0:
            results["density_metrics"]["avg_code_density"] = results["code_lines"] / results["total_lines"]
            results["density_metrics"]["avg_comment_density"] = results["comment_lines"] / results["total_lines"]
            results["density_metrics"]["avg_blank_density"] = results["blank_lines"] / results["total_lines"]
        
        return results
    
    def get_language_by_extension(self, extension: str) -> str:
        """通过文件扩展名确定语言"""
        for lang, exts in self.LANGUAGE_CONFIG.items():
            if extension in exts:
                return lang
        return ""
    
    def export_results(self, results: Dict, export_format: str = "txt", output_dir: str = None) -> List[str]:
        """导出统计结果到文件，返回生成的文件列表"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            
            # 确定输出目录
            if output_dir is None:
                output_dir = os.path.dirname(os.path.abspath(__file__))
            
            generated_files = []
            
            if export_format == "json":
                filename = f"code_stats_{timestamp}.json"
                filepath = os.path.join(output_dir, filename)
                
                export_data = {
                    "metadata": {
                        "timestamp": datetime.now().isoformat(),
                        "project_path": self.root_path,
                        "language": self.selected_language,
                        "tool": "GameDev Code Counter"
                    },
                    "summary": {
                        "total_files": results.get("total_files", 0),
                        "total_lines": results.get("total_lines", 0),
                        "code_lines": results.get("code_lines", 0),
                        "comment_lines": results.get("comment_lines", 0),
                        "blank_lines": results.get("blank_lines", 0)
                    },
                    "quality_analysis": results.get("quality_analysis", {}),
                    "complexity_stats": results.get("complexity_stats", {}),
                    "density_metrics": results.get("density_metrics", {}),
                    "by_extension": results.get("by_extension", {}),
                    "file_details": results.get("file_details", [])[:100]  # 限制前100个文件详情
                }
                
                with open(filepath, 'w', encoding='utf-8') as f:
                    json.dump(export_data, f, indent=2, ensure_ascii=False)
                
                generated_files.append(filepath)
            
            elif export_format == "csv":
                base_filename = f"code_stats_{timestamp}"
                
                # 1. 总览文件
                overview_filename = f"{base_filename}_overview.csv"
                overview_path = os.path.join(output_dir, overview_filename)
                
                with open(overview_path, 'w', newline='', encoding='utf-8-sig') as f:
                    writer = csv.writer(f)
                    writer.writerow(["统计项", "数值"])
                    writer.writerow(["总文件数", results.get("total_files", 0)])
                    writer.writerow(["总行数", results.get("total_lines", 0)])
                    writer.writerow(["代码行数", results.get("code_lines", 0)])
                    writer.writerow(["注释行数", results.get("comment_lines", 0)])
                    writer.writerow(["空行数", results.get("blank_lines", 0)])
                    writer.writerow([])
                    
                    # 质量分析
                    writer.writerow(["质量分析"])
                    quality = results.get("quality_analysis", {})
                    writer.writerow(["综合质量分数", f"{quality.get('overall_score', 0):.1f}"])
                    writer.writerow(["问题数量", quality.get("issues_count", 0)])
                    writer.writerow(["改进建议", quality.get("suggestions_count", 0)])
                    writer.writerow([])
                    
                    # 密度指标
                    density = results.get("density_metrics", {})
                    writer.writerow(["密度指标"])
                    writer.writerow(["平均代码密度", f"{density.get('avg_code_density', 0):.2%}"])
                    writer.writerow(["平均注释密度", f"{density.get('avg_comment_density', 0):.2%}"])
                    writer.writerow(["平均空行密度", f"{density.get('avg_blank_density', 0):.2%}"])
                
                generated_files.append(overview_path)
                
                # 2. 按扩展名统计文件
                if results.get("by_extension"):
                    ext_filename = f"{base_filename}_by_extension.csv"
                    ext_path = os.path.join(output_dir, ext_filename)
                    
                    with open(ext_path, 'w', newline='', encoding='utf-8-sig') as f:
                        writer = csv.writer(f)
                        writer.writerow(["按文件扩展名统计"])
                        writer.writerow(["扩展名", "文件数", "总行数", "代码行", "注释行", "空行", "平均代码密度"])
                        for ext, stats in results.get("by_extension", {}).items():
                            code_density = stats["code"] / stats["total"] if stats["total"] > 0 else 0
                            writer.writerow([
                                ext, stats["files"], stats["total"], 
                                stats["code"], stats["comment"], stats["blank"],
                                f"{code_density:.2%}"
                            ])
                    
                    generated_files.append(ext_path)
                
                # 3. 文件详情文件（限制行数）
                if results.get("file_details"):
                    detail_filename = f"{base_filename}_file_details.csv"
                    detail_path = os.path.join(output_dir, detail_filename)
                    
                    with open(detail_path, 'w', newline='', encoding='utf-8-sig') as f:
                        writer = csv.writer(f)
                        writer.writerow(["文件详情"])
                        writer.writerow(["文件路径", "语言", "总行数", "代码行", "注释行", "空行", 
                                       "质量分数", "质量评级", "问题数", "建议数"])
                        
                        # 限制导出前500个文件，避免文件过大
                        for detail in results.get("file_details", [])[:500]:
                            writer.writerow([
                                detail.get("path", ""), 
                                detail.get("language", ""), 
                                detail.get("total", 0), 
                                detail.get("code", 0), 
                                detail.get("comment", 0), 
                                detail.get("blank", 0),
                                f"{detail.get('quality_score', 0):.1f}",
                                detail.get("quality_rating", "N/A"),
                                len(detail.get("issues", [])),
                                len(detail.get("suggestions", []))
                            ])
                    
                    generated_files.append(detail_path)
                
                # 4. 复杂文件统计
                if results.get("complexity_stats", {}).get("complex_files", 0) > 0:
                    complex_filename = f"{base_filename}_complex_files.csv"
                    complex_path = os.path.join(output_dir, complex_filename)
                    
                    with open(complex_path, 'w', newline='', encoding='utf-8-sig') as f:
                        writer = csv.writer(f)
                        writer.writerow(["高复杂度文件列表（圈复杂度 > 10）"])
                        writer.writerow(["文件路径", "圈复杂度", "复杂等级"])
                        for file_info in results["complexity_stats"].get("complex_file_details", []):
                            complexity = file_info.get("complexity", 0)
                            if complexity <= 10:
                                level = "简单"
                            elif complexity <= 20:
                                level = "中等"
                            elif complexity <= 30:
                                level = "复杂"
                            else:
                                level = "非常复杂"
                            writer.writerow([
                                file_info.get("path", ""), 
                                complexity, 
                                level
                            ])
                    
                    generated_files.append(complex_path)
            
            else:  # txt格式
                filename = f"code_stats_{timestamp}.txt"
                filepath = os.path.join(output_dir, filename)
                
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write("=" * 80 + "\n")
                    f.write("🎮 游戏开发代码行数统计报告\n")
                    f.write("=" * 80 + "\n\n")
                    
                    f.write(f"📅 生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                    f.write(f"📁 项目路径: {self.root_path}\n")
                    f.write(f"🔤 统计语言: {self.selected_language}\n")
                    f.write("-" * 80 + "\n\n")
                    
                    # 总览统计
                    f.write("📊 总览统计:\n")
                    f.write("-" * 40 + "\n")
                    f.write(f"  总文件数: {results.get('total_files', 0):>8,}\n")
                    f.write(f"  总行数: {results.get('total_lines', 0):>10,}\n")
                    f.write(f"  ├─ 代码行数: {results.get('code_lines', 0):>8,}\n")
                    f.write(f"  ├─ 注释行数: {results.get('comment_lines', 0):>8,}\n")
                    f.write(f"  └─ 空行数: {results.get('blank_lines', 0):>10,}\n\n")
                    
                    # 代码密度分析
                    f.write("📈 代码密度分析:\n")
                    f.write("-" * 40 + "\n")
                    if results.get('total_lines', 0) > 0:
                        code_density = results.get('code_lines', 0) / results.get('total_lines', 1)
                        comment_density = results.get('comment_lines', 0) / results.get('total_lines', 1)
                        blank_density = results.get('blank_lines', 0) / results.get('total_lines', 1)
                        
                        f.write(f"  代码密度: {code_density:>11.1%}\n")
                        f.write(f"  注释密度: {comment_density:>11.1%}\n")
                        f.write(f"  空行密度: {blank_density:>11.1%}\n\n")
                    
                    # 质量评估
                    f.write("⭐ 代码质量评估:\n")
                    f.write("-" * 40 + "\n")
                    quality = results.get("quality_analysis", {})
                    overall_score = quality.get("overall_score", 0)
                    
                    # 质量评级
                    if overall_score >= 90:
                        rating = "★★★★★ 优秀"
                    elif overall_score >= 70:
                        rating = "★★★★☆ 良好"
                    elif overall_score >= 50:
                        rating = "★★★☆☆ 一般"
                    elif overall_score >= 30:
                        rating = "★★☆☆☆ 较差"
                    else:
                        rating = "★☆☆☆☆ 极差"
                    
                    f.write(f"  综合质量分数: {overall_score:>6.1f}/100\n")
                    f.write(f"  质量评级: {rating}\n")
                    f.write(f"  发现的问题: {quality.get('issues_count', 0):>8,}个\n")
                    f.write(f"  改进建议: {quality.get('suggestions_count', 0):>10,}条\n\n")
                    
                    # 复杂度分析
                    complexity = results.get("complexity_stats", {})
                    if complexity.get("complex_files", 0) > 0:
                        f.write("⚠️  复杂度警告:\n")
                        f.write("-" * 40 + "\n")
                        f.write(f"  平均圈复杂度: {complexity.get('avg_complexity', 0):>8.1f}\n")
                        f.write(f"  最大圈复杂度: {complexity.get('max_complexity', 0):>8.1f}\n")
                        f.write(f"  复杂文件数: {complexity.get('complex_files', 0):>10,}个\n\n")
                        
                        # 显示最复杂的文件
                        f.write("  最复杂的文件（圈复杂度 > 10）:\n")
                        for i, file_info in enumerate(complexity.get("complex_file_details", [])[:5], 1):
                            f.write(f"  {i:2d}. {file_info.get('path', '')[:60]:60} - 复杂度: {file_info.get('complexity', 0)}\n")
                        f.write("\n")
                    
                    # 按扩展名统计
                    if results.get("by_extension"):
                        f.write("📁 按文件扩展名统计:\n")
                        f.write("-" * 80 + "\n")
                        header = f"{'扩展名':<10} {'文件数':<8} {'总行数':<10} {'代码行':<10} {'注释行':<10} {'空行':<10} {'代码密度':<10}"
                        f.write(header + "\n")
                        f.write("-" * 80 + "\n")
                        
                        for ext, stats in sorted(results['by_extension'].items()):
                            code_density = stats['code'] / stats['total'] if stats['total'] > 0 else 0
                            row = f"{ext:<10} {stats['files']:<8} {stats['total']:<10} " \
                                  f"{stats['code']:<10} {stats['comment']:<10} {stats['blank']:<10} " \
                                  f"{code_density:>9.1%}"
                            f.write(row + "\n")
                        f.write("\n")
                    
                    f.write("=" * 80 + "\n")
                    f.write("📝 报告结束\n")
                    f.write("=" * 80 + "\n")
                
                generated_files.append(filepath)
            
            return generated_files
            
        except Exception as e:
            print(f"导出错误详情: {e}")
            import traceback
            traceback.print_exc()
            raise


class CodeCounterGUI:
    """代码统计工具的GUI界面"""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("🎮 游戏开发代码行数统计工具 v2.0")
        self.root.geometry("1200x800")
        
        self.counter = GameDevCodeCounter()
        self.results = None
        
        # 设置样式
        self.setup_styles()
        self.create_widgets()
        
    def setup_styles(self):
        """设置界面样式"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # 自定义颜色
        bg_color = "#f8f9fa"
        accent_color = "#4a6fa5"
        secondary_color = "#6c757d"
        
        self.root.configure(bg=bg_color)
        
        # 标题样式
        style.configure("Title.TLabel", 
                       font=("Microsoft YaHei", 18, "bold"),
                       background=bg_color,
                       foreground=accent_color)
        
        # 子标题样式
        style.configure("SubTitle.TLabel",
                       font=("Microsoft YaHei", 11, "bold"),
                       background=bg_color,
                       foreground=secondary_color)
        
        # 按钮样式
        style.configure("Primary.TButton",
                       font=("Microsoft YaHei", 10),
                       padding=8,
                       background=accent_color,
                       foreground="white")
        
        style.map("Primary.TButton",
                 background=[('active', '#3a5a8c')])
        
        style.configure("Secondary.TButton",
                       font=("Microsoft YaHei", 9),
                       padding=6,
                       background=secondary_color,
                       foreground="white")
        
        # Notebook样式
        style.configure("TNotebook",
                       background=bg_color)
        style.configure("TNotebook.Tab",
                       font=("Microsoft YaHei", 9, "bold"),
                       padding=[10, 5])
    
    def create_widgets(self):
        """创建界面控件"""
        # 主容器
        main_container = tk.PanedWindow(self.root, orient=tk.HORIZONTAL, bg="#f8f9fa")
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 左侧控制面板
        control_panel = tk.Frame(main_container, bg="#f8f9fa", width=300)
        main_container.add(control_panel)
        
        # 右侧结果显示面板
        result_panel = tk.Frame(main_container, bg="#ffffff", width=900)
        main_container.add(result_panel)
        
        # ========== 左侧控制面板 ==========
        tk.Label(control_panel, text="🎮 代码统计工具", 
                font=("Microsoft YaHei", 16, "bold"),
                bg="#f8f9fa",
                fg="#4a6fa5").pack(pady=(10, 20))
        
        # 项目路径选择
        tk.Label(control_panel, text="项目路径:", 
                font=("Microsoft YaHei", 10, "bold"),
                bg="#f8f9fa",
                anchor="w").pack(fill="x", padx=20, pady=(0, 5))
        
        path_frame = tk.Frame(control_panel, bg="#f8f9fa")
        path_frame.pack(fill="x", padx=20, pady=(0, 15))
        
        self.path_var = tk.StringVar()
        path_entry = tk.Entry(path_frame, 
                             textvariable=self.path_var,
                             font=("Microsoft YaHei", 9),
                             width=30)
        path_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        tk.Button(path_frame, text="浏览",
                 command=self.browse_project,
                 bg="#4a6fa5",
                 fg="white",
                 font=("Microsoft YaHei", 9),
                 padx=10,
                 cursor="hand2").pack(side="left")
        
        # 语言选择
        tk.Label(control_panel, text="选择语言:", 
                font=("Microsoft YaHei", 10, "bold"),
                bg="#f8f9fa",
                anchor="w").pack(fill="x", padx=20, pady=(0, 5))
        
        self.language_var = tk.StringVar(value="All Supported Languages")
        languages = list(self.counter.LANGUAGE_CONFIG.keys())
        languages.insert(0, "All Supported Languages")
        
        lang_combo = ttk.Combobox(control_panel,
                                 textvariable=self.language_var,
                                 values=languages,
                                 state="readonly",
                                 width=28,
                                 font=("Microsoft YaHei", 9))
        lang_combo.pack(padx=20, pady=(0, 20))
        
        # 统计选项
        options_frame = tk.LabelFrame(control_panel, text="统计选项", 
                                     font=("Microsoft YaHei", 10, "bold"),
                                     bg="#f8f9fa",
                                     padx=15, pady=10)
        options_frame.pack(fill="x", padx=15, pady=(0, 20))
        
        self.include_complexity = tk.BooleanVar(value=True)
        tk.Checkbutton(options_frame, text="包含复杂度分析",
                      variable=self.include_complexity,
                      bg="#f8f9fa",
                      font=("Microsoft YaHei", 9),
                      anchor="w").pack(fill="x", pady=2)
        
        self.include_quality = tk.BooleanVar(value=True)
        tk.Checkbutton(options_frame, text="包含质量评估",
                      variable=self.include_quality,
                      bg="#f8f9fa",
                      font=("Microsoft YaHei", 9),
                      anchor="w").pack(fill="x", pady=2)
        
        # 开始按钮
        self.start_button = tk.Button(control_panel, text="🚀 开始统计",
                                     command=self.start_counting,
                                     bg="#28a745",
                                     fg="white",
                                     font=("Microsoft YaHei", 11, "bold"),
                                     padx=30,
                                     pady=10,
                                     cursor="hand2")
        self.start_button.pack(pady=(10, 20))
        
        # 进度条
        self.progress = ttk.Progressbar(control_panel, 
                                       mode='indeterminate',
                                       length=260)
        self.progress.pack(pady=(0, 20))
        
        # 导出按钮区域
        export_frame = tk.LabelFrame(control_panel, text="导出结果", 
                                    font=("Microsoft YaHei", 10, "bold"),
                                    bg="#f8f9fa",
                                    padx=15, pady=10)
        export_frame.pack(fill="x", padx=15, pady=(0, 10))
        
        self.export_txt_button = tk.Button(export_frame, text="📄 TXT格式",
                                          command=lambda: self.export_results("txt"),
                                          bg="#17a2b8",
                                          fg="white",
                                          font=("Microsoft YaHei", 9),
                                          width=15,
                                          pady=5,
                                          state="disabled",
                                          cursor="hand2")
        self.export_txt_button.pack(pady=3)
        
        self.export_csv_button = tk.Button(export_frame, text="📊 CSV格式",
                                          command=lambda: self.export_results("csv"),
                                          bg="#17a2b8",
                                          fg="white",
                                          font=("Microsoft YaHei", 9),
                                          width=15,
                                          pady=5,
                                          state="disabled",
                                          cursor="hand2")
        self.export_csv_button.pack(pady=3)
        
        self.export_json_button = tk.Button(export_frame, text="📋 JSON格式",
                                           command=lambda: self.export_results("json"),
                                           bg="#17a2b8",
                                           fg="white",
                                           font=("Microsoft YaHei", 9),
                                           width=15,
                                           pady=5,
                                           state="disabled",
                                           cursor="hand2")
        self.export_json_button.pack(pady=3)
        
        # 快速统计按钮
        quick_frame = tk.Frame(control_panel, bg="#f8f9fa")
        quick_frame.pack(fill="x", padx=15, pady=(10, 0))
        
        tk.Label(quick_frame, text="快速统计:", 
                font=("Microsoft YaHei", 10, "bold"),
                bg="#f8f9fa").pack(side="left", padx=(0, 10))
        
        quick_buttons = ["C++", "C#", "GDScript"]
        for lang in quick_buttons:
            tk.Button(quick_frame, text=lang,
                     command=lambda l=lang: self.quick_count(l),
                     bg="#6c757d",
                     fg="white",
                     font=("Microsoft YaHei", 8),
                     padx=8,
                     pady=2,
                     cursor="hand2").pack(side="left", padx=2)
        
        # ========== 右侧结果面板 ==========
        # 创建Notebook用于多标签显示
        self.notebook = ttk.Notebook(result_panel)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 总览标签页
        overview_tab = tk.Frame(self.notebook, bg="#ffffff")
        self.notebook.add(overview_tab, text="📊 总览")
        self.create_overview_tab(overview_tab)
        
        # 详细统计标签页
        detail_tab = tk.Frame(self.notebook, bg="#ffffff")
        self.notebook.add(detail_tab, text="📁 详细统计")
        self.create_detail_tab(detail_tab)
        
        # 质量分析标签页
        quality_tab = tk.Frame(self.notebook, bg="#ffffff")
        self.notebook.add(quality_tab, text="⭐ 质量分析")
        self.create_quality_tab(quality_tab)
        
        # 复杂度分析标签页
        complexity_tab = tk.Frame(self.notebook, bg="#ffffff")
        self.notebook.add(complexity_tab, text="⚠️  复杂度分析")
        self.create_complexity_tab(complexity_tab)
        
        # 状态栏
        self.status_var = tk.StringVar(value="就绪 - 请选择项目路径")
        status_bar = tk.Label(self.root, 
                             textvariable=self.status_var,
                             bd=1, 
                             relief=tk.SUNKEN, 
                             anchor=tk.W,
                             font=("Microsoft YaHei", 9),
                             bg="#e9ecef")
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
    
    def create_overview_tab(self, parent):
        """创建总览标签页"""
        # 关键指标框架
        metrics_frame = tk.Frame(parent, bg="#ffffff")
        metrics_frame.pack(fill="x", padx=20, pady=20)
        
        self.metric_widgets = {}
        metrics = [
            ("📄 总文件数", "total_files", "#4a6fa5"),
            ("📝 总代码行", "total_lines", "#28a745"),
            ("💻 有效代码", "code_lines", "#17a2b8"),
            ("💬 注释行", "comment_lines", "#6c757d"),
            ("📊 空行", "blank_lines", "#ffc107")
        ]
        
        for i, (label, key, color) in enumerate(metrics):
            frame = tk.Frame(metrics_frame, bg="#ffffff", highlightbackground="#dee2e6", 
                           highlightthickness=1, width=180, height=100)
            frame.grid(row=i//3, column=i%3, padx=10, pady=10, sticky="nsew")
            frame.grid_propagate(False)
            
            tk.Label(frame, text=label,
                    font=("Microsoft YaHei", 10),
                    bg="#ffffff").pack(pady=(15, 5))
            
            value_label = tk.Label(frame, text="0",
                                  font=("Microsoft YaHei", 18, "bold"),
                                  bg="#ffffff",
                                  fg=color)
            value_label.pack()
            
            self.metric_widgets[key] = value_label
        
        # 密度分析框架
        density_frame = tk.LabelFrame(parent, text="📈 代码密度分析", 
                                     font=("Microsoft YaHei", 11, "bold"),
                                     bg="#ffffff",
                                     padx=20, pady=15)
        density_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        self.density_widgets = {}
        density_labels = ["代码密度", "注释密度", "空行密度"]
        density_keys = ["code_density", "comment_density", "blank_density"]
        
        for i, (label, key) in enumerate(zip(density_labels, density_keys)):
            subframe = tk.Frame(density_frame, bg="#ffffff")
            subframe.grid(row=0, column=i, padx=20, pady=10, sticky="nsew")
            
            tk.Label(subframe, text=label,
                    font=("Microsoft YaHei", 10),
                    bg="#ffffff").pack()
            
            value_label = tk.Label(subframe, text="0%",
                                  font=("Microsoft YaHei", 14, "bold"),
                                  bg="#ffffff",
                                  fg="#495057")
            value_label.pack()
            
            self.density_widgets[key] = value_label
        
        density_frame.grid_columnconfigure((0, 1, 2), weight=1)
    
    def create_detail_tab(self, parent):
        """创建详细统计标签页"""
        # 创建Treeview表格
        columns = ("扩展名", "文件数", "总行数", "代码行", "注释行", "空行", "代码密度")
        self.detail_tree = ttk.Treeview(parent, columns=columns, show="headings", height=20)
        
        # 设置列标题和宽度
        col_widths = [100, 80, 100, 100, 100, 100, 100]
        for col, width in zip(columns, col_widths):
            self.detail_tree.heading(col, text=col)
            self.detail_tree.column(col, width=width, anchor="center")
        
        # 添加滚动条
        scrollbar = ttk.Scrollbar(parent, orient="vertical", command=self.detail_tree.yview)
        self.detail_tree.configure(yscrollcommand=scrollbar.set)
        
        self.detail_tree.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=10)
        scrollbar.pack(side="right", fill="y", padx=(0, 10), pady=10)
    
    def create_quality_tab(self, parent):
        """创建质量分析标签页"""
        quality_frame = tk.Frame(parent, bg="#ffffff")
        quality_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # 质量评分
        score_frame = tk.Frame(quality_frame, bg="#ffffff")
        score_frame.pack(fill="x", pady=(0, 20))
        
        tk.Label(score_frame, text="综合质量分数:", 
                font=("Microsoft YaHei", 12, "bold"),
                bg="#ffffff").pack(side="left", padx=(0, 10))
        
        self.quality_score_label = tk.Label(score_frame, text="0/100",
                                          font=("Microsoft YaHei", 24, "bold"),
                                          bg="#ffffff",
                                          fg="#28a745")
        self.quality_score_label.pack(side="left")
        
        tk.Label(score_frame, text="",
                font=("Microsoft YaHei", 14),
                bg="#ffffff").pack(side="left", padx=10)
        
        # 质量评级
        self.quality_rating_label = tk.Label(score_frame, text="未评估",
                                           font=("Microsoft YaHei", 14),
                                           bg="#ffffff",
                                           fg="#6c757d")
        self.quality_rating_label.pack(side="left")
        
        # 问题和建议
        issues_frame = tk.LabelFrame(quality_frame, text="📋 发现的问题和建议", 
                                    font=("Microsoft YaHei", 11, "bold"),
                                    bg="#ffffff",
                                    padx=15, pady=10)
        issues_frame.pack(fill="both", expand=True)
        
        # 创建文本部件显示详细内容
        self.quality_text = tk.Text(issues_frame, 
                                   font=("Microsoft YaHei", 9),
                                   wrap="word",
                                   height=15,
                                   bg="#f8f9fa")
        scrollbar = tk.Scrollbar(issues_frame, command=self.quality_text.yview)
        self.quality_text.configure(yscrollcommand=scrollbar.set)
        
        self.quality_text.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # 初始文本
        self.quality_text.insert("1.0", "请先执行代码统计以查看质量分析结果。")
        self.quality_text.configure(state="disabled")
    
    def create_complexity_tab(self, parent):
        """创建复杂度分析标签页"""
        complexity_frame = tk.Frame(parent, bg="#ffffff")
        complexity_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # 复杂度指标
        metrics_frame = tk.Frame(complexity_frame, bg="#ffffff")
        metrics_frame.pack(fill="x", pady=(0, 20))
        
        self.complexity_widgets = {}
        complexity_metrics = [
            ("平均圈复杂度", "avg_complexity"),
            ("最大圈复杂度", "max_complexity"),
            ("复杂文件数", "complex_files")
        ]
        
        for i, (label, key) in enumerate(complexity_metrics):
            subframe = tk.Frame(metrics_frame, bg="#ffffff")
            subframe.grid(row=0, column=i, padx=20, pady=10, sticky="nsew")
            
            tk.Label(subframe, text=label,
                    font=("Microsoft YaHei", 10, "bold"),
                    bg="#ffffff").pack()
            
            value_label = tk.Label(subframe, text="N/A",
                                  font=("Microsoft YaHei", 14),
                                  bg="#ffffff",
                                  fg="#dc3545" if key != "complex_files" else "#28a745")
            value_label.pack()
            
            self.complexity_widgets[key] = value_label
        
        metrics_frame.grid_columnconfigure((0, 1, 2), weight=1)
        
        # 复杂文件列表
        list_frame = tk.LabelFrame(complexity_frame, text="⚠️  高复杂度文件列表（圈复杂度 > 10）", 
                                  font=("Microsoft YaHei", 11, "bold"),
                                  bg="#ffffff",
                                  padx=15, pady=10)
        list_frame.pack(fill="both", expand=True)
        
        # 创建Treeview
        columns = ("文件路径", "圈复杂度", "复杂等级")
        self.complexity_tree = ttk.Treeview(list_frame, columns=columns, show="headings", height=10)
        
        for col in columns:
            self.complexity_tree.heading(col, text=col)
            self.complexity_tree.column(col, width=200, anchor="center")
        
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.complexity_tree.yview)
        self.complexity_tree.configure(yscrollcommand=scrollbar.set)
        
        self.complexity_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # 初始提示
        self.complexity_tree.insert("", "end", values=("请先执行代码统计", "", ""))
    
    def browse_project(self):
        """浏览选择项目目录"""
        directory = filedialog.askdirectory(title="选择项目根目录")
        if directory:
            self.path_var.set(directory)
            self.status_var.set(f"已选择项目路径: {directory}")
    
    def quick_count(self, language):
        """快速统计"""
        self.language_var.set(language)
        self.start_counting()
    
    def start_counting(self):
        """开始统计代码行数"""
        project_path = self.path_var.get()
        selected_language = self.language_var.get()
        
        if not project_path or not os.path.exists(project_path):
            messagebox.showerror("错误", "请选择有效的项目路径！")
            return
        
        if not selected_language:
            messagebox.showerror("错误", "请选择要统计的编程语言！")
            return
        
        # 禁用按钮，显示进度
        self.start_button.config(state="disabled", text="统计中...")
        self.progress.start()
        self.status_var.set(f"正在统计 {selected_language} 代码，请稍候...")
        
        # 在新线程中执行统计
        thread = threading.Thread(target=self.perform_counting, 
                                 args=(project_path, selected_language))
        thread.daemon = True
        thread.start()
    
    def perform_counting(self, project_path, selected_language):
        """执行统计任务"""
        try:
            self.counter.root_path = project_path
            self.counter.selected_language = selected_language
            
            # 扫描项目
            self.results = self.counter.scan_project(project_path, selected_language)
            
            # 更新UI
            self.root.after(0, self.update_results)
            
        except Exception as e:
            self.root.after(0, lambda: self.show_error(str(e)))
    
    def update_results(self):
        """更新结果显示"""
        # 停止进度条
        self.progress.stop()
        
        if not self.results:
            self.status_var.set("统计失败")
            return
        
        # 更新总览标签页
        for key, widget in self.metric_widgets.items():
            if key in self.results:
                widget.config(text=f"{self.results[key]:,}")
        
        # 更新密度分析
        density_metrics = self.results.get("density_metrics", {})
        for key, widget in self.density_widgets.items():
            if key in ["code_density", "comment_density", "blank_density"]:
                density_key = f"avg_{key}"
                if density_key in density_metrics:
                    value = density_metrics[density_key]
                    widget.config(text=f"{value:.1%}")
        
        # 更新详细统计标签页
        for item in self.detail_tree.get_children():
            self.detail_tree.delete(item)
        
        for ext, stats in sorted(self.results.get("by_extension", {}).items()):
            code_density = stats["code"] / stats["total"] if stats["total"] > 0 else 0
            self.detail_tree.insert("", "end", values=(
                ext, 
                f"{stats['files']:,}", 
                f"{stats['total']:,}", 
                f"{stats['code']:,}", 
                f"{stats['comment']:,}", 
                f"{stats['blank']:,}",
                f"{code_density:.1%}"
            ))
        
        # 更新质量分析标签页
        quality_analysis = self.results.get("quality_analysis", {})
        overall_score = quality_analysis.get("overall_score", 0)
        
        self.quality_score_label.config(text=f"{overall_score:.1f}/100")
        
        # 根据评分设置颜色
        if overall_score >= 90:
            color = "#28a745"  # 绿色
            rating = "★★★★★ 优秀"
        elif overall_score >= 70:
            color = "#17a2b8"  # 蓝色
            rating = "★★★★☆ 良好"
        elif overall_score >= 50:
            color = "#ffc107"  # 黄色
            rating = "★★★☆☆ 一般"
        elif overall_score >= 30:
            color = "#fd7e14"  # 橙色
            rating = "★★☆☆☆ 较差"
        else:
            color = "#dc3545"  # 红色
            rating = "★☆☆☆☆ 极差"
        
        self.quality_score_label.config(fg=color)
        self.quality_rating_label.config(text=rating)
        
        # 更新质量分析文本
        self.quality_text.configure(state="normal")
        self.quality_text.delete("1.0", "end")
        
        if quality_analysis.get("issues_count", 0) > 0 or quality_analysis.get("suggestions_count", 0) > 0:
            # 收集所有问题和建议
            all_issues = []
            all_suggestions = []
            
            for detail in self.results.get("file_details", []):
                all_issues.extend(detail.get("issues", []))
                all_suggestions.extend(detail.get("suggestions", []))
            
            # 统计频率
            issue_counts = {}
            for issue in all_issues:
                issue_counts[issue] = issue_counts.get(issue, 0) + 1
            
            suggestion_counts = {}
            for suggestion in all_suggestions:
                suggestion_counts[suggestion] = suggestion_counts.get(suggestion, 0) + 1
            
            # 显示结果
            if issue_counts:
                self.quality_text.insert("end", "⚠️  发现的问题：\n")
                self.quality_text.insert("end", "="*40 + "\n")
                for issue, count in sorted(issue_counts.items(), key=lambda x: x[1], reverse=True):
                    self.quality_text.insert("end", f"• {issue} ({count}次)\n")
                self.quality_text.insert("end", "\n")
            
            if suggestion_counts:
                self.quality_text.insert("end", "💡 改进建议：\n")
                self.quality_text.insert("end", "="*40 + "\n")
                for suggestion, count in sorted(suggestion_counts.items(), key=lambda x: x[1], reverse=True):
                    self.quality_text.insert("end", f"• {suggestion} ({count}次)\n")
        else:
            self.quality_text.insert("end", "✅ 代码质量良好，未发现明显问题。")
        
        self.quality_text.configure(state="disabled")
        
        # 更新复杂度分析标签页
        complexity_stats = self.results.get("complexity_stats", {})
        
        for key, widget in self.complexity_widgets.items():
            if key in complexity_stats:
                value = complexity_stats[key]
                if isinstance(value, float):
                    widget.config(text=f"{value:.1f}")
                else:
                    widget.config(text=f"{value:,}")
        
        # 更新复杂文件列表
        for item in self.complexity_tree.get_children():
            self.complexity_tree.delete(item)
        
        if complexity_stats.get("complex_files", 0) > 0:
            for file_info in complexity_stats.get("complex_file_details", []):
                complexity = file_info["complexity"]
                if complexity <= 10:
                    level = "简单"
                elif complexity <= 20:
                    level = "中等"
                elif complexity <= 30:
                    level = "复杂"
                else:
                    level = "非常复杂"
                
                self.complexity_tree.insert("", "end", values=(
                    file_info["path"],
                    complexity,
                    level
                ))
        
        # 启用按钮
        self.start_button.config(state="normal", text="🚀 开始统计")
        self.export_txt_button.config(state="normal")
        self.export_csv_button.config(state="normal")
        self.export_json_button.config(state="normal")
        
        # 切换到总览标签页
        self.notebook.select(0)
        
        # 更新状态
        total_files = self.results["total_files"]
        total_lines = self.results["total_lines"]
        overall_score = quality_analysis.get("overall_score", 0)
        self.status_var.set(f"统计完成！共 {total_files:,} 个文件，{total_lines:,} 行代码，综合质量分数：{overall_score:.1f}")
    
    def export_results(self, export_format):
        """导出统计结果"""
        if not self.results:
            messagebox.showerror("错误", "请先执行统计！")
            return
        
        try:
            # 让用户选择保存位置
            if export_format == "txt":
                default_name = f"code_stats_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
                filetypes = [("文本文件", "*.txt"), ("所有文件", "*.*")]
            elif export_format == "json":
                default_name = f"code_stats_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                filetypes = [("JSON文件", "*.json"), ("所有文件", "*.*")]
            else:  # csv
                default_name = f"code_stats_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                filetypes = [("CSV文件", "*.csv"), ("所有文件", "*.*")]
            
            if export_format == "csv":
                # 对于CSV，让用户选择文件夹
                output_dir = filedialog.askdirectory(
                    title="选择保存CSV文件的文件夹",
                    initialdir=os.path.expanduser("~")
                )
                
                if not output_dir:
                    return  # 用户取消了
                
                try:
                    generated_files = self.counter.export_results(
                        self.results, 
                        export_format, 
                        output_dir
                    )
                    
                    if generated_files:
                        file_list = "\n".join([os.path.basename(f) for f in generated_files])
                        messagebox.showinfo("导出成功", 
                                          f"统计结果已导出为 {len(generated_files)} 个CSV文件！\n\n"
                                          f"生成的文件：\n{file_list}\n\n"
                                          f"保存位置：\n{output_dir}")
                        self.status_var.set(f"已导出 {len(generated_files)} 个CSV文件")
                    
                except Exception as e:
                    messagebox.showerror("导出失败", f"导出过程中发生错误：\n{str(e)}")
                    self.status_var.set("导出失败")
                    
            else:
                # 对于TXT和JSON，让用户选择具体文件
                filepath = filedialog.asksaveasfilename(
                    title=f"保存{export_format.upper()}文件",
                    defaultextension=f".{export_format}",
                    initialfile=default_name,
                    filetypes=filetypes
                )
                
                if not filepath:
                    return  # 用户取消了
                
                # 获取输出目录
                output_dir = os.path.dirname(filepath)
                
                try:
                    generated_files = self.counter.export_results(
                        self.results, 
                        export_format, 
                        output_dir
                    )
                    
                    if generated_files:
                        messagebox.showinfo("导出成功", 
                                          f"统计结果已导出到文件：\n{generated_files[0]}")
                        self.status_var.set(f"结果已导出到 {os.path.basename(generated_files[0])}")
                    
                except Exception as e:
                    messagebox.showerror("导出失败", f"导出过程中发生错误：\n{str(e)}")
                    self.status_var.set("导出失败")
            
        except Exception as e:
            messagebox.showerror("导出失败", f"导出过程中发生错误：\n{str(e)}")
            self.status_var.set("导出失败")
    
    def show_error(self, error_msg):
        """显示错误信息"""
        self.progress.stop()
        self.start_button.config(state="normal", text="🚀 开始统计")
        messagebox.showerror("统计错误", f"统计过程中发生错误：\n{error_msg}")
        self.status_var.set("统计失败")


def main():
    """主函数"""
    app = CodeCounterGUI()
    app.root.mainloop()


if __name__ == "__main__":
    main()