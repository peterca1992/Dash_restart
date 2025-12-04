#Dash用
import dash
import dash_html_components as html
import dash_bootstrap_components as dbc
import dash_core_components as dcc
from dash.dependencies import Input, Output
import dash_table

#畫圖用
import plotly as py
import plotly.graph_objs as go
from plotly.subplots import make_subplots


#資料處裡用
import pandas as pd
import numpy as np
from datetime import datetime

#其他
import yfinance as yf
from sklearn.linear_model import LinearRegression
import sys
sys.path.append('D:\\Python_code\\dash\\pj1')
#sys.path.append('/Users/peterca1992/Desktop/dash/pj1/')
#from def_function import ma_pos_tr, tab_liner_tr, bias_st_tr, tab_pos_rt
import def_function as deff
import data_get as dget
import talib
from talib import abstract


#app = dash.Dash(__name__) #原本的版本
app = dash.Dash(__name__, suppress_callback_exceptions=True) #開啟分頁用版本

app.title = "個股策略回測與基本分析"

#首頁
app.layout = html.Div([
    dcc.Location(id='url', refresh=False),
    html.Div(id='page-content')
])


#頁面網址連結設定   參考網址https://dash.plotly.com/urls
index_page = html.Div([
    dcc.Link('個股策略分析', href='/page-1'), 
    dcc.Link('個股資訊 - 技術指標', href='/page-2', style={"margin-left": "15px"}),
    
    html.Br(),
    
    dcc.Link('基本數據顯示 - 三大法人買賣超', href='/page-3'),
    dcc.Link('個股資訊 - 同業比較', href='/page-4', style={"margin-left": "15px"}),
    
    html.Br(),
    
    dcc.Link('即時數據顯示 - 台股熱力圖', href='/page-5'),
    #dcc.Link('個股資訊 - 同業比較', href='/page-4', style={"margin-left": "15px"}),
    
])


#%%
#第一分頁顯示
page_1_layout = html.Div([
    html.H1('個股策略分析'),
    # dcc.Dropdown(
    #     id='page-1-dropdown',
    #     options=[{'label': i, 'value': i} for i in ['LA', 'NYC', 'MTL']],
    #     value='LA'
    # ),
    # html.Div(id='page-1-content'),
    html.Br(),
    
    #網頁選單頁面
    dcc.Link('個股資訊 - 技術指標', href='/page-2'),
    dcc.Link('基本數據顯示 - 三大法人買賣超', href='/page-3', style={"margin-left": "15px"}),
    html.Br(),
    dcc.Link('個股資訊-同業比較', href='/page-4'),
    dcc.Link('即時數據顯示 - 台股熱力圖', href='/page-5', style={"margin-left": "15px"}),
    html.Br(),
    dcc.Link('回首頁', href='/'),
    
    html.Hr(),
        
    html.Br(),
    html.Br(),
    
    dbc.Container(
        
        [
            dbc.Input(id='input-search',
                      placeholder='請輸入股票代號',
                      type='text',
                      style={'width': '300px'},
                      debounce=True),
            
            html.Br(),
            
            dbc.Input(id='input-search2',
                      placeholder='請輸入起始日期: ex:2010-01-01',
                      type='text',
                      style={'width': '300px'},
                      debounce=True),
            
            dbc.Input(id='input-search3',
                      placeholder='請輸入結束日期: ex:2020-01-01',
                      type='text',
                      style={'width': '300px'},
                      debounce=True),
            
            html.Br(),
            
            
            html.Button(id='submit_button_state', n_clicks=0, children='GO'),
            
            html.Br(),
            html.Br(),
            
            
            html.Table(id='output-sharpe'), #顯示table
            #dash_table.DataTable(id='output-sharpe'), #顯示table    
        ],
    ),
    
    
    html.H1("收盤價", 
            style = {"fontSize":"12px", "color":"#FF9797"}
    ),
    dcc.Graph(id="time-series-chart-price"), #顯示plotly
    
    html.Br(),
    
    html.H1("策略損益比較", 
            style = {"fontSize":"12px", "color":"#FF9797"}
    ),
    dcc.Graph(id="time-series-chart-return"),
    
    html.Br(),
    
    html.H1("5線譜 部位", 
            style = {"fontSize":"12px", "color":"#FF9797"}
    ),
    dcc.Graph(id="time-series-chart-tab-pos"),
    
    html.Br(),
    
    html.H1("MA 部位", 
            style = {"fontSize":"12px", "color":"#FF9797"}
    ),
    dcc.Graph(id="time-series-chart-ma-pos"),
    
    html.Br(),
    
    html.H1("紅K 部位", 
            style = {"fontSize":"12px", "color":"#FF9797"}
    ),
    dcc.Graph(id="time-series-chart-rk-pos"),
])

