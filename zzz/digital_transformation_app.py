import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os

# 设置页面配置
st.set_page_config(
    page_title="企业数字化转型指数查询",
    page_icon="📊",
    layout="wide"
)

# 页面标题
st.title("企业数字化转型指数查询与可视化")

# 添加使用说明
st.markdown("""
    **使用说明：**
    1. 应用会自动加载Excel数据源文件
    2. 在左侧边栏配置查询条件（股票代码和年份范围）
    3. 查看企业数字化转型指数的详细数据和趋势图表
    4. 支持折线图、条形图和组合图可视化展示
""")

# 加载数据
@st.cache_data

def load_data():
    try:
        # 获取当前脚本所在目录
        current_dir = os.path.dirname(os.path.abspath(__file__))
        
        # Excel文件路径
        excel_file_path = os.path.join(current_dir, "1999-2023年报数", "两版合并后的年报数据_完整版.xlsx")
        
        # 检查文件是否存在
        if not os.path.exists(excel_file_path):
            st.error(f"数据文件不存在：{excel_file_path}")
            return None
        
        # 读取Excel文件
        df = pd.read_excel(excel_file_path)
        
        # 将股票代码转换为6位数字符串格式
        if '股票代码' in df.columns:
            df['股票代码'] = df['股票代码'].apply(lambda x: f"{int(x):06d}" if pd.notna(x) else x)
        
        st.success(f"数据加载成功！共 {df.shape[0]} 条记录，{df.shape[1]} 个字段。")
        
        # 显示数据前5行预览
        with st.expander("数据预览"):
            st.dataframe(df.head())
        
        return df
    except Exception as e:
        st.error(f"数据加载失败：{e}")
        st.exception(e)  # 显示详细错误信息
        return None

