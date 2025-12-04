#資料處裡用
import pandas as pd
import numpy as np
from datetime import datetime
import statsmodels.api as sm

#其他
import yfinance as yf
from sklearn.linear_model import LinearRegression


#%%
#MA用的function


# def ma_pos_tr(x, ma):
#     if(x >= ma):
#         return 1
    
#     if(x < ma):
#         return 0

#ma1 快
#ma2 慢
def ma_pos_tr(x, ma1, ma2):
    
    #三個都一樣
    if(x == ma1 and ma1 == ma2):
        return 1
    
    ####### 最上面 #######
    #最上面 快 > 慢
    if(x >= ma1 and ma1 > ma2):
        return 1
    
    #最上面 快 < 慢
    if(x > ma2 and ma1 < ma2):
        return 0.8
    
    
    
    ####### 夾中間 #######
    #中間 快 > 慢
    if(x < ma1 and x > ma2):
        return 0.6
    
    #中間 快 < 慢 (包含 x = ma2且最上面)
    if(x <= ma2 and x > ma1):
        return 0.4
    
    
    
    ####### 最下面 #######
    #最下面 快 > 慢
    if(x <= ma2 and ma1 > ma2):
        return 0.2
    
    #最下面 快 < 慢
    if(x < ma1 and ma2 > ma1):
        return 0


    
#%%
#五線譜用的function

#beta
def tab_liner_tr(x):
    
    y_train =  np.array(x["Adj Close"]).reshape(-1, 1)
    x_train = sm.add_constant(x["x"]) #x + 常數
    
    #算beta
    mod = sm.RecursiveLS(y_train, x_train)
    res = mod.fit()
    test = res.recursive_coefficients
    beta = pd.DataFrame(test["filtered"].T).rename(columns = {0:"Alpha", 1:"Beta"})
    df_output = pd.concat([x, beta], axis = 1)
    
    return df_output
    
#bias標準差
def bias_st_tr(x):
    
    #yhat
    #產生beta 矩陣
    df_beta = pd.DataFrame({"day":range(0,len(x)), 'beta_value':x["Beta"]})
    df_beta["day"] = df_beta["day"] +1 
    #df_martix["value"] = df_martix["value"] +1
    
    df_beta = df_beta.beta_value.repeat(df_beta["day"]).to_frame().reset_index()
    df_beta["day"] = df_beta.groupby("index").cumcount()
    
    df_beta = df_beta.pivot(index = 'index', columns = 'day', values = 'beta_value')
    
    
    #產生alpha 矩陣
    df_alpha = pd.DataFrame({"day":range(0,len(x)), 'alpha_value':x["Alpha"]})
    df_alpha["day"] = df_alpha["day"] +1 
    #df_martix["value"] = df_martix["value"] +1
    
    df_alpha = df_alpha.alpha_value.repeat(df_alpha["day"]).to_frame().reset_index()
    df_alpha["day"] = df_alpha.groupby("index").cumcount()
    
    df_alpha = df_alpha.pivot(index = 'index', columns = 'day', values = 'alpha_value')
    
    #產生 Y矩陣
    df_y = np.tile(x["Adj Close"], (len(x), 1)).T
    
    df_yhat = df_beta * x["x"] + df_alpha
    df_yhat = df_yhat.T
    
    df_bias = df_y - df_yhat
    df_bias = df_bias.std()
    
    #x["std"] = df_bias
    
    return df_bias


#五線譜部會轉換
def tab_pos_rt(x, y2, y1, y, yn1, yn2):
    
    if(x >= y2):
        return 0
    
    if(y2 > x and x >= y1):
        return 0.25
    
    if(y1 > x and x >= y):
        return 0.5
    
    if(y > x and x >= yn1):
        return 0.5
    
    if(yn1 > x and x >= yn2):
        return 0.75
            
    if(yn2 > x):
        return 1


#%%
#同業比較用的公式
def pe_rate_tr(x):
    
    if(x == "-"):
        return np.NaN
    else:
        return x
    
    
    
def now_price_tr(x):
    
    if(x == "-"):
        return np.NaN
    else:
        return x
    
     
def yday_close_tr(x):
    
    if(x == "-"):
        return 1
    else:
        return x   
    
    
    
#%%
#紅k策略
        
#找出區間
def k_red_for_max(x):
        
    x = x.iloc[-22 * 2:]
    x = x[x["k_div"] > 0]
    max_red = x["Close"].max()

    return max_red
    
    
def k_red_for_min(x):
    
    x = x.iloc[-22 * 2:]
    x = x[x["k_div"] > 0]
    min_red = x["Open"].min()

    return min_red


#pos轉換
def k_red_pos_tr(x):
   
   if(x["rk_div"] == 0):
       
       pos = 0.5
       
   if(x["rk_div"] != 0):
       
       if(x["price_div"] > 0):
           
           pos = 1 - (x["price_div"] / x["rk_div"])
                           
       if(x["price_div"] <= 0):
           
           pos = 0.99
   
   return pos
   
   
    
    
    
    
    
    
    