# @app.callback(dash.dependencies.Output('page-1-content', 'children'),
#               [dash.dependencies.Input('page-1-dropdown', 'value')])
# def page_1_dropdown(value):
#     return 'You have selected "{}"'.format(value)

# value = '2330'
# sdate_value = "2018-01-01"
# edate_value = "2022-06-21"

#模型績效與損益
@app.callback(
    Output('output-sharpe', 'children'),
    Output("time-series-chart-price", "figure"),
    Output("time-series-chart-return", "figure"),
    Output("time-series-chart-tab-pos", "figure"),
    Output("time-series-chart-ma-pos", "figure"),
    Output("time-series-chart-rk-pos", "figure"),
    
    [Input('submit_button_state', 'n_clicks'),
     Input('input-search', 'value'),
     Input('input-search2', 'value'),
     Input('input-search3', 'value')]
)
def stock_price_table(submit_button_state, value, sdate_value, edate_value):

    #撈資料
    df_price = yf.download(value + ".TW", start = str(sdate_value), end = str(edate_value)).reset_index(drop = False)
    
    if(len(df_price) == 0):
        df_price = yf.download(value + ".TWO", start = str(sdate_value), end = str(edate_value)).reset_index(drop = False)
    
    #df_price = df_price[["Date", "Close", "Adj Close"]]
    
    
    #損益與策略
    ################ 方法一 MA 比較 ################
    #5ma
    ma_number1 = 5
    ma = df_price["Adj Close"].iloc[0:(ma_number1-1)].tolist()
    
    for i in range(ma_number1,len(df_price)+1):
        ma.append(df_price["Adj Close"].iloc[(i-ma_number1):i].mean())
        
    df_price[str(ma_number1) + "_ma"] = ma
    
    #22ma
    ma_number2 = 22
    ma = df_price["Adj Close"].iloc[0:(ma_number2-1)].tolist()
    
    for i in range(ma_number2,len(df_price)+1):
        ma.append(df_price["Adj Close"].iloc[(i-ma_number2):i].mean())
        
    df_price[str(ma_number2) + "_ma"] = ma
    
    #判斷函數    
    #df_price["ma_pos"] = df_price.apply(lambda x : deff.ma_pos_tr(x["Adj Close"], x[str(ma_number1) + "_ma"]), axis = 1)
    df_price["ma_pos"] = df_price.apply(lambda x : deff.ma_pos_tr(x["Adj Close"], x[str(ma_number1) + "_ma"], x[str(ma_number2) + "_ma"]), axis = 1)
    
    del i, ma
    
    
    ################ 方法二  五線譜 ################
    #5線譜
    df_price["x"] = df_price.index + 1
    
    df_price = deff.tab_liner_tr(df_price) #beta
    df_price["yhat"] = df_price["Beta"] * df_price["x"] + df_price["Alpha"]
    
    df_price["std"] = deff.bias_st_tr(df_price) #標準差
    
    #五線
    df_price["y2"] = df_price["yhat"] + 2*df_price["std"]
    df_price["y1"] = df_price["yhat"] + df_price["std"]
    df_price["ny1"] = df_price["yhat"] - df_price["std"]
    df_price["ny2"] = df_price["yhat"] - 2*df_price["std"]
    
    #調整前一年
    df_price_yhat252 = df_price["Beta"].iloc[252] * df_price["x"].iloc[0:252] + df_price["Alpha"].iloc[252]
    df_price_bias252 = df_price["Adj Close"].iloc[0:252] - df_price_yhat252
    df_price_std252 = df_price_bias252.std()
    
    df_price["yhat"].iloc[0:252] = df_price_yhat252
    df_price["y2"].iloc[0:252] = df_price["yhat"].iloc[0:252] + 2 * df_price_std252
    df_price["y1"].iloc[0:252] = df_price["yhat"].iloc[0:252] + 1 * df_price_std252
    df_price["ny1"].iloc[0:252] = df_price["yhat"].iloc[0:252] - 1 * df_price_std252
    df_price["ny2"].iloc[0:252] = df_price["yhat"].iloc[0:252] - 2 * df_price_std252
    

    #pos
    pos = df_price.apply(lambda x : deff.tab_pos_rt(x["Adj Close"], x["y2"], x["y1"], x["yhat"], x["ny1"], x["ny2"]), axis = 1)
    df_price["tab_pos"] = pos
    
    
    ################ 方法三 ################
    #先做紅K判定
    df_price["k_div"] = df_price["Close"] - df_price["Open"]
    
    k_red_max = np.repeat(0,22*2-1).tolist()
    k_red_min = np.repeat(0,22*2-1).tolist()
    
    for i in range(22*2,len(df_price)+1):
        
        k_red_max.append(deff.k_red_for_max(df_price.iloc[0:i]))
        k_red_min.append(deff.k_red_for_min(df_price.iloc[0:i]))
        
    df_price["rk_max"] = k_red_max #2個月內 紅k的最高收盤價
    df_price["rk_min"] = k_red_min #2個月內 紅k的最低開盤價
    
    df_price["rk_div"] = df_price["rk_max"] - df_price["rk_min"]
    df_price["price_div"] = df_price["Close"] - df_price["rk_min"]
    
    df_price["k_red_pos"] = df_price.apply(lambda x : deff.k_red_pos_tr(x), axis = 1)
    

    ################ 算損益 ################
    #日損益
    ret = pd.Series([0])
    ret = ret.append(np.log(df_price["Adj Close"].iloc[1:].reset_index(drop = True) / df_price["Adj Close"].iloc[:-1].reset_index(drop = True))).reset_index(drop = True)
    
    ma_ret = pd.Series([0])
    ma_ret = ma_ret.append(ret.iloc[1:].reset_index(drop = True) * df_price["ma_pos"].iloc[:-1].reset_index(drop = True)).reset_index(drop = True)
    
    tab_ret = pd.Series([0])
    tab_ret = tab_ret.append(ret.iloc[1:].reset_index(drop = True) * df_price["tab_pos"].iloc[:-1].reset_index(drop = True)).reset_index(drop = True)
    
    rk_ret = pd.Series([0])
    rk_ret = rk_ret.append(ret.iloc[1:].reset_index(drop = True) * df_price["k_red_pos"].iloc[:-1].reset_index(drop = True)).reset_index(drop = True)
    
    df_price["BAH"] = ret
    df_price["Ma"] = ma_ret
    df_price["Tab"] = tab_ret
    df_price["RedK"] = rk_ret
    

    df_sharpe = pd.DataFrame([{"BAH":round(ret.mean()*252, 2), "MA":round(ma_ret.mean()*252, 2), "5TAB":round(tab_ret.mean()*252, 2), "RedK":round(rk_ret.mean()*252, 2)}, 
                              {"BAH":round(ret.std()*16, 2), "MA":round(ma_ret.std()*16, 2), "5TAB":round(tab_ret.std()*16, 2), "RedK":round(rk_ret.std()*16, 2)}, 
                              {"BAH":round(ret.mean()*252 / (ret.std()*16), 2), "MA":round(ma_ret.mean()*252 / (ma_ret.std()*16), 2), "5TAB":round(tab_ret.mean()*252 / (tab_ret.std()*16), 2), "RedK":round(rk_ret.mean()*252 / (rk_ret.std()*16), 2)}])
    
    df_sharpe = df_sharpe[["BAH", "MA", "5TAB", "RedK"]]
    
    row_index = pd.DataFrame(["年化報酬", "年化風險", "Sharpe"])
    row_index.columns = ["項目"]
    
    df_sharpe = pd.concat([row_index, df_sharpe], axis = 1)
    
    #累計損益
    df_price["BAHt"] = df_price["BAH"].cumsum()
    df_price["Mat"] = df_price["Ma"].cumsum()
    df_price["Tabt"] = df_price["Tab"].cumsum()
    df_price["RedKt"] = df_price["RedK"].cumsum()
    
    
    
    ################### 輸出 ####################
    
    #sharpe 輸出
    df_sharpe_output = dash_table.DataTable(
        
        data = df_sharpe.to_dict('records'),
        columns = [{'id': c, 'name': c} for c in df_sharpe.columns],
        
        #調整整個表單
        style_cell = {
            'textAlign': 'left', #字水平對齊
            #'backgroundColor': 'rgb(50, 50, 50)',
            #'color': 'white',
            #'height': 'auto', #高度
            # all three widths are needed
            'minWidth': '180px', 'width': '180px', 'maxWidth': '180px', #寬度
            'whiteSpace': 'normal'
        },
        
        #調整 header
        style_header={
            'backgroundColor': 'rgb(70, 130, 180)',
            'color': 'white',
            
        },
        
    )
    
    
    #畫圖
    #股價
    fig_price = go.Figure()
    
    p1_plot = go.Scatter(
        x = df_price["Date"],
        y = df_price["Close"],
        name = '收盤價'
    )
    
    p2_plot = go.Scatter(
        x = df_price["Date"],
        y = df_price["Adj Close"],
        name = '調整後收盤價'
    )
    
    fig_price.add_trace(p1_plot)
    fig_price.add_trace(p2_plot)
    
    
    
    #報酬
    fig_return = go.Figure()
    
    r1_plot = go.Scatter(
        x = df_price["Date"],
        y = df_price["BAHt"],
        name = 'BAH'
    )
    
    r2_plot = go.Scatter(
        x = df_price["Date"],
        y = df_price["Mat"],
        name = '均線'
    )
    
    r3_plot = go.Scatter(
        x = df_price["Date"],
        y = df_price["Tabt"],
        name = '五線譜'
    )
    
    r4_plot = go.Scatter(
        x = df_price["Date"],
        y = df_price["RedKt"],
        name = '紅K'
    )
    
    fig_return.add_trace(r1_plot)
    fig_return.add_trace(r2_plot)
    fig_return.add_trace(r3_plot)
    fig_return.add_trace(r4_plot)
    
       
    #部位單獨顯示與價格顯示
    #五線譜
    fig_Tab_pos = make_subplots(specs=[[{"secondary_y": True}]])
    
    #price
    tab1_plot = go.Scatter(
        x = df_price["Date"],
        y = df_price["Close"],
        name = '收盤價'
    )
    
    #tab
    tab2_plot = go.Scatter(
        x = df_price["Date"],
        y = df_price["x"] * df_price["Beta"].iloc[-1] + df_price["Alpha"].iloc[-1],
        name = 'Yhat'
    )
    
    tab3_plot = go.Scatter(
        x = df_price["Date"],
        y = df_price["x"] * df_price["Beta"].iloc[-1] + df_price["Alpha"].iloc[-1] + 2*df_price["std"].iloc[-1],
        name = '2std'
    )
    
    
    tab4_plot = go.Scatter(
        x = df_price["Date"],
        y = df_price["x"] * df_price["Beta"].iloc[-1] + df_price["Alpha"].iloc[-1] + df_price["std"].iloc[-1],
        name = '1std'
    )
    
    
    tab5_plot = go.Scatter(
        x = df_price["Date"],
        y = df_price["x"] * df_price["Beta"].iloc[-1] + df_price["Alpha"].iloc[-1] - df_price["std"].iloc[-1],
        name = '-1std'
    )
    
    
    tab6_plot = go.Scatter(
        x = df_price["Date"],
        y = df_price["x"] * df_price["Beta"].iloc[-1] + df_price["Alpha"].iloc[-1] - 2*df_price["std"].iloc[-1],
        name = '-2std'
    )
    
    
    #pos
    tab7_plot = go.Bar(
        x = df_price["Date"],
        y = df_price["tab_pos"],
        name = 'POS'
    )
    
    
    #output
    fig_Tab_pos.add_trace(tab1_plot, secondary_y = True)
    fig_Tab_pos.add_trace(tab2_plot, secondary_y = True)
    fig_Tab_pos.add_trace(tab3_plot, secondary_y = True)
    fig_Tab_pos.add_trace(tab4_plot, secondary_y = True)
    fig_Tab_pos.add_trace(tab5_plot, secondary_y = True)
    fig_Tab_pos.add_trace(tab6_plot, secondary_y = True)
    
    fig_Tab_pos.add_trace(tab7_plot, secondary_y = False)
    
    
    #MA
    fig_MA_pos = make_subplots(specs=[[{"secondary_y": True}]])
    
    #price
    ma1_plot = go.Scatter(
        x = df_price["Date"],
        y = df_price["Close"],
        name = '收盤價'
    )
    
    #ma
    ma2_plot = go.Scatter(
        x = df_price["Date"],
        y = df_price["5_ma"],
        name = '5 ma'
    )
    
    ma3_plot = go.Scatter(
        x = df_price["Date"],
        y = df_price["22_ma"],
        name = '22 ma'
    )
    
    #pos
    ma4_plot = go.Bar(
        x = df_price["Date"],
        y = df_price["ma_pos"],
        name = 'POS'
    )
    
    
    fig_MA_pos.add_trace(ma1_plot, secondary_y = True)
    fig_MA_pos.add_trace(ma2_plot, secondary_y = True)
    fig_MA_pos.add_trace(ma3_plot, secondary_y = True)
    
    fig_MA_pos.add_trace(ma4_plot, secondary_y = False)
    
    
    #kred
    fig_RK_pos = make_subplots(specs=[[{"secondary_y": True}]])
    
    #price
    rk1_plot = go.Scatter(
        x = df_price["Date"],
        y = df_price["Close"],
        name = '收盤價'
    )
    
    #up_bound
    rk2_plot = go.Scatter(
        x = df_price["Date"],
        y = df_price["rk_max"],
        name = 'UP Bound'
    )
    
    rk3_plot = go.Scatter(
        x = df_price["Date"],
        y = df_price["rk_min"],
        name = 'Low Bound'
    )
    
    #POS
    rk4_plot = go.Bar(
        x = df_price["Date"],
        y = df_price["k_red_pos"],
        name = 'POS'
    )
    
    
    fig_RK_pos.add_trace(rk1_plot, secondary_y = True)
    fig_RK_pos.add_trace(rk2_plot, secondary_y = True)
    fig_RK_pos.add_trace(rk3_plot, secondary_y = True)
    
    fig_RK_pos.add_trace(rk4_plot, secondary_y = False)
    
    
    #return dbc.Table.from_dataframe(df_sharpe), fig
    return df_sharpe_output, fig_price, fig_return, fig_Tab_pos, fig_MA_pos, fig_RK_pos



