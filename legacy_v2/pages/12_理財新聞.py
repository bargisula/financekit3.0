# pages/12_理財新聞增強版.py - 完全修正版
import streamlit as st
import pandas as pd
import requests
import json
from datetime import datetime, timedelta
import random
import time
import os
import plotly.graph_objects as go
import plotly.express as px
from collections import Counter, defaultdict
import re
import numpy as np

# 字型設定
try:
    import matplotlib.pyplot as plt
    import matplotlib
    matplotlib.rcParams['font.family'] = 'sans-serif'
    plt.rcParams['font.sans-serif'] = [
        'Microsoft JhengHei',
        'Microsoft YaHei', 
        'SimHei',
        'DejaVu Sans',
        'Arial',
        'sans-serif'
    ]
    plt.rcParams['axes.unicode_minus'] = False
except ImportError:
    pass

# 導入套件
try:
    from groq import Groq
    GROQ_AVAILABLE = True
except ImportError:
    GROQ_AVAILABLE = False
    Groq = None

try:
    from dotenv import load_dotenv
    load_dotenv()
    DOTENV_AVAILABLE = True
except ImportError:
    DOTENV_AVAILABLE = False

# 設定頁面
st.set_page_config(
    page_title="智慧理財新聞分析 - 個人理財規劃系統",
    page_icon="🧠",
    layout="wide"
)

# 初始化 session state
if 'news_data' not in st.session_state:
    st.session_state.news_data = []
    st.session_state.last_update = None

if 'selected_categories' not in st.session_state:
    st.session_state.selected_categories = ['投資', '股市', '房地產', '保險', '理財']

if 'ai_analysis' not in st.session_state:
    st.session_state.ai_analysis = None

# API 設定
SERPER_API_KEY = os.getenv('SERPER_API_KEY')
GROQ_API_KEY = os.getenv('GROQ_API_KEY')
SERPER_API_URL = "https://google.serper.dev/news"

# 初始化 Groq 客戶端
if GROQ_AVAILABLE and GROQ_API_KEY:
    try:
        groq_client = Groq(api_key=GROQ_API_KEY)
    except Exception as e:
        groq_client = None
        GROQ_AVAILABLE = False
else:
    groq_client = None

# ============== 工具函數 ==============

def safe_dict_slice(dictionary, start=0, end=None):
    """安全地切片字典，避免dict_keys索引錯誤"""
    if not dictionary:
        return {}
    items = list(dictionary.items())
    if end is None:
        return dict(items[start:])
    return dict(items[start:end])

def safe_keys_slice(dictionary, start=0, end=None):
    """安全地切片字典鍵，避免dict_keys索引錯誤"""
    if not dictionary:
        return []
    keys = list(dictionary.keys())
    if end is None:
        return keys[start:]
    return keys[start:end]

def safe_get_first_key(dictionary):
    """安全地獲取字典第一個鍵"""
    if not dictionary:
        return None
    return list(dictionary.keys())[0]

def search_financial_news(query, num_results=20):
    """使用 Serper API 搜尋理財新聞"""
    if not SERPER_API_KEY:
        return []
    
    headers = {
        'X-API-KEY': SERPER_API_KEY,
        'Content-Type': 'application/json'
    }
    
    payload = {
        'q': query,
        'num': num_results,
        'hl': 'zh-tw',
        'gl': 'tw',
        'tbs': 'qdr:w'
    }
    
    try:
        response = requests.post(SERPER_API_URL, headers=headers, json=payload)
        response.raise_for_status()
        return response.json().get('news', [])
    except requests.exceptions.RequestException as e:
        st.error(f"API 請求失敗: {str(e)}")
        return []
    except json.JSONDecodeError as e:
        st.error(f"回應格式錯誤: {str(e)}")
        return []

def categorize_news(title, snippet):
    """新聞分類邏輯"""
    content = f"{title} {snippet}".lower()
    
    categories = {
        '股市': ['股市', '股價', '股票', '台股', '上市', '上櫃', '大盤', '指數', '漲跌'],
        '投資': ['投資', '基金', '債券', 'etf', '配息', '殖利率', '報酬率', '投報率'],
        '房地產': ['房地產', '房價', '房市', '不動產', '建案', '預售', '成交', '房貸', '購屋'],
        '保險': ['保險', '壽險', '產險', '保單', '理賠', '保費', '醫療險', '意外險'],
        '銀行': ['銀行', '利率', '存款', '貸款', '信用卡', '央行', '升息', '降息'],
        '經濟': ['經濟', 'gdp', '通膨', '物價', '景氣', '失業率', '貿易', '出口'],
        '科技': ['科技股', 'ai', '半導體', '台積電', '電子', '晶片', '科技業'],
        '能源': ['石油', '天然氣', '電價', '綠能', '太陽能', '風電', '能源股'],
        '匯率': ['匯率', '美元', '新台幣', '外匯', '升值', '貶值', '匯市'],
        '理財': ['理財', '財務', '儲蓄', '退休', '財富', '資產配置', '風險管理']
    }
    
    matched_categories = []
    for category, keywords in categories.items():
        if any(keyword in content for keyword in keywords):
            matched_categories.append(category)
    
    return matched_categories if matched_categories else ['其他']

