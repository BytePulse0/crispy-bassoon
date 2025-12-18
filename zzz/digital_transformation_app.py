import streamlit as st
import pandas as pd
import plotly.express as px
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
        
        # Excel文件路径 - 正确的文件名（不含空格）
        excel_file_path = os.path.join(current_dir, "两版合并后的年报数据_完整版.xlsx")
        
        # 检查文件是否存在
        if not os.path.exists(excel_file_path):
            st.error(f"数据文件不存在：{excel_file_path}")
            return None
        
        # 读取Excel文件
        df = pd.read_excel(excel_file_path)
        
        # 清理列名（去除空格并修复特定列名）
        df.columns = df.columns.str.strip()
        
        # 修复特定列名中的空格
        if '应 用维度' in df.columns:
            df = df.rename(columns={'应 用维度': '应用维度'})
        if '技术 维度' in df.columns:
            df = df.rename(columns={'技术 维度': '技术维度'})
        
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
    
    # 定义关键字段
    stock_code_col = "股票代码"
    company_name_col = "企业名称"
    year_col = "年份"
    digital_index_col = "数字化转型指数"
    
    # 检查必要字段是否存在
    required_columns = [stock_code_col, company_name_col, year_col, digital_index_col]
    missing_columns = [col for col in required_columns if col not in data.columns]
    
    if missing_columns:
        st.error(f"数据中缺少必要字段：{missing_columns}")
        st.stop()
    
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
            st.plotly_chart(fig, width='stretch')
            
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
            st.plotly_chart(fig, width='stretch')
            
        else:
            # 组合图 - 折线图+散点图
            fig = px.scatter(
                filtered_data,
                x=year_col,
                y=digital_index_col,
                title=f"{company_name} 数字化转型指数趋势",
                labels={year_col: "年份", digital_index_col: "数字化转型指数"},
                trendline="ols",
                trendline_color_override="red"
            )
            fig.update_layout(
                xaxis_title="年份",
                yaxis_title="数字化转型指数",
                hovermode="x unified",
                template="plotly_white"
            )
            st.plotly_chart(fig, width='stretch')
        
        # 数据下载功能
        st.header("数据下载")
        csv_data = filtered_data.to_csv(index=False, encoding='utf-8-sig')
        st.download_button(
            label="下载当前查询结果 (CSV)",
            data=csv_data,
            file_name=f"{selected_stock}_{company_name}_数字化转型指数.csv",
            mime="text/csv"
        )

# 运行应用
if __name__ == "__main__":
    main()