#%%
#第二頁分頁顯示
page_2_layout = html.Div([
    html.H1('個股資訊 - 技術指標'),
    # dcc.Dropdown(
    #     id='page-1-dropdown',
    #     options=[{'label': i, 'value': i} for i in ['LA', 'NYC', 'MTL']],
    #     value='LA'
    # ),
    # html.Div(id='page-1-content'),
    html.Br(),
    
    #網頁選單頁面
    dcc.Link('個股策略分析', href='/page-1'),
    dcc.Link('基本數據顯示 - 三大法人買賣超', href='/page-3', style={"margin-left": "15px"}),
    html.Br(),
    dcc.Link('個股資訊-同業比較', href='/page-4'),
    dcc.Link('即時數據顯示 - 台股熱力圖', href='/page-5', style={"margin-left": "15px"}),
    html.Br(),
    dcc.Link('回首頁', href='/'),
    
    html.Hr(),
    
    html.Br(),
    html.Br(),
    
    dbc.Container(
        
        [
            dbc.Input(id='input-search2',
                      placeholder='請輸入股票代號',
                      type='search',
                      style={'width': '300px'},
                      debounce=True),
            
            html.Br(),
            html.Br(),
            html.Br(),
            html.Br(),
             
        ],
    ),
    
    
    html.H1("股價與MA", style = {"fontSize":"18px", "color":"#0080FF"}),
    dcc.Graph(id="time-series-chart-ma"), 
    
    html.Br(),
    
    html.H1("RSI指標", style = {"fontSize":"18px", "color":"#0080FF"}),
    dcc.Graph(id="time-series-chart-rsi"),
    
    html.Br(),
    
    html.H1("KD指標", style = {"fontSize":"18px", "color":"#0080FF"}),
    dcc.Graph(id="time-series-chart-kd"), 
    
    html.Br(),
    
    html.H1("MACD", style = {"fontSize":"18px", "color":"#0080FF"}),
    dcc.Graph(id="time-series-chart-macd")
    
])

