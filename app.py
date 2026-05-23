import streamlit as st
import pandas as pd
import duckdb
import plotly.graph_objects as go

# =========================================================
# CẤU HÌNH TRANG
# =========================================================

st.set_page_config(
    page_title="PLX Investment Analysis",
    layout="wide"
)

# =========================================================
# HỆ MÀU
# =========================================================

PRIMARY_BLUE = "#2F5D8C"
SECONDARY_BLUE = "#5C80BC"

POSITIVE_COLOR = "#2E8B57"
NEGATIVE_COLOR = "#C44536"

LIGHT_GREEN = "rgba(46,139,87,0.12)"
LIGHT_RED = "rgba(196,69,54,0.12)"

NEUTRAL_GREY = "#5E6472"

BACKGROUND = "#F5F3EF"

# =========================================================
# CSS
# =========================================================

st.markdown("""
<style>

html, body, [class*="css"]  {
    font-family: "Georgia", serif;
    background-color: #f5f3ef;
    color: #2b2b2b;
}

.main {
    background-color: #f5f3ef;
}

.block-container {

    background:
        linear-gradient(
            rgba(255,255,255,0.95),
            rgba(255,255,255,0.95)
        );

    padding: 2rem;

    border-radius: 18px;
}

h1 {
    color: #1d3557;
    font-weight: 700;
}

h2, h3 {
    color: #2f5d8c;
}

div[data-testid="metric-container"] {

    background: rgba(255,255,255,0.85);

    border: 1px solid #d7d7d7;

    padding: 18px;

    border-radius: 14px;

    box-shadow:
        2px 2px 8px rgba(0,0,0,0.08);
}

.stButton button {

    border-radius: 10px;

    border: 1px solid #2f5d8c;

    background-color: #edf2f7;

    color: #1d3557;

    font-weight: 600;
}

.stButton button:hover {

    background-color: #2f5d8c;

    color: white;
}

.stDownloadButton button {

    border-radius: 10px;

    background-color: #1d3557;

    color: white;

    border: none;
}

</style>
""", unsafe_allow_html=True)

# =========================================================
# HEADER
# =========================================================

st.title("Dashboard Phân Tích Đầu Tư PLX")

st.markdown("""
Dashboard hỗ trợ:
- Theo dõi xu hướng giá cổ phiếu PLX
- Quan sát vận động quanh MA30
- Đọc xu hướng ngắn hạn trực quan hơn
- Hỗ trợ người mới tiếp cận dữ liệu tài chính
""")

# =========================================================
# HƯỚNG DẪN CHUNG
# =========================================================

with st.expander("Hướng dẫn sử dụng dashboard"):

    st.markdown("""
## Cách đọc dashboard

### 1. Giá đóng cửa
- Là giá kết thúc giao dịch mỗi ngày

### 2. MA30
- Là giá trung bình 30 ngày gần nhất
- Dùng để đánh giá xu hướng ngắn và trung hạn

### 3. Ý nghĩa cơ bản
- Giá nằm trên MA30 → xu hướng thường tích cực hơn
- Giá nằm dưới MA30 → xu hướng thường yếu hơn

### 4. Màu sắc
- Xanh → tích cực / tăng
- Đỏ → tiêu cực / giảm

---

## Cách tương tác với biểu đồ

### Zoom biểu đồ
- Lăn chuột để zoom

### Di chuyển biểu đồ
- Giữ chuột và kéo biểu đồ

### Chọn giai đoạn thời gian
- Dùng thanh timeline phía dưới chart

### Xem nhanh các giai đoạn
- Bấm:
  - 1M
  - 3M
  - 6M
  - 1Y
  - All

### Reset biểu đồ
- Double click vào biểu đồ

### Ẩn/hiện dữ liệu
- Click vào tên dữ liệu trong legend
""")

# =========================================================
# UPLOAD FILE
# =========================================================

uploaded_file = st.file_uploader(
    "Upload file Excel",
    type=["xlsx"]
)

# =========================================================
# MAIN APP
# =========================================================

