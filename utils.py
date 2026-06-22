import traceback
from typing import Callable

import streamlit as st


def safe_render(page_function: Callable, *args, **kwargs) -> None:
    """页面级防崩溃保护：单个页面出错时显示友好提示。"""
    try:
        page_function(*args, **kwargs)
    except Exception:
        st.error("这个页面暂时遇到问题，但网站没有崩溃。你可以切换到其他章节，或使用“学习数据管理”修复数据文件。")
        with st.expander("查看技术错误信息"):
            st.code(traceback.format_exc(), language="text")