# @app.callback(dash.dependencies.Output('page-1-content', 'children'),
#               [dash.dependencies.Input('page-1-dropdown', 'value')])
# def page_1_dropdown(value):
#     return 'You have selected "{}"'.format(value)
    

@app.callback(
    Output("time-series-chart-ma", "figure"),
    Output("time-series-chart-kd", "figure"),
    Output("time-series-chart-rsi", "figure"),
    Output("time-series-chart-macd", "figure"),
    [Input('input-search2', 'value'),
      Input('input-search2', 'n_submit')]
)

def stock_information(value, n_submit):
    
    #撈資料
    df_price = yf.download(value + ".TW", start = "2010-01-01").reset_index(drop = False)
    
    if(len(df_price) == 0):
        df_price = yf.download(value + ".TWO", start="2010-01-01").reset_index(drop = False)
    
    #ma
    ma_5 = talib.SMA(df_price["Close"].values, 5)
    ma_22 = talib.SMA(df_price["Close"].values, 22)
    ma_66 = talib.SMA(df_price["Close"].values, 66)
    ma_126 = talib.SMA(df_price["Close"].values, 126)
    ma_252 = talib.SMA(df_price["Close"].values, 252)
    

    #kd
    k, d = talib.STOCH(df_price["High"], 
                       df_price["Low"], 
                       df_price["Close"], 
                       fastk_period=9,
                       slowk_period=3,
                       slowk_matype=1,
                       slowd_period=3,
                       slowd_matype=1)
        
    #rsi
    rsi_5 = talib.RSI(df_price["Close"], 5)
    rsi_10 = talib.RSI(df_price["Close"], 10)
    

    #macd
    macd = talib.MACD(df_price["Close"], fastperiod = 12, slowperiod = 26, signalperiod = 9)
    
    
    ##########
    #畫圖
    #價格與ma
    fig_price_ma = go.Figure()
    
    r1_plot = go.Ohlc(x = df_price['Date'],
                open = df_price['Open'],
                high = df_price['High'],
                low = df_price['Low'],
                close = df_price['Close'])
    
    # r1_plot = go.Scatter(
    #     x = df_price["Date"],
    #     y = df_price["Close"],
    #     name = '收盤價'
    # )
    
    r2_plot = go.Scatter(
        x = df_price["Date"],
        y = ma_5,
        name = '5 MA'
    )
    
    r3_plot = go.Scatter(
        x = df_price["Date"],
        y = ma_22,
        name = '22 MA'
    )
    
    r4_plot = go.Scatter(
        x = df_price["Date"],
        y = ma_66,
        name = '66 MA'
    )
    
    r5_plot = go.Scatter(
        x = df_price["Date"],
        y = ma_126,
        name = '126 MA'
    )
    
    r6_plot = go.Scatter(
        x = df_price["Date"],
        y = ma_252,
        name = '252 MA'
    )
    
    
    fig_price_ma.add_trace(r1_plot)
    fig_price_ma.add_trace(r2_plot)
    fig_price_ma.add_trace(r3_plot)
    fig_price_ma.add_trace(r4_plot)
    fig_price_ma.add_trace(r5_plot)
    fig_price_ma.add_trace(r6_plot)
    
    fig_price_ma.update(layout_xaxis_rangeslider_visible=False) #拿掉下面的x bar
    
    #pyplt = py.offline.plot
    #pyplt(fig_price_ma, filename=r'D:\Python_code\plot_test\plot.html')
    
    ##########
    #kd
    fig_kd = go.Figure()
    
    r1_plot = go.Scatter(
        x = df_price["Date"],
        y = k,
        name = 'K'
    )
    
    r2_plot = go.Scatter(
        x = df_price["Date"],
        y = d,
        name = 'D'
    )
    
    fig_kd.add_trace(r1_plot)
    fig_kd.add_trace(r2_plot)

    ##########
    #RSI
    fig_rsi = go.Figure()
    
    r1_plot = go.Scatter(
        x = df_price["Date"],
        y = rsi_5,
        name = 'RIS 5'
    )
    
    r2_plot = go.Scatter(
        x = df_price["Date"],
        y = rsi_10,
        name = 'RIS 10'
    )
    
    fig_rsi.add_trace(r1_plot)
    fig_rsi.add_trace(r2_plot)

    ##########
    #macd
    fig_macd = go.Figure()
    
    r1_plot = go.Scatter(
        x = df_price["Date"],
        y = macd[0],
        name = 'DIF'
    )
    
    r2_plot = go.Scatter(
        x = df_price["Date"],
        y = macd[1],
        name = 'MACD'
    )
    
    r3_plot = go.Bar(
        x = df_price["Date"],
        y = macd[2],
        name = 'D-M',
        #marker_color = 'rgb(255,128,0)'
    )
    
    
    fig_macd.add_trace(r1_plot)
    fig_macd.add_trace(r2_plot)
    fig_macd.add_trace(r3_plot)
    
    #輸出
    return fig_price_ma, fig_kd, fig_rsi, fig_macd