def extract_keywords(news_data):
    """提取關鍵字並計算頻率"""
    if not news_data:
        return {}
        
    all_text = ""
    for news in news_data:
        all_text += f" {news.get('title', '')} {news.get('snippet', '')}"
    
    financial_keywords = [
        '股市', '股價', '投資', '基金', 'ETF', '房價', '房地產', '利率', '央行',
        '升息', '降息', '通膨', '景氣', '經濟', '台積電', '科技股', '半導體',
        '美元', '新台幣', '匯率', '債券', '保險', '理財', '退休', '儲蓄',
        '風險', '報酬', '配息', '殖利率', '不動產', '房貸', '銀行', '貸款'
    ]
    
    keyword_freq = {}
    for keyword in financial_keywords:
        count = all_text.lower().count(keyword.lower())
        if count > 0:
            keyword_freq[keyword] = count
    
    return dict(sorted(keyword_freq.items(), key=lambda x: x[1], reverse=True))

def analyze_sentiment(news_data):
    """基本情緒分析"""
    if not news_data:
        return []
        
    positive_words = ['上漲', '成長', '增加', '突破', '創新高', '看好', '利多', '回升', '強勢', '獲利']
    negative_words = ['下跌', '衰退', '減少', '暴跌', '創新低', '看壞', '利空', '下滑', '疲軟', '虧損']
    
    sentiment_scores = []
    for news in news_data:
        text = f"{news.get('title', '')} {news.get('snippet', '')}"
        pos_count = sum(1 for word in positive_words if word in text)
        neg_count = sum(1 for word in negative_words if word in text)
        
        if pos_count > neg_count:
            sentiment = "正面"
            score = pos_count - neg_count
        elif neg_count > pos_count:
            sentiment = "負面"
            score = neg_count - pos_count
        else:
            sentiment = "中性"
            score = 0
        
        sentiment_scores.append({
            'title': news.get('title', ''),
            'sentiment': sentiment,
            'score': score,
            'categories': news.get('categories', [])
        })
    
    return sentiment_scores

def create_heatmap_data(news_data):
    """創建熱力圖資料"""
    if not news_data:
        return {}
        
    category_time_data = defaultdict(lambda: defaultdict(int))
    
    for news in news_data:
        fetch_time = news.get('fetch_time', datetime.now())
        date_str = fetch_time.strftime('%m-%d')
        
        for category in news.get('categories', []):
            category_time_data[category][date_str] += 1
    
    return category_time_data

def create_ascii_trend_chart(data, title="趨勢圖"):
    """創建 ASCII 趨勢圖"""
    if not data:
        return "無資料"
    
    values = list(data.values())
    if not values:
        return "無資料"
        
    max_val = max(values)
    min_val = min(values)
    
    if max_val == min_val:
        normalized = [5] * len(values)
    else:
        normalized = [int((v - min_val) / (max_val - min_val) * 10) for v in values]
    
    chars = ['_', '.', ':', ';', '!', '|', '*', '#', '$', '@', '█']
    
    chart_lines = []
    chart_lines.append(f"\n📊 {title}")
    chart_lines.append("=" * 40)
    
    for level in range(10, -1, -1):
        line = f"{level:2} |"
        for val in normalized:
            if val >= level:
                line += chars[min(val, len(chars)-1)]
            else:
                line += " "
        chart_lines.append(line)
    
    x_axis = "   +" + "-" * len(normalized)
    chart_lines.append(x_axis)
    
    labels = list(data.keys())[:len(normalized)]
    if labels:
        label_line = "    " + "".join([label[0] if label else " " for label in labels])
        chart_lines.append(label_line)
    
    return "\n".join(chart_lines)

