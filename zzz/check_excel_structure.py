import pandas as pd
import os

# 获取当前脚本所在目录
current_dir = os.path.dirname(os.path.abspath(__file__))

# Excel文件路径
excel_file_path = os.path.join(current_dir, "1999-2023年报数", "两版合并后的年报数据_完整版.xlsx")

print(f"文件路径: {excel_file_path}")

# 检查文件是否存在
if not os.path.exists(excel_file_path):
    print("文件不存在")
    exit()

# 先检查Excel文件的工作表
print("\n检查工作表...")
xl = pd.ExcelFile(excel_file_path)
print(f"工作表名称: {xl.sheet_names}")

# 选择第一个工作表
sheet_name = xl.sheet_names[0]
print(f"\n使用工作表: {sheet_name}")

# 只读取前20行数据
df = pd.read_excel(excel_file_path, sheet_name=sheet_name, nrows=20)

# 显示数据基本信息
print("\n数据基本信息:")
df.info()

# 显示列名
print("\n列名:")
columns = df.columns.tolist()
print(columns)

# 显示数据前10行
print("\n数据前10行:")
print(df.head(10))

# 检查是否包含数字化转型指数相关字段
digital_columns = [col for col in columns if '数字化' in col or '转型' in col or '指数' in col]
print("\n数字化转型相关字段:")
print(digital_columns)

# 检查股票代码和年份字段
stock_columns = [col for col in columns if '股票' in col or '代码' in col]
year_columns = [col for col in columns if '年' in col or '年份' in col]
print("\n股票代码相关字段:")
print(stock_columns)
print("\n年份相关字段:")
print(year_columns)