if uploaded_file:

    # =====================================================
    # LOAD DATA
    # =====================================================

    try:

        price_df = pd.read_excel(
            uploaded_file,
            sheet_name="Lịch sử giá"
        )

        ma30_df = pd.read_excel(
            uploaded_file,
            sheet_name="Giá trung bình (30 ngày)"
        )

    except Exception as e:

        st.error(f"Lỗi đọc file Excel: {e}")

        st.stop()

    # =====================================================
    # XỬ LÝ DỮ LIỆU
    # =====================================================

    price_df["Ngày"] = pd.to_datetime(
        price_df["Ngày"]
    )

    ma30_df["Ngày"] = pd.to_datetime(
        ma30_df["Ngày"]
    )

    price_df = price_df.sort_values(
        "Ngày"
    )

    ma30_df = ma30_df.sort_values(
        "Ngày"
    )

    # =====================================================
    # TỰ ĐỘNG NHẬN DIỆN CỘT
    # =====================================================

    close_col = None
    volume_col = None
    change_col = None
    ma30_col = None

    for col in price_df.columns:

        lower = str(col).lower()

        if (
            "đóng cửa" in lower
            or "close" in lower
        ):
            close_col = col

        if (
            "khối lượng" in lower
            or "volume" in lower
        ):
            volume_col = col

        if (
            "%" in lower
            or "thay đổi" in lower
        ):
            change_col = col

    for col in ma30_df.columns:

        if "30" in str(col):

            ma30_col = col
            break

    ma30_df = ma30_df.rename(
        columns={
            ma30_col: "MA30"
        }
    )

    # =====================================================
    # GỘP DỮ LIỆU
    # =====================================================

    df = pd.merge(
        price_df,
        ma30_df[["Ngày", "MA30"]],
        on="Ngày",
        how="left"
    )

    # =====================================================
    # DUCKDB
    # =====================================================

    con = duckdb.connect()

    con.register("plx", df)

    # =====================================================
    # NÚT ĐIỀU HƯỚNG NHANH
    # =====================================================

    st.subheader("Điều Hướng Nhanh")

    q1, q2, q3, q4, q5 = st.columns(5)

    latest_date = df["Ngày"].max()

    if "selected_date" not in st.session_state:

        st.session_state.selected_date = latest_date

    if q1.button("Hôm Nay"):

        st.session_state.selected_date = latest_date

    if q2.button("1 Tháng Trước"):

        st.session_state.selected_date = (
            latest_date - pd.Timedelta(days=30)
        )

    if q3.button("3 Tháng Trước"):

        st.session_state.selected_date = (
            latest_date - pd.Timedelta(days=90)
        )

    if q4.button("Từ Đầu Năm"):

        st.session_state.selected_date = pd.Timestamp(
            year=latest_date.year,
            month=1,
            day=1
        )

    if q5.button("Toàn Bộ"):

        st.session_state.selected_date = (
            df["Ngày"].min()
        )

    selected_date = st.session_state.selected_date

    # =====================================================
    # DỮ LIỆU TẠI THỜI ĐIỂM CHỌN
    # =====================================================

    selected_row = df[
        df["Ngày"] <= selected_date
    ].iloc[-1]

    selected_price = selected_row[close_col]

    selected_ma30 = selected_row["MA30"]

    selected_gap = (
        selected_price
        - selected_ma30
    )

    selected_gap_pct = (
        selected_gap
        / selected_ma30
    ) * 100

    # =====================================================
    # TRẠNG THÁI THỊ TRƯỜNG
    # =====================================================

    if selected_gap_pct > 3:

        market_condition = "Xu Hướng Tích Cực"

        condition_color = POSITIVE_COLOR

        condition_text = """
        Giá đang nằm khá cao so với MA30.
        Xu hướng ngắn hạn hiện tích cực hơn.
        """

    elif selected_gap_pct < -3:

        market_condition = "Xu Hướng Yếu"

        condition_color = NEGATIVE_COLOR

        condition_text = """
        Giá đang nằm thấp hơn đáng kể so với MA30.
        Xu hướng hiện tương đối yếu.
        """

    else:

        market_condition = "Xu Hướng Trung Tính"

        condition_color = NEUTRAL_GREY

        condition_text = """
        Giá đang vận động gần MA30.
        Xu hướng hiện chưa quá rõ ràng.
        """

    # =====================================================
    # THẺ TRẠNG THÁI THỊ TRƯỜNG
    # =====================================================

    st.markdown(f"""
<div style="
padding:24px;
border-radius:16px;
background:{condition_color};
color:white;
margin-bottom:20px;
">

<h2 style="color:white;">
Trạng Thái Thị Trường
</h2>

<h3 style="color:white;">
{market_condition}
</h3>

<p style="font-size:16px;">
{condition_text}
</p>

</div>
""", unsafe_allow_html=True)

    # =====================================================
    # KPI
    # =====================================================

    st.subheader("Tổng Quan Nhanh")

    k1, k2, k3, k4 = st.columns(4)

    k1.metric(
        "Giá Tại Thời Điểm Chọn",
        round(selected_price, 2)
    )

    k2.metric(
        "MA30",
        round(selected_ma30, 2)
    )

    k3.metric(
        "Khoảng Cách So Với MA30",
        round(selected_gap, 2)
    )

    k4.metric(
        "% Chênh Lệch",
        f"{selected_gap_pct:.2f}%"
    )

    # =====================================================
    # BIỂU ĐỒ CHÍNH
    # =====================================================

    st.subheader("Xu Hướng Giá So Với MA30")

    fig = go.Figure()

    # GIÁ
    fig.add_trace(

        go.Scatter(

            x=df["Ngày"],

            y=df[close_col],

            mode="lines",

            name="Giá Đóng Cửa",

            line=dict(
                color=PRIMARY_BLUE,
                width=3
            )
        )
    )

    # MA30
    fig.add_trace(

        go.Scatter(

            x=df["Ngày"],

            y=df["MA30"],

            mode="lines",

            name="MA30",

            line=dict(
                color=SECONDARY_BLUE,
                width=4,
                dash="dash"
            )
        )
    )

    # VÙNG TÍCH CỰC
    fig.add_trace(

        go.Scatter(

            x=df["Ngày"],

            y=df["MA30"],

            fill=None,

            mode="lines",

            line_color="rgba(0,0,0,0)",

            showlegend=False
        )
    )

    fig.add_trace(

        go.Scatter(

            x=df["Ngày"],

            y=df[close_col],

            fill="tonexty",

            mode="lines",

            line_color="rgba(0,0,0,0)",

            fillcolor=LIGHT_GREEN,

            showlegend=False
        )
    )

    # VERTICAL MARKER
    fig.add_vline(

        x=selected_date,

        line_width=2,

        line_dash="dash",

        line_color=NEGATIVE_COLOR
    )

    # ANNOTATION
    fig.add_annotation(

        x=selected_date,

        y=max(df[close_col]),

        text="Mốc Phân Tích",

        showarrow=True,

        arrowhead=1
    )

    # LAYOUT
    fig.update_layout(

        height=750,

        template="plotly_white",

        paper_bgcolor=BACKGROUND,

        plot_bgcolor=BACKGROUND,

        hovermode="x unified",

        font=dict(
            family="Georgia"
        ),

        xaxis=dict(

            rangeslider=dict(
                visible=True
            ),

            rangeselector=dict(

                buttons=list([

                    dict(
                        count=30,
                        label="1M",
                        step="day",
                        stepmode="backward"
                    ),

                    dict(
                        count=90,
                        label="3M",
                        step="day",
                        stepmode="backward"
                    ),

                    dict(
                        count=180,
                        label="6M",
                        step="day",
                        stepmode="backward"
                    ),

                    dict(
                        count=365,
                        label="1Y",
                        step="day",
                        stepmode="backward"
                    ),

                    dict(
                        step="all",
                        label="All"
                    )
                ])
            )
        )
    )

    st.plotly_chart(

        fig,

        use_container_width=True,

        config={

            "scrollZoom": True,

            "displaylogo": False
        }
    )

    # =====================================================
    # BIỂU ĐỒ MA30
    # =====================================================

    st.subheader("Cấu Trúc Xu Hướng MA30")

    fig_ma = go.Figure()

    fig_ma.add_trace(

        go.Scatter(

            x=df["Ngày"],

            y=df["MA30"],

            fill="tozeroy",

            mode="lines",

            name="MA30",

            line=dict(
                color=SECONDARY_BLUE,
                width=4
            )
        )
    )

    fig_ma.add_vline(

        x=selected_date,

        line_width=2,

        line_dash="dash",

        line_color=NEGATIVE_COLOR
    )

    fig_ma.update_layout(

        height=500,

        template="plotly_white",

        paper_bgcolor=BACKGROUND,

        plot_bgcolor=BACKGROUND,

        hovermode="x unified",

        font=dict(
            family="Georgia"
        )
    )

    st.plotly_chart(

        fig_ma,

        use_container_width=True
    )

    # =====================================================
    # BIẾN ĐỘNG GIÁ
    # =====================================================

    if change_col is not None:

        st.subheader("Biến Động Giá Hàng Ngày")

        colors = [

            POSITIVE_COLOR
            if val >= 0
            else NEGATIVE_COLOR

            for val in df[change_col]
        ]

        fig_change = go.Figure()

        fig_change.add_trace(

            go.Bar(

                x=df["Ngày"],

                y=df[change_col],

                marker_color=colors,

                name="% Thay Đổi"
            )
        )

        fig_change.add_vline(

            x=selected_date,

            line_width=2,

            line_dash="dash",

            line_color=PRIMARY_BLUE
        )

        fig_change.update_layout(

            height=350,

            template="plotly_white",

            paper_bgcolor=BACKGROUND,

            plot_bgcolor=BACKGROUND,

            hovermode="x unified",

            font=dict(
                family="Georgia"
            )
        )

        st.plotly_chart(

            fig_change,

            use_container_width=True
        )

    # =====================================================
    # KHỐI LƯỢNG GIAO DỊCH
    # =====================================================

    if volume_col is not None:

        st.subheader("Hoạt Động Giao Dịch")

        volume_colors = [

            POSITIVE_COLOR
            if df.iloc[i][change_col] >= 0
            else NEGATIVE_COLOR

            for i in range(len(df))
        ]

        fig_vol = go.Figure()

        fig_vol.add_trace(

            go.Bar(

                x=df["Ngày"],

                y=df[volume_col],

                marker_color=volume_colors,

                opacity=0.8,

                name="Khối Lượng"
            )
        )

        fig_vol.add_vline(

            x=selected_date,

            line_width=2,

            line_dash="dash",

            line_color=PRIMARY_BLUE
        )

        fig_vol.update_layout(

            height=320,

            template="plotly_white",

            paper_bgcolor=BACKGROUND,

            plot_bgcolor=BACKGROUND,

            hovermode="x unified",

            font=dict(
                family="Georgia"
            )
        )

        st.plotly_chart(

            fig_vol,

            use_container_width=True
        )

    # =====================================================
    # TÓM TẮT TẠI THỜI ĐIỂM CHỌN
    # =====================================================

    st.subheader("Tóm Tắt Tại Mốc Phân Tích")

    if selected_price > selected_ma30:

        summary_text = """
        Tại thời điểm được chọn:
        - giá đang nằm trên MA30
        - xu hướng ngắn hạn tương đối tích cực
        - lực mua đang chiếm ưu thế hơn
        """

    else:

        summary_text = """
        Tại thời điểm được chọn:
        - giá đang nằm dưới MA30
        - xu hướng ngắn hạn tương đối yếu
        - thị trường đang thận trọng hơn
        """

    st.info(summary_text)

    # =====================================================
    # PHÂN TÍCH NHANH
    # =====================================================

    st.subheader("Diễn Giải Đầu Tư")

    if abs(selected_gap_pct) < 2:

        momentum_text = """
        Giá đang vận động gần MA30.

        Điều này thường phản ánh:
        - xu hướng chưa quá mạnh
        - thị trường đang tìm điểm cân bằng
        """

    elif abs(selected_gap_pct) < 5:

        momentum_text = """
        Khoảng cách với MA30 đang mở rộng.

        Điều này cho thấy:
        - xu hướng đang rõ hơn
        - động lượng đang cải thiện
        """

    else:

        momentum_text = """
        Giá đang cách xa MA30 đáng kể.

        Điều này thường phản ánh:
        - xu hướng hiện khá mạnh
        - thị trường đang vận động quyết liệt hơn
        """

    st.markdown(f"""
### Điều này có ý nghĩa gì?

{momentum_text}

---

### Lưu ý quan trọng

- MA30 giúp đánh giá xu hướng ngắn và trung hạn
- Giá nằm trên MA30 thường phản ánh xu hướng tích cực hơn
- Giá nằm dưới MA30 thường phản ánh xu hướng yếu hơn
- Khoảng cách với MA30 giúp đánh giá độ mạnh của xu hướng
- Khối lượng giao dịch cao thường phản ánh hoạt động giao dịch mạnh hơn
""")

    # =====================================================
    # EXPORT
    # =====================================================

    st.subheader("Xuất Dữ Liệu")

    csv = df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(

        "Download CSV",

        csv,

        "plx_analysis_export.csv",

        "text/csv"
    )

# =========================================================
# EMPTY STATE
# =========================================================

else:

    st.info(
        "Upload file Excel để bắt đầu phân tích"
    )