#%%
#第三分頁顯示

#輸出
page_3_layout = html.Div([
    html.H1('基本數據顯示 - 三大法人買賣超'),
    
    dcc.Link('個股策略分析', href='/page-1'),
    dcc.Link('個股資訊 - 技術指標', href='/page-2', style={"margin-left": "15px"}),
    html.Br(),
    dcc.Link('個股資訊-同業比較', href='/page-4'),
    dcc.Link('即時數據顯示 - 台股熱力圖', href='/page-5', style={"margin-left": "15px"}),
    html.Br(),
    dcc.Link('回首頁', href='/'),
    
    html.Hr(),
    
    html.Br(),
    html.Br(),
    
    
    html.H1("外資買超前50名", style = {"fontSize":"18px", "color":"#0080FF"}),
    
    #外資
    dash_table.DataTable(
        #id = 'df_out_buy', 
        data = dget.df_out_buy.to_dict('records'),
        columns = [{"name": i, "id": i} for i in dget.df_out_buy.columns],
        #page_current = 0,
        page_size = 10,
        #page_action='custom',
        
        #調整表格長度
        #style_table={'height': '300px', 'overflowY': 'auto'},
        style_table={'height': '335px', 'overflowY': 'auto'},

        #調整欄位寬度
        style_cell_conditional=[
            {'if': {'column_id': '證券代號'},
              'width': '15%'},
            
            {'if': {'column_id': '證券名稱'},
              'width': '15%'},
            
            {'if': {'column_id': '外陸資買賣超股數(不含外資自營商)'},
              'width': '70%'},
        ]
        
    ),
    
    
    html.H1("外資賣超前50名", style = {"fontSize":"18px", "color":"#0080FF"}),
    
    dash_table.DataTable(
        
        data = dget.df_out_sale.to_dict('records'),
        columns=[{"name": i, "id": i} for i in dget.df_out_sale.columns],
        
        page_size = 10,
        style_table={'height': '335px', 'overflowY': 'auto'},
         
        #調整欄位寬度
        style_cell_conditional=[
            {'if': {'column_id': '證券代號'},
              'width': '15%'},
            
            {'if': {'column_id': '證券名稱'},
              'width': '15%'},
            
            {'if': {'column_id': '外陸資買賣超股數(不含外資自營商)'},
              'width': '70%'},
        ]
         
    ),
    

    
    #投信
    html.H1("投信買超前50名", style = {"fontSize":"18px", "color":"#0080FF"}),
    
    dash_table.DataTable(
        data = dget.df_sit_sale.to_dict('records'),
        columns=[{"name": i, "id": i} for i in dget.df_sit_sale.columns],
        
        page_size = 10,
        style_table={'height': '335px', 'overflowY': 'auto'},
         
        #調整欄位寬度
        style_cell_conditional=[
            {'if': {'column_id': '證券代號'},
              'width': '15%'},
            
            {'if': {'column_id': '證券名稱'},
              'width': '15%'},
            
            {'if': {'column_id': '投信買賣超股數'},
              'width': '70%'},
        ]
         
    ),
    
    
    html.H1("投信賣超前50名", style = {"fontSize":"18px", "color":"#0080FF"}),
     
    dash_table.DataTable(
        data = dget.df_sit_sale.to_dict('records'),
        columns=[{"name": i, "id": i} for i in dget.df_sit_sale.columns],
        
        page_size = 10,
        style_table={'height': '335px', 'overflowY': 'auto'},
         
        #調整欄位寬度
        style_cell_conditional=[
            {'if': {'column_id': '證券代號'},
              'width': '15%'},
            
            {'if': {'column_id': '證券名稱'},
              'width': '15%'},
            
            {'if': {'column_id': '投信買賣超股數'},
              'width': '70%'},
        ]
         
    ),
    

    
    #自營
    html.H1("自營買超前50名", style = {"fontSize":"18px", "color":"#0080FF"}),
    
    dash_table.DataTable(
        
        data = dget.df_in_sale.to_dict('records'),
        columns=[{"name": i, "id": i} for i in dget.df_in_sale.columns],
        
        page_size = 10,
        style_table={'height': '335px', 'overflowY': 'auto'},
         
        #調整欄位寬度
        style_cell_conditional=[
            {'if': {'column_id': '證券代號'},
              'width': '15%'},
            
            {'if': {'column_id': '證券名稱'},
              'width': '15%'},
            
            {'if': {'column_id': '自營商買賣超股數'},
              'width': '70%'},
        ]
         
    ),
    
     html.H1("自營賣超前50名", style = {"fontSize":"18px", "color":"#0080FF"}),
     
    dash_table.DataTable(
        
        data = dget.df_in_sale.to_dict('records'),
        columns=[{"name": i, "id": i} for i in dget.df_in_sale.columns],
        
        page_size = 10,
        style_table={'height': '335px', 'overflowY': 'auto'},
         
        #調整欄位寬度
        style_cell_conditional=[
            {'if': {'column_id': '證券代號'},
              'width': '15%'},
            
            {'if': {'column_id': '證券名稱'},
              'width': '15%'},
            
            {'if': {'column_id': '自營商買賣超股數'},
              'width': '70%'},
        ]
         
    ),

    
])


