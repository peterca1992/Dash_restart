from selenium import webdriver
from selenium.webdriver.common.keys import Keys
from bs4 import BeautifulSoup
import pandas as pd
import pyodbc
import time
import requests
import json 
import yfinance as yf
from datetime import datetime
    


#%%
#同業比較

url_list = [1, 2, 3, 4, 6, 7, 37, 38, 9, 10, 11, 12, 13, 40, 41, 42, 43, 44, 45, 46, 47, 19, 20, 21, 22, 24, 39, 30]

df_factor_final = pd.DataFrame()

for x in url_list:
    
    url = "https://tw.stock.yahoo.com/class-quote?sectorId=" + str(x) + "&exchange=TAI"
    
    r = requests.get(url)
    
    soup = BeautifulSoup(r.text, 'html.parser')
    
    #產業名稱
    factor_name = str(soup.find_all("h1", class_ ='Mb(12px) Fz(24px) Lh(32px) Fw(b)')[0]).split(">")[1].split("<")[0].split("上市")[1].split("分類行情")[0]
    #股數確定
    total_number = int(str(soup.find_all("p", class_ ='Pb(0px) C(#6e7780) Fz(14px) Fz(14px)--mobile Fw(n)')[0]).split(">")[1].split("<")[0].split("共")[1].split("筆結果")[0])
    
    #建立抓取資料的頁數
    factor_url_page = [0]
    
    if(int(total_number/30) >= 1):
       
        for i in range(1, int(total_number/30)+1):

            factor_url_page.append(factor_url_page[i-1] + 30)
                

    #抓資料
    
    df_factor = pd.DataFrame()
                
    for j in factor_url_page:
        
        #url = "https://tw.stock.yahoo.com/_td-stock/api/resource/StockServices.getClassQuoteHolders;exchange=TAI;offset=31;sectorId=40"
        url = "https://tw.stock.yahoo.com/_td-stock/api/resource/StockServices.getClassQuotes;exchange=TAI;offset=" + str(j) + ";sectorId=" + str(x)

        r = requests.get(url)
        
        df_factor_part = json.loads(r.text)
        
        if(len(r.text) > 100):
        
            df_factor_part = pd.DataFrame(df_factor_part['list'])
            
            df_factor_part = df_factor_part[["systexId", "symbolName", "price", "regularMarketPreviousClose", "change", "changePercent", "regularMarketOpen", "regularMarketDayHigh", "regularMarketDayLow", "volumeK", "sectorName"]]
            
            df_factor_part.columns = ["股票代號", "股票名稱", "目前價格", "昨收", "漲跌", "漲跌幅", "開盤價", "最高價", "最低價", "目前成交張數", "產業別"]
            
            df_factor = pd.concat([df_factor, df_factor_part], axis = 0)
            
            
        
    df_factor = df_factor.reset_index(drop = True)
    
    df_factor_final = pd.concat([df_factor_final, df_factor], axis = 0)
    
    

df_factor_final = df_factor_final.reset_index(drop = True)  

del df_factor, df_factor_part, factor_name, factor_url_page, i, j, r, total_number, url, url_list, x
        
        
#%%
#同業比較財報

url = "https://www.twse.com.tw/exchangeReport/BWIBBU_d?response=html&date=20211207&selectType=ALL"

df_fr = pd.read_html(url)[0]
df_fr.columns = df_fr.columns.droplevel(0)
df_fr = df_fr.rename(columns = {"證券代號":"股票代號", "證券名稱":"公司名稱", "殖利率(%)":"殖利率", "財報年/季":"財報年季"})

del url
        

        
#%%

#日期設定
yy = str(datetime.now().year)

mm = str(datetime.now().month)

if(len(mm) < 2):
    mm = "0" + mm

if(datetime.now().hour >= 16 and datetime.now().minute >= 5):
    dd = str(datetime.now().day + 1)

if(datetime.now().hour < 16):
    dd = str(datetime.now().day)

if(len(dd) < 2):
    dd = "0" + dd

buy_sale_date_y = yy + "-" + mm + "-" + dd

date_list = yf.download("^TWII", start = "2021-01-01", end = buy_sale_date_y).reset_index(drop = False)


buy_sale_date = str(date_list["Date"].iloc[-1]).split("-")[0] + str(date_list["Date"].iloc[-1]).split("-")[1] + str(date_list["Date"].iloc[-1]).split("-")[2].split(" ")[0]


#抓資料
df = pd.read_html("https://www.twse.com.tw/fund/T86?response=html&date=" + buy_sale_date + "&selectType=ALL")[0]

df.columns = df.columns.droplevel(0)

df_out_buy = df[["證券代號", "證券名稱", "外陸資買賣超股數(不含外資自營商)"]].sort_values(by = "外陸資買賣超股數(不含外資自營商)", ascending = False).iloc[0:50].reset_index(drop = True)
df_out_sale = df[["證券代號", "證券名稱", "外陸資買賣超股數(不含外資自營商)"]].sort_values(by = "外陸資買賣超股數(不含外資自營商)", ascending = True).iloc[0:50].reset_index(drop = True)

df_sit_buy = df[["證券代號", "證券名稱", "投信買賣超股數"]].sort_values(by = "投信買賣超股數", ascending = False).iloc[0:50].reset_index(drop = True)
df_sit_sale = df[["證券代號", "證券名稱", "投信買賣超股數"]].sort_values(by = "投信買賣超股數", ascending = True).iloc[0:50].reset_index(drop = True)

df_in_buy = df[["證券代號", "證券名稱", "自營商買賣超股數"]].sort_values(by = "自營商買賣超股數", ascending = False).iloc[0:50].reset_index(drop = True)
df_in_sale = df[["證券代號", "證券名稱", "自營商買賣超股數"]].sort_values(by = "自營商買賣超股數", ascending = True).iloc[0:50].reset_index(drop = True)
    
del yy, mm, dd, buy_sale_date_y, buy_sale_date , df
        
        
#%%
#產業漲跌資料
factor_rise_renew_time = pd.read_csv("D:\\Python_code\\工作內容\\2022\\0426_上市櫃清單與漲跌幅\\data\\更新時間.csv")["Time"].iloc[0]
factor_rise_renew_df = pd.read_csv("D:\\Python_code\\工作內容\\2022\\0426_上市櫃清單與漲跌幅\\data\\畫圖用.csv")







































        
        
        
        
        
        
        
        
        
        
        
        