def enhanced_ai_analyze_trends(news_data):
    """增強版 AI 趨勢分析 - 修正版"""
    if not GROQ_AVAILABLE or not groq_client:
        return "⌚ Groq AI 功能未啟用（請安裝 groq 套件並設定 API Key）"
    
    if not news_data:
        return "⌚ 沒有新聞資料可供分析"
    
    try:
        keyword_freq = extract_keywords(news_data)
        sentiment_data = analyze_sentiment(news_data)
        
        # 分析各類別情緒分佈
        category_sentiment = defaultdict(list)
        for item in sentiment_data:
            for cat in item.get('categories', []):
                category_sentiment[cat].append(item['sentiment'])
        
        category_mood = {}
        for cat, sentiments in category_sentiment.items():
            pos = sentiments.count('正面')
            neg = sentiments.count('負面')
            neu = sentiments.count('中性')
            total = len(sentiments)
            if total > 0:
                category_mood[cat] = {
                    '正面': pos/total*100,
                    '負面': neg/total*100,
                    '中性': neu/total*100,
                    '總數': total
                }
        
        # 修正：使用安全的字典切片
        hot_topics = safe_keys_slice(keyword_freq, 0, 5)
        negative_heavy_categories = [cat for cat, mood in category_mood.items() 
                                   if mood.get('負面', 0) > 50 and mood.get('總數', 0) > 3]
        positive_heavy_categories = [cat for cat, mood in category_mood.items() 
                                   if mood.get('正面', 0) > 60 and mood.get('總數', 0) > 3]
        
        prompt = f"""
你是台灣頂尖的金融分析師和趨勢專家。請基於以下台灣理財新聞數據進行深度專業分析：

【數據概況】
- 新聞總數: {len(news_data)} 則
- 熱門關鍵字: {', '.join(hot_topics)}
- 負面情緒集中類別: {', '.join(negative_heavy_categories) if negative_heavy_categories else '無明顯集中'}
- 正面情緒集中類別: {', '.join(positive_heavy_categories) if positive_heavy_categories else '無明顯集中'}

【各類別情緒分析】
{json.dumps(category_mood, ensure_ascii=False, indent=2)}

請提供專業的多維度分析，包含：

🔍 **結構性變化分析** (6個月-2年影響)
- 從新聞趨勢識別產業根本性轉變
- 政策面、技術面、資金面的結構影響
- 對台灣經濟體質的長期意義

🌍 **全球連動效應分析** (3-12個月影響)  
- 國際事件對台股、房市、匯率的間接影響
- 供應鏈、貿易、資金流動的連動關係
- 地緣政治對投資環境的潛在衝擊

💰 **資金流向預測** (1-6個月影響)
- 基於情緒和趨勢判斷熱錢流向
- 受益資產類別和投資標的推測  
- 避險需求和資產輪動可能性

⚠️ **風險預警系統** (即時-3個月影響)
- 從負面新聞集中度識別隱藏風險
- 市場過度樂觀或悲觀的警示
- 可能的黑天鵝事件和系統性風險

🎯 **具體投資策略建議**
- 3個短期操作方向 (1-3個月)
- 2個中期布局建議 (3-12個月) 
- 1個長期投資主題 (1-3年)

請用繁體中文回答，每個分析點都要有具體的邏輯推理和數據支撐。避免空泛建議，提供可執行的投資洞察。

舉例說明：如果川普關稅政策是熱門話題，請分析其對台積電、鴻海等台股的具體影響路徑，以及對新台幣匯率、債券市場的連鎖反應。
"""
        
        response = groq_client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model="llama-3.1-8b-instant",
            temperature=0.3,
            max_tokens=2000
        )
        
        return response.choices[0].message.content
        
    except Exception as e:
        return f"⌚ AI 深度分析失敗: {str(e)}"

def fetch_all_financial_news():
    """抓取所有理財相關新聞"""
    all_news = []
    
    search_queries = [
        "理財 台灣",
        "投資 股市 台股",
        "房地產 房價 台灣",
        "保險 理財規劃",
        "基金 ETF 投資",
        "銀行 利率 存款",
        "經濟 景氣 台灣",
        "退休規劃 理財"
    ]
    
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    for i, query in enumerate(search_queries):
        status_text.text(f"正在搜尋: {query}")
        news_results = search_financial_news(query, 15)
        
        for news in news_results:
            title = news.get('title', '')
            snippet = news.get('snippet', '')
            link = news.get('link', '')
            source = news.get('source', '')
            date = news.get('date', '')
            
            categories = categorize_news(title, snippet)
            
            news_item = {
                'title': title,
                'snippet': snippet,
                'link': link,
                'source': source,
                'date': date,
                'categories': categories,
                'fetch_time': datetime.now()
            }
            
            all_news.append(news_item)
        
        progress_bar.progress((i + 1) / len(search_queries))
        time.sleep(0.1)
    
    progress_bar.empty()
    status_text.empty()
    
    # 去重複
    unique_news = []
    seen_titles = set()
    
    for news in all_news:
        if news['title'] not in seen_titles:
            unique_news.append(news)
            seen_titles.add(news['title'])
    
    return unique_news[:100] if len(unique_news) > 100 else unique_news