# 主函数
def main():
    # 加载数据
    data = load_data()
    
    if data is None:
        st.stop()
    
    # 获取列名
    columns = data.columns.tolist()
    
    # 定义关键字段
    stock_code_col = "股票代码"
    company_name_col = "企业名称"
    year_col = "年份"
    digital_index_col = "数字化转型指数"
    
    # 获取唯一的股票代码和年份
    unique_stocks = sorted(data[stock_code_col].unique())
    unique_years = sorted(data[year_col].unique())
    
    # 用户查询界面
    st.sidebar.header("查询条件")
    
    # 股票代码选择 - 添加搜索功能
    stock_search = st.sidebar.text_input("搜索股票代码", value="")
    
    # 根据搜索词过滤股票代码
    filtered_stocks = unique_stocks
    if stock_search:
        filtered_stocks = [stock for stock in unique_stocks if str(stock_search) in str(stock)]
    
    # 如果搜索结果为空，显示所有股票代码
    if not filtered_stocks:
        filtered_stocks = unique_stocks
    
    # 股票代码选择
    selected_stock = st.sidebar.selectbox(
        "选择股票代码",
        options=filtered_stocks
    )
    
    # 年份范围选择
    selected_years = st.sidebar.slider(
        "选择年份范围",
        min_value=int(min(unique_years)),
        max_value=int(max(unique_years)),
        value=(int(min(unique_years)), int(max(unique_years)))
    )
    
    # 过滤数据
    filtered_data = data[
        (data[stock_code_col] == selected_stock) &
        (data[year_col] >= selected_years[0]) &
        (data[year_col] <= selected_years[1])
    ].sort_values(year_col)
    
    # 获取企业名称
    company_name = filtered_data[company_name_col].iloc[0] if not filtered_data.empty else "未知企业"
    
    # 显示查询结果
    st.header("查询结果")
    st.subheader(f"{company_name} ({selected_stock}) 数字化转型指数")
    
    # 如果没有数据
    if filtered_data.empty:
        st.warning("在所选条件下没有找到数据。")
    else:
        # 显示详细数据
        st.dataframe(filtered_data)
        
        # 可视化部分
        st.header("数据可视化")
        
        # 图表选择
        chart_type = st.selectbox(
            "选择图表类型",
            options=["折线图", "条形图", "组合图"]
        )
        
        if chart_type == "折线图":
            # 折线图
            fig = px.line(
                filtered_data,
                x=year_col,
                y=digital_index_col,
                title=f"{company_name} 数字化转型指数趋势",
                labels={year_col: "年份", digital_index_col: "数字化转型指数"},
                markers=True
            )
            fig.update_layout(
                xaxis_title="年份",
                yaxis_title="数字化转型指数",
                hovermode="x unified",
                template="plotly_white"
            )
            # 添加网格线
            fig.update_xaxes(showgrid=True, gridwidth=1, gridcolor='lightgray')
            fig.update_yaxes(showgrid=True, gridwidth=1, gridcolor='lightgray')
            st.plotly_chart(fig, use_container_width=True)
            
        elif chart_type == "条形图":
            # 条形图
            fig = px.bar(
                filtered_data,
                x=year_col,
                y=digital_index_col,
                title=f"{company_name} 数字化转型指数分布",
                labels={year_col: "年份", digital_index_col: "数字化转型指数"},
                color=digital_index_col,
                color_continuous_scale="Viridis"
            )
            fig.update_layout(
                xaxis_title="年份",
                yaxis_title="数字化转型指数",
                template="plotly_white"
            )
            # 添加数值标签
            fig.update_traces(texttemplate='%{y}', textposition='outside')
            st.plotly_chart(fig, use_container_width=True)
            
        else:
            # 组合图
            fig = go.Figure()
            
            # 添加折线图
            fig.add_trace(go.Scatter(
                x=filtered_data[year_col],
                y=filtered_data[digital_index_col],
                mode='lines+markers',
                name='指数趋势',
                line=dict(width=2),
                marker=dict(size=8)
            ))
            
            # 添加条形图
            fig.add_trace(go.Bar(
                x=filtered_data[year_col],
                y=filtered_data[digital_index_col],
                name='指数值',
                opacity=0.5
            ))
            
            # 更新布局
            fig.update_layout(
                title=f"{company_name} 数字化转型指数组合图",
                xaxis_title="年份",
                yaxis_title="数字化转型指数",
                hovermode="x unified",
                template="plotly_white",
                legend_title="图表类型"
            )
            # 添加网格线
            fig.update_xaxes(showgrid=True, gridwidth=1, gridcolor='lightgray')
            fig.update_yaxes(showgrid=True, gridwidth=1, gridcolor='lightgray')
            st.plotly_chart(fig, use_container_width=True)
        
        # 显示技术维度和应用维度的趋势
        st.header("技术与应用维度趋势")
        
        # 创建技术和应用维度的图表
        tech_application_fig = px.line(
            filtered_data,
            x=year_col,
            y=["技术维度", "应用维度"],
            title=f"{company_name} 技术维度与应用维度趋势",
            labels={year_col: "年份", "value": "维度值"},
            markers=True
        )
        tech_application_fig.update_layout(
            xaxis_title="年份",
            yaxis_title="维度值",
            hovermode="x unified",
            template="plotly_white"
        )
        tech_application_fig.update_xaxes(showgrid=True, gridwidth=1, gridcolor='lightgray')
        tech_application_fig.update_yaxes(showgrid=True, gridwidth=1, gridcolor='lightgray')
        st.plotly_chart(tech_application_fig, use_container_width=True)
        
        # 词频数趋势
        st.header("数字技术词频数趋势")
        
        tech_words_fig = px.line(
            filtered_data,
            x=year_col,
            y=["人工智能词频数", "大数据词频数", "云计算词频数", "区块链词频数", "数字技术运用词频数"],
            title=f"{company_name} 数字技术词频数趋势",
            labels={year_col: "年份", "value": "词频数"},
            markers=True
        )
        tech_words_fig.update_layout(
            xaxis_title="年份",
            yaxis_title="词频数",
            hovermode="x unified",
            template="plotly_white"
        )
        tech_words_fig.update_xaxes(showgrid=True, gridwidth=1, gridcolor='lightgray')
        tech_words_fig.update_yaxes(showgrid=True, gridwidth=1, gridcolor='lightgray')
        st.plotly_chart(tech_words_fig, use_container_width=True)
        
        # 统计信息
        st.header("统计信息")
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("平均值", round(filtered_data[digital_index_col].mean(), 2))
        with col2:
            st.metric("最大值", round(filtered_data[digital_index_col].max(), 2))
        with col3:
            st.metric("最小值", round(filtered_data[digital_index_col].min(), 2))
        with col4:
            st.metric("标准差", round(filtered_data[digital_index_col].std(), 2))
        
        # 添加数据洞察
        st.header("数据洞察")
        if len(filtered_data) > 1:
            # 计算趋势
            first_value = filtered_data[digital_index_col].iloc[0]
            last_value = filtered_data[digital_index_col].iloc[-1]
            trend = (last_value - first_value) / first_value * 100 if first_value != 0 else 0
            
            st.markdown(f"""
                - **总体趋势**: {'上升' if trend > 0 else '下降'} {abs(trend):.2f}%
                - **起始年份指数**: {first_value}
                - **结束年份指数**: {last_value}
                - **数据覆盖年份**: {len(filtered_data)} 年
                
                {'企业数字化转型呈上升趋势，数字化程度不断提高。' if trend > 0 else '企业数字化转型指数有所下降，需要关注数字化战略实施情况。'}
            """)

# 添加运行说明
st.sidebar.markdown("""
    ## 运行说明
    
    1. 确保已安装所需依赖：
    ```
    pip install -r requirements.txt
    ```
    
    2. 运行应用：
    ```
    streamlit run digital_transformation_app.py
    ```
    
    3. 在浏览器中访问应用
""")

# 创建requirements.txt文件
with open("requirements.txt", "w") as f:
    f.write("streamlit\npandas\nplotly\nopenpyxl")

# 运行应用
if __name__ == "__main__":
    main()