#%%
#第四分頁顯示
df_fr = dget.df_fr
df_factor_final = dget.df_factor_final

page_4_layout = html.Div([
    
    html.H1('個股資訊 - 同業比較'),
    
    html.Br(),
    
    #網頁選單頁面
    dcc.Link('個股策略分析', href='/page-1'),
    dcc.Link('個股資訊 - 技術指標', href='/page-2', style={"margin-left": "15px"}),
    html.Br(),
    dcc.Link('基本數據顯示 - 三大法人買賣超', href='/page-3'),
    dcc.Link('即時數據顯示 - 台股熱力圖', href='/page-5', style={"margin-left": "15px"}),
    html.Br(),
    dcc.Link('回首頁', href='/'),
    
    html.Hr(),
    
    html.Br(),
    html.Br(),
    
    dbc.Container(
        
        [
            dbc.Input(id = 'input-search3',
                      placeholder = '請輸入股票代號',
                      type = 'search',
                      style = {'width': '300px'},
                      debounce = True),
            
            html.Br(),
            html.Br(),
            
            #排名
            dash_table.DataTable(
        
                id = 'df-factor-information', 

                columns = [{"name": i, "id": i} for i in ["今日漲跌排名", "殖利率排名", "本益比排名", "股價淨值比排名"]],
                page_size = 12,

                style_table={'height': '70px', 'overflowY': 'auto'},
            ),
            
            #股價類型
            dash_table.DataTable(
        
                id = 'df-factor-price', 

                columns = [{"name": i, "id": i} for i in df_factor_final.columns],
                page_size = 12,

                style_table={'height': '400px', 'overflowY': 'auto'},
            ),
            
            #財報類型
            dash_table.DataTable(
        
                id = 'df-factor-fr', 
                
                columns = [{"name": i, "id": i} for i in df_fr.columns],
                page_size = 12,

                style_table={'height': '400px', 'overflowY': 'auto'},
            )

        ],
        
    ),
    
])