def display_news_card(news_item):
    """顯示單則新聞卡片"""
    with st.container():
        if news_item.get('link'):
            st.markdown(f"**[{news_item['title']}]({news_item['link']})**")
        else:
            st.markdown(f"**{news_item['title']}**")
        
        if news_item.get('snippet'):
            st.write(news_item['snippet'])
        
        info_parts = []
        if news_item.get('source'):
            info_parts.append(f"📰 {news_item['source']}")
        if news_item.get('date'):
            info_parts.append(f"📅 {news_item['date']}")
        if news_item.get('categories'):
            categories_str = " | ".join([f"#{cat}" for cat in news_item['categories']])
            info_parts.append(categories_str)
        
        if info_parts:
            st.caption(" • ".join(info_parts))
        
        st.divider()

# ============== 主程式 ==============

# 主標題
st.title("🧠 智慧理財新聞分析中心")
st.markdown("**從資料 → 資訊 → 智慧** 的理財新聞分析平台")

# 側邊欄控制
with st.sidebar:
    st.header("🔧 分析設定")
    
    # API Key 檢查
    col1, col2 = st.columns(2)
    with col1:
        if SERPER_API_KEY:
            st.success("✅ Serper")
        else:
            st.error("❌ Serper")
    
    with col2:
        if GROQ_AVAILABLE and GROQ_API_KEY:
            st.success("✅ Groq")
        else:
            st.error("❌ Groq")
    
    if not SERPER_API_KEY or not (GROQ_AVAILABLE and GROQ_API_KEY):
        st.info("""
        請在 .env 檔案加入：
        ```
        SERPER_API_KEY=your_key
        GROQ_API_KEY=your_key
        ```
        """)
    
    st.markdown("---")
    
    # 分析模式選擇
    st.subheader("📊 分析模式")
    analysis_modes = st.multiselect(
        "選擇分析功能",
        ["關鍵字頻率", "情緒分析", "熱力圖", "AI趨勢分析", "ASCII圖表"],
        default=["關鍵字頻率", "情緒分析", "AI趨勢分析"]
    )
    
    # 新聞分類篩選
    st.subheader("📂 新聞分類")
    all_categories = ['投資', '股市', '房地產', '保險', '銀行', '經濟', '科技', '能源', '匯率', '理財', '其他']
    
    selected_categories = st.multiselect(
        "選擇感興趣的分類",
        all_categories,
        default=st.session_state.selected_categories,
        key="category_filter"
    )
    
    st.session_state.selected_categories = selected_categories
    
    st.markdown("---")
    
    # 更新控制
    st.subheader("🔄 資料更新")
    
    if st.session_state.last_update:
        st.write(f"上次更新: {st.session_state.last_update.strftime('%Y-%m-%d %H:%M')}")
    else:
        st.write("尚未更新資料")
    
    if st.button("🔄 更新新聞", use_container_width=True, disabled=not SERPER_API_KEY):
        if SERPER_API_KEY:
            with st.spinner("正在搜尋最新理財新聞..."):
                st.session_state.news_data = fetch_all_financial_news()
                st.session_state.last_update = datetime.now()
                st.session_state.ai_analysis = None
                st.success(f"✅ 已更新 {len(st.session_state.news_data)} 則新聞")
                st.rerun()
    
    # AI 分析按鈕
    if st.button("🤖 AI 深度趨勢分析", use_container_width=True, 
                disabled=not (GROQ_AVAILABLE and GROQ_API_KEY and st.session_state.news_data)):
        if st.session_state.news_data:
            with st.spinner("AI 正在進行深度趨勢分析...這可能需要30秒"):
                st.session_state.ai_analysis = enhanced_ai_analyze_trends(st.session_state.news_data)
                st.success("✅ 深度分析完成")
                st.rerun()
        else:
            st.error("請先載入新聞資料")

