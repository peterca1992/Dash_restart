import pandas as pd
import math


#%%

def price_range_tr(x):
    
    if(x < 10):
        
        factor_range = 1
        critical_point = 0.01
        
    if(10 <= x and x < 50):
        
        factor_range = 2
        critical_point = 0.05
        
    if(50 <= x and x < 100):
        
        factor_range = 3
        critical_point = 0.1
        
    if(100 <= x and x < 500):
        
        factor_range = 4
        critical_point = 0.5
        
    if(500 <= x and x < 1000):
        
        factor_range = 5
        critical_point = 1        
                
    if(1000 <= x ):
        
        factor_range = 6
        critical_point = 5        
    
    return factor_range, critical_point

#%%

df = pd.read_csv("/Users/peterca/Desktop/python/2025/1212_FS_區間分類與點數計算/1212_個股收盤2.csv")


#%%

df["跳動價格"] = df.apply(lambda x : price_range_tr(x["收盤價"])[1], axis = 1)

df["現貨_ask1"] = df["收盤價"]
df["現貨_ask2"] = df["收盤價"] + df["跳動價格"]

df["現在區間"] = df.apply(lambda x : price_range_tr(x["現貨_ask1"])[0], axis = 1)
df["下個區間"] = df.apply(lambda x : price_range_tr(x["現貨_ask2"])[0], axis = 1)

df["基本報酬"] = 0.006


df["理論目標價"] = df["現貨_ask2"] * (df["基本報酬"] + 1)


df["理論目標價_tr"] = df["理論目標價"] / df.apply(lambda x : price_range_tr(x["理論目標價"])[1], axis = 1)
df["理論目標價_tr"] = df.apply(lambda x : math.ceil(x["理論目標價_tr"]), axis = 1) * df.apply(lambda x : price_range_tr(x["理論目標價"])[1], axis = 1)

df["現貨_ask3"] = df["現貨_ask2"] + df.apply(lambda x : price_range_tr(x["現貨_ask2"])[1], axis = 1)

df["ask1_ret"] = df["理論目標價_tr"] / df["現貨_ask1"] - 1.0034
df["ask2_ret"] = df["理論目標價_tr"] / df["現貨_ask2"] - 1.0034
df["ask3_ret"] = df["理論目標價_tr"] / df["現貨_ask3"] - 1.0034


#%%

df2 = df[["股票代號", "股票名稱", "現貨_ask1", "現貨_ask2", "現貨_ask3", "理論目標價_tr", "ask1_ret", "ask2_ret", "ask3_ret"]]

df3 = df.copy()
df3["理論目標價調整"] = df3.apply(lambda x : max(x["理論目標價_tr"], x["現貨_ask3"]*1.0034), axis = 1)

df3["理論目標價調整_tr"] = df3["理論目標價調整"] / df3.apply(lambda x : price_range_tr(x["理論目標價調整"])[1], axis = 1)
df3["理論目標價調整_tr"] = df3.apply(lambda x : math.ceil(x["理論目標價調整_tr"]), axis = 1) * df3.apply(lambda x : price_range_tr(x["理論目標價調整"])[1], axis = 1)

df3 = df3[["股票代號", "股票名稱", "現貨_ask1", "現貨_ask2", "現貨_ask3", "理論目標價_tr", "理論目標價調整_tr"]]

df3["ask1_old_ret"] = df3["理論目標價_tr"] / df3["現貨_ask1"] - 1.0034
df3["ask2_old_ret"] = df3["理論目標價_tr"] / df3["現貨_ask2"] - 1.0034
df3["ask3_old_ret"] = df3["理論目標價_tr"] / df3["現貨_ask3"] - 1.0034

df3["ask1_new_ret"] = df3["理論目標價調整_tr"] / df3["現貨_ask1"] - 1.0034
df3["ask2_new_ret"] = df3["理論目標價調整_tr"] / df3["現貨_ask2"] - 1.0034
df3["ask3_new_ret"] = df3["理論目標價調整_tr"] / df3["現貨_ask3"] - 1.0034



