@app.callback(
    Output('df-factor-price', 'data'),
    Output('df-factor-fr', 'data'),
    Output('df-factor-information', 'data'),
    [Input('input-search3', 'value'),
      Input('input-search3', 'n_submit')]
)

def df_factor_compare(value, n_submit):
    
    #價格
    factor_name = df_factor_final[df_factor_final["股票代號"] == value]["產業別"].iloc[0]
    df_factor_part = df_factor_final[df_factor_final["產業別"] == factor_name]
    
    #
    #財報
    df_fr["股票代號"] = df_fr["股票代號"].apply(str)
    df_fr["本益比"] = df_fr["本益比"].apply(lambda x : deff.pe_rate_tr(x))
    
    df_fr_part = pd.DataFrame(df_factor_part["股票代號"])
    df_fr_part = pd.merge(df_fr_part, df_fr, how = "left", on = "股票代號")
    
    #排名
    df_factor_part2 = df_factor_part.copy()
    df_factor_part2["目前價格2"] = df_factor_part2["目前價格"].apply(lambda x : deff.now_price_tr(x))
    df_factor_part2["昨收2"] = df_factor_part2["昨收"].apply(lambda x : deff.yday_close_tr(x))
    
    df_factor_part2["漲跌幅2"] =  df_factor_part2["目前價格2"].apply(float) / df_factor_part2["昨收2"].apply(float) - 1
    no_updown_rate = df_factor_part2.sort_values(by = "漲跌幅2", ascending = False).reset_index(drop = True)
    no_updown_rate = str(no_updown_rate[no_updown_rate["股票代號"] == value].index[0]) + "/" + str(len(no_updown_rate)) #當日漲跌
    
    no_yiled_rate = df_fr_part.sort_values(by = "殖利率", ascending = False).reset_index(drop = True)
    no_yiled_rate = str(no_yiled_rate[no_yiled_rate["股票代號"] == value].index[0]) + "/" + str(len(no_yiled_rate)) #殖利率排名
   
    no_pe_rate = df_fr_part.sort_values(by = "本益比").reset_index(drop = True)
    no_pe_rate = str(no_pe_rate[no_pe_rate["股票代號"] == value].index[0]) + "/" + str(len(no_pe_rate)) #PE排名
    
    no_pb_rate = df_fr_part.sort_values(by = "股價淨值比").reset_index(drop = True)
    no_pb_rate = str(no_pb_rate[no_pb_rate["股票代號"] == value].index[0]) + "/" + str(len(no_pb_rate)) #PB排名
    
    df_factor_information_each = pd.DataFrame([no_updown_rate, no_yiled_rate,  no_pe_rate, no_pb_rate]).T
    df_factor_information_each.columns = ["今日漲跌排名", "殖利率排名", "本益比排名", "股價淨值比排名"]

    df_factor_part = df_factor_part.to_dict('records')
    df_fr_part = df_fr_part.to_dict('records')
    df_factor_information_each = df_factor_information_each.to_dict('records')
    
    #輸出
    return df_factor_part, df_fr_part, df_factor_information_each