# 主要內容區域
if not st.session_state.news_data:
    st.info("👆 請點擊側邊欄的「更新新聞」按鈕來載入最新理財新聞")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        ### 📊 資料分析
        - 關鍵字頻率統計
        - 新聞分類統計
        - 時間趨勢分析
        - 來源分佈分析
        """)
    
    with col2:
        st.markdown("""
        ### 📈 資訊視覺化
        - 熱力圖分析
        - 情緒分析圖表
        - 趨勢圖表
        - ASCII 圖表
        """)
    
    with col3:
        st.markdown("""
        ### 🤖 AI 智慧分析
        - 市場趨勢預測
        - 投資機會識別
        - 風險警示
        - 理財建議
        """)

else:
    # 篩選新聞
    filtered_news = []
    
    if selected_categories:
        for news in st.session_state.news_data:
            if any(cat in news.get('categories', []) for cat in selected_categories):
                filtered_news.append(news)
    else:
        filtered_news = st.session_state.news_data
    
    # AI 智慧分析結果
    if "AI趨勢分析" in analysis_modes and st.session_state.ai_analysis:
        st.subheader("🧠 AI 深度趨勢分析報告")
        
        with st.container():
            st.markdown(f"""
            <div style="background-color: #f0f8ff; padding: 25px; border-radius: 15px; border-left: 8px solid #1f77b4;">
            <h4>🎯 結構性趨勢洞察</h4>
            {st.session_state.ai_analysis.replace(chr(10), '<br>')}
            </div>
            """, unsafe_allow_html=True)
    
    # 關鍵字頻率分析 - 修正版本
    if "關鍵字頻率" in analysis_modes:
        st.subheader("🔍 關鍵字頻率分析")
        
        keyword_freq = extract_keywords(filtered_news)
        
        if keyword_freq:
            col1, col2 = st.columns([2, 1])
            
            with col1:
                # 修正：使用安全的字典切片
                df_keywords = pd.DataFrame(
                    list(safe_dict_slice(keyword_freq, 0, 15).items()),
                    columns=['關鍵字', '頻率']
                )
                
                fig_keywords = px.bar(df_keywords, x='頻率', y='關鍵字', 
                                    orientation='h', 
                                    title="熱門關鍵字排行")
                fig_keywords.update_layout(height=500)
                st.plotly_chart(fig_keywords, use_container_width=True)
            
            with col2:
                st.markdown("**🏷️ 關鍵字標籤雲**")
                
                # 修正：使用安全的字典切片
                top_10_keywords = safe_dict_slice(keyword_freq, 0, 10)
                max_freq = max(keyword_freq.values()) if keyword_freq else 1
                
                for i, (keyword, freq) in enumerate(top_10_keywords.items()):
                    size = int(freq / max_freq * 4) + 1
                    emoji = "🔥" if i < 3 else "📈" if i < 6 else "📊"
                    st.markdown(f"{emoji} **{keyword}** ({freq})")
        
        # ASCII 關鍵字趨勢圖 - 修正版本
        if "ASCII圖表" in analysis_modes and keyword_freq:
            st.markdown("**📊 ASCII 關鍵字頻率圖**")
            top_keywords = safe_dict_slice(keyword_freq, 0, 8)
            ascii_chart = create_ascii_trend_chart(top_keywords, "關鍵字頻率")
            st.code(ascii_chart, language="text")
    
    # 情緒分析
    if "情緒分析" in analysis_modes:
        st.subheader("😊 市場情緒分析")
        
        sentiment_data = analyze_sentiment(filtered_news)
        
        col1, col2 = st.columns(2)
        
        with col1:
            sentiment_counts = Counter([item['sentiment'] for item in sentiment_data])
            
            fig_sentiment = px.pie(
                values=list(sentiment_counts.values()),
                names=list(sentiment_counts.keys()),
                title="整體市場情緒分佈",
                color_discrete_map={
                    '正面': '#00C851',
                    '負面': '#ff4444',
                    '中性': '#ffbb33'
                }
            )
            st.plotly_chart(fig_sentiment, use_container_width=True)
        
        with col2:
            category_sentiment = defaultdict(list)
            for item in sentiment_data:
                for cat in item.get('categories', []):
                    category_sentiment[cat].append(item['sentiment'])
            
            sentiment_matrix = []
            for cat, sentiments in category_sentiment.items():
                pos = sentiments.count('正面')
                neg = sentiments.count('負面')
                neu = sentiments.count('中性')
                total = len(sentiments)
                
                if total > 0:
                    sentiment_matrix.append({
                        '類別': cat,
                        '正面': pos/total*100,
                        '負面': neg/total*100,
                        '中性': neu/total*100
                    })
            
            if sentiment_matrix:
                df_sentiment = pd.DataFrame(sentiment_matrix)
                
                fig_cat_sentiment = px.bar(
                    df_sentiment, 
                    x='類別', 
                    y=['正面', '負面', '中性'],
                    title="各類別情緒分析",
                    barmode='stack',
                    color_discrete_map={
                        '正面': '#00C851',
                        '負面': '#ff4444', 
                        '中性': '#ffbb33'
                    }
                )
                st.plotly_chart(fig_cat_sentiment, use_container_width=True)
    
    # 熱力圖分析
    if "熱力圖" in analysis_modes:
        st.subheader("🔥 新聞熱力圖分析")
        
        heatmap_data = create_heatmap_data(filtered_news)
        
        if heatmap_data:
            categories = list(heatmap_data.keys())
            dates = set()
            for cat_data in heatmap_data.values():
                dates.update(cat_data.keys())
            dates = sorted(dates)
            
            matrix = []
            for cat in categories:
                row = []
                for date in dates:
                    row.append(heatmap_data[cat].get(date, 0))
                matrix.append(row)
            
            try:
                fig, ax = plt.subplots(figsize=(12, 8))
                im = ax.imshow(matrix, cmap='YlOrRd', aspect='auto')
                
                ax.set_xticks(range(len(dates)))
                ax.set_yticks(range(len(categories)))
                ax.set_xticklabels(dates, rotation=45)
                ax.set_yticklabels(categories)
                
                for i in range(len(categories)):
                    for j in range(len(dates)):
                        text = ax.text(j, i, matrix[i][j], ha="center", va="center", color="black")
                
                ax.set_title("新聞類別 vs 時間熱力圖")
                plt.colorbar(im)
                plt.tight_layout()
                st.pyplot(fig)
            except ImportError:
                st.info("請安裝 matplotlib 以顯示熱力圖")
    
    # 新聞統計儀表板
    st.subheader("📊 新聞統計儀表板")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("總新聞數", len(st.session_state.news_data))
    
    with col2:
        st.metric("篩選後數量", len(filtered_news))
    
    with col3:
        all_categories_count = []
        for news in filtered_news:
            all_categories_count.extend(news.get('categories', []))
        
        if all_categories_count:
            most_common_cat = Counter(all_categories_count).most_common(1)[0]
            st.metric("熱門分類", f"{most_common_cat[0]}", f"{most_common_cat[1]}則")
        else:
            st.metric("熱門分類", "無")
    
    with col4:
        if st.session_state.last_update:
            hours_ago = (datetime.now() - st.session_state.last_update).total_seconds() / 3600
            st.metric("資料時效", f"{hours_ago:.1f} 小時前")
    
    # 新聞來源分析
    st.subheader("📰 新聞來源分析")
    
    source_counts = Counter([news.get('source', '') for news in filtered_news if news.get('source')])
    
    if source_counts:
        col1, col2 = st.columns(2)
        
        with col1:
            top_sources = safe_dict_slice(dict(source_counts.most_common()), 0, 10)
            df_sources = pd.DataFrame(list(top_sources.items()), 
                                    columns=['新聞來源', '新聞數量'])
            
            fig_sources = px.bar(df_sources, x='新聞數量', y='新聞來源', 
                               orientation='h', title="新聞來源排行")
            st.plotly_chart(fig_sources, use_container_width=True)
        
        with col2:
            if "ASCII圖表" in analysis_modes:
                st.markdown("**📊 ASCII 來源統計圖**")
                ascii_sources = create_ascii_trend_chart(top_sources, "新聞來源統計")
                st.code(ascii_sources, language="text")
    
    # AI 精選新聞 - 完全修正版本
    if filtered_news:
        st.subheader("🎲 AI 精選新聞")
        
        # 確保所需變數都已定義
        keyword_freq = extract_keywords(filtered_news) if filtered_news else {}
        sentiment_data = analyze_sentiment(filtered_news) if filtered_news else []
        
        # 計算新聞重要度分數
        news_scores = []
        
        for i, news in enumerate(filtered_news):
            score = 0
            text = f"{news.get('title', '')} {news.get('snippet', '')}".lower()
            
            # 基於關鍵字頻率計分
            if keyword_freq:
                for keyword, freq in keyword_freq.items():
                    if keyword.lower() in text:
                        score += freq
            
            # 基於情緒計分
            if i < len(sentiment_data):
                sentiment = sentiment_data[i].get('sentiment', '中性')
                if sentiment == '正面':
                    score += 5
                elif sentiment == '負面':
                    score += 7  # 負面新聞通常更重要
                else:
                    score += 2
            
            # 標題長度影響
            title_bonus = min(len(news.get('title', '')) / 20, 3)
            score += title_bonus
            
            news_scores.append((news, score))
        
        # 排序並選取前5則
        top_news = sorted(news_scores, key=lambda x: x[1], reverse=True)[:5]
        
        for i, (news, score) in enumerate(top_news, 1):
            with st.expander(f"📰 AI精選 {i} - 重要度: {score:.1f}分", expanded=False):
                display_news_card(news)
                
                # 顯示為什麼這則新聞重要 - 完全修正版本
                importance_reasons = []
                text = f"{news.get('title', '')} {news.get('snippet', '')}".lower()
                
                # 修正：檢查包含的重要關鍵字 - 這是原本第747行的錯誤位置
                if keyword_freq:
                    important_keywords = [k for k in safe_keys_slice(keyword_freq, 0, 5) if k.lower() in text]
                    if important_keywords:
                        importance_reasons.append(f"包含熱門關鍵字: {', '.join(important_keywords)}")
                
                # 檢查情緒強度
                if i-1 < len(sentiment_data):
                    sent_info = sentiment_data[i-1]
                    if sent_info.get('score', 0) > 2:
                        importance_reasons.append(f"強烈{sent_info.get('sentiment', '中性')}情緒")
                
                if importance_reasons:
                    st.caption("🔍 重要原因: " + " | ".join(importance_reasons))
    
    # 完整新聞列表
    with st.expander("📋 查看所有新聞列表", expanded=False):
        # 排序選項
        sort_option = st.selectbox(
            "排序方式",
            ["重要度", "最新", "來源", "分類"],
            key="sort_news"
        )
        
        # 根據排序選項處理
        if sort_option == "重要度":
            if 'news_scores' in locals():
                sorted_news = [news for news, score in sorted(news_scores, key=lambda x: x[1], reverse=True)]
            else:
                sorted_news = filtered_news
        elif sort_option == "最新":
            sorted_news = sorted(filtered_news, key=lambda x: x.get('fetch_time', datetime.now()), reverse=True)
        elif sort_option == "來源":
            sorted_news = sorted(filtered_news, key=lambda x: x.get('source', ''))
        else:  # 分類
            sorted_news = sorted(filtered_news, key=lambda x: x.get('categories', [''])[0] if x.get('categories') else '')
        
        # 分頁顯示
        news_per_page = 10
        total_pages = (len(sorted_news) + news_per_page - 1) // news_per_page
        
        if total_pages > 1:
            page = st.selectbox(f"頁面 (共 {total_pages} 頁)", range(1, total_pages + 1))
            start_idx = (page - 1) * news_per_page
            end_idx = start_idx + news_per_page
            page_news = sorted_news[start_idx:end_idx]
        else:
            page_news = sorted_news
        
        # 顯示新聞
        for news in page_news:
            display_news_card(news)

# 智慧洞察總結 - 修正版本
if st.session_state.news_data and len(analysis_modes) > 0:
    st.markdown("---")
    st.subheader("🧠 智慧洞察總結")
    
    # 自動生成洞察
    insights = []
    
    if "關鍵字頻率" in analysis_modes:
        keyword_freq = extract_keywords(filtered_news)
        if keyword_freq:
            # 修正：安全地獲取第一個關鍵字
            top_keyword = safe_get_first_key(keyword_freq)
            if top_keyword:
                insights.append(f"🔍 **最熱門關鍵字**: {top_keyword} (出現 {keyword_freq[top_keyword]} 次)")
    
    if "情緒分析" in analysis_modes:
        sentiment_data = analyze_sentiment(filtered_news)
        if sentiment_data:
            sentiment_counts = Counter([item['sentiment'] for item in sentiment_data])
            if sentiment_counts:
                dominant_sentiment = max(sentiment_counts.keys(), key=lambda x: sentiment_counts[x])
                sentiment_pct = sentiment_counts[dominant_sentiment] / len(sentiment_data) * 100
                insights.append(f"😊 **市場情緒**: {dominant_sentiment} ({sentiment_pct:.1f}%)")
    
    # 新聞數量趨勢
    category_counts = Counter()
    for news in filtered_news:
        for cat in news.get('categories', []):
            category_counts[cat] += 1
    
    if category_counts:
        top_category = category_counts.most_common(1)[0]
        insights.append(f"📂 **最活躍類別**: {top_category[0]} ({top_category[1]} 則新聞)")
    
    # 時間分析
    if st.session_state.last_update:
        update_time = st.session_state.last_update.strftime('%H:%M')
        insights.append(f"⏰ **資料更新**: {update_time}，共分析 {len(filtered_news)} 則新聞")
    
    # 顯示洞察
    for insight in insights:
        st.markdown(f"• {insight}")
    
    # ASCII 總覽圖表 - 修正版本
    if "ASCII圖表" in analysis_modes:
        st.markdown("**📊 市場總覽 ASCII 儀表板**")
        
        # 創建綜合數據 - 修正版本
        dashboard_data = {}
        
        # 修正：安全地處理關鍵字
        if 'keyword_freq' in locals() and keyword_freq:
            top_keywords_dict = safe_dict_slice(keyword_freq, 0, 5)
            dashboard_data.update(top_keywords_dict)
        
        if category_counts:
            for cat, count in category_counts.most_common(3):
                dashboard_data[f"{cat}類"] = count
        
        if dashboard_data:
            ascii_dashboard = create_ascii_trend_chart(dashboard_data, "理財市場熱度儀表板")
            st.code(ascii_dashboard, language="text")

# 專業分析報告下載
if st.session_state.news_data:
    st.markdown("---")
    st.subheader("📄 分析報告下載")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📊 下載統計報告", use_container_width=True):
            # 生成統計報告
            keyword_freq = extract_keywords(filtered_news)
            sentiment_data = analyze_sentiment(filtered_news)
            
            report_data = {
                "分析時間": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                "新聞總數": len(st.session_state.news_data),
                "篩選後數量": len(filtered_news),
                "關鍵字分析": keyword_freq,
                "情緒分析": dict(Counter([item['sentiment'] for item in sentiment_data])),
                "分類統計": dict(Counter([cat for news in filtered_news for cat in news.get('categories', [])]))
            }
            
            report_json = json.dumps(report_data, ensure_ascii=False, indent=2)
            st.download_button(
                "下載 JSON 格式",
                report_json.encode('utf-8'),
                file_name=f"理財新聞分析報告_{datetime.now().strftime('%Y%m%d_%H%M')}.json",
                mime="application/json"
            )
    
    with col2:
        if st.button("🤖 下載 AI 分析", use_container_width=True):
            if st.session_state.ai_analysis:
                ai_report = f"""
=== 理財新聞 AI 智慧分析報告 ===
分析時間: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
資料範圍: {len(filtered_news)} 則新聞

{st.session_state.ai_analysis}

=== 技術說明 ===
本報告由 Groq AI 基於 Llama 3.1 模型分析生成
資料來源: Serper API 搜尋台灣理財新聞
"""
                st.download_button(
                    "下載 TXT 格式",
                    ai_report.encode('utf-8'),
                    file_name=f"AI分析報告_{datetime.now().strftime('%Y%m%d_%H%M')}.txt",
                    mime="text/plain"
                )
            else:
                st.info("請先執行 AI 趨勢分析")
    
    with col3:
        if st.button("📈 下載原始數據", use_container_width=True):
            # 準備 CSV 數據
            csv_data = []
            for news in filtered_news:
                csv_data.append({
                    '標題': news.get('title', ''),
                    '摘要': news.get('snippet', ''),
                    '來源': news.get('source', ''),
                    '日期': news.get('date', ''),
                    '分類': ', '.join(news.get('categories', [])),
                    '連結': news.get('link', ''),
                    '抓取時間': news.get('fetch_time', datetime.now()).strftime('%Y-%m-%d %H:%M:%S')
                })
            
            df_csv = pd.DataFrame(csv_data)
            csv_string = df_csv.to_csv(index=False, encoding='utf-8-sig')
            
            st.download_button(
                "下載 CSV 格式",
                csv_string.encode('utf-8-sig'),
                file_name=f"理財新聞原始數據_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
                mime="text/csv"
            )

# 使用說明
with st.expander("📖 使用說明", expanded=False):
    st.markdown("""
    ### 🎯 功能說明
    
    **📊 資料層面 (Data)**
    - 使用 Serper API 搜尋最新理財新聞
    - 自動分類和去重複處理
    - 多維度資料收集和整理
    
    **📈 資訊層面 (Information)**  
    - 關鍵字頻率分析和排行
    - 市場情緒分析（正面/負面/中性）
    - 新聞來源統計和熱力圖
    - ASCII 圖表視覺化
    
    **🧠 智慧層面 (Intelligence)**
    - Groq AI 驅動的趨勢分析
    - 智慧新聞推薦排序
    - 市場洞察自動生成
    - 投資建議和風險提示
    
    ### 🔧 操作步驟
    1. 確保 `.env` 檔案包含 API Keys
    2. 點擊「更新新聞」載入資料
    3. 選擇分析功能和類別篩選
    4. 點擊「AI 趨勢分析」獲得智慧洞察
    5. 下載分析報告供後續使用
    
    ### 📋 API 需求
    - **Serper API**: 免費額度 2500 次/月
    - **Groq API**: 免費額度每日限制
    """)

# 底部導航
st.markdown("---")
col1, col2, col3 = st.columns(3)

with col1:
    if st.button("⬅️ 返回綜合報表", use_container_width=True):
        st.switch_page("pages/11_綜合報表.py")

with col2:
    if st.button("🏠 返回首頁", use_container_width=True):
        st.switch_page("main.py")

with col3:
    if st.button("➡️ 蒙地卡羅模擬", use_container_width=True):
        st.switch_page("pages/15_蒙地卡羅模擬.py")

# 自動刷新提示
if st.session_state.last_update:
    hours_since_update = (datetime.now() - st.session_state.last_update).total_seconds() / 3600
    if hours_since_update > 6:  # 超過6小時提示更新
        st.warning("💡 資料已超過 6 小時，建議重新更新以獲得最新分析結果")