#%%
#畫圖
s = dget.factor_rise_renew_time
df2 = dget.factor_rise_renew_df


df2["公司名稱"] = df2["公司名稱"].fillna("")

labels = df2["ID"].to_list()
parents = df2["Parent"].to_list()   

    
    
fig_factor_rise = go.Figure()

fig_factor_rise.add_trace(
    
    go.Treemap(
        
        labels = labels,
        parents = parents,
        values =  df2["漲跌排序"].to_list(), 
        
        marker=dict(
            colors = df2["Ret_Range"],
            colorscale = ['#00FF00', '#228B22', '#696969', 	'#8B0000', '#FF0000'],    #紅色 到 黑色 到 綠色, 
            cmid = 0,
        ),
        
        text = df2.apply(lambda x : str(round(x["Ret"]*100, 2)) + "%" + "<br>" + x["公司名稱"], axis = 1)
        
    ),
       
    
)

fig_factor_rise.update_layout(
    
    title = "最後更新時間:" + s,
    height = 900
    
)


#輸出
page_5_layout = html.Div([
    html.H1('即時數據顯示 - 台股熱力圖'),
    
    dcc.Link('個股策略分析', href='/page-1'),
    dcc.Link('個股資訊 - 技術指標', href='/page-2', style={"margin-left": "15px"}),
    html.Br(),
    dcc.Link('基本數據顯示 - 三大法人買賣超', href='/page-3'),
    dcc.Link('個股資訊-同業比較', href='/page-4', style={"margin-left": "15px"}),
    html.Br(),
    dcc.Link('回首頁', href='/'),
    
    html.Hr(),
    
    dcc.Graph(figure = fig_factor_rise),
    
    
    
])





#%%
#控制頁面切換
# Update the index
@app.callback(dash.dependencies.Output('page-content', 'children'),
              [dash.dependencies.Input('url', 'pathname')])
def display_page(pathname):
    if pathname == '/page-1':
        return page_1_layout
    elif pathname == '/page-2':
        return page_2_layout
    elif pathname == '/page-3':
        return page_3_layout
    elif pathname == '/page-4':
        return page_4_layout
    elif pathname == '/page-5':
        return page_5_layout
    
    else:
        return index_page
    # You could also return a 404 "URL not found" page here


if __name__ == '__main__':
    app.run_server(debug=False)
