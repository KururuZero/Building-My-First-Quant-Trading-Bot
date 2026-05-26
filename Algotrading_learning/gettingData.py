import random
import numpy as np
import pandas as pd
import matplotlib 
from my_secrets import b_apikey, b_secretkey
import ccxt
import time
API_KEY = b_apikey
API_SECRET = b_secretkey


exchange = ccxt.binance({
    'apiKey': API_KEY,
    'secret': API_SECRET,
    'enableRateLimit': True,
    'urls': {
        'api': 'https://testnet.binance.vision/api'  
    },
    'options': {
        'fetchCurrencies': False
    }
})
exchange.set_sandbox_mode(True)
exchange.timeout = 30000
record = []

def get_mircoprice(best_bid_price, best_bid_qty, best_ask_price, best_ask_qty):
    total_qty = best_bid_qty + best_ask_qty
    microprice = (best_bid_price * best_bid_qty + best_ask_price * best_ask_qty)/total_qty
    return microprice

print('Start')
for i in range (3600 * 3):
    ob = exchange.fetch_order_book('BTC/USDT', limit = 5)
    best1_bid_price = ob['bids'][0][0]
    best1_bid_qty = ob['bids'][0][1]
    best1_ask_price = ob['asks'][0][0]
    best1_ask_qty = ob['asks'][0][1]
    best2_bid_price = ob['bids'][1][0]
    best2_bid_qty = ob['bids'][1][1]
    best2_ask_price = ob['asks'][1][0]
    best2_ask_qty = ob['asks'][1][1]

    mid = (best1_bid_price + best1_ask_price)/2
    spread = best1_ask_price - best1_bid_price
    timestamp = ob['timestamp']
    if timestamp == None:
        timestamp = int(time.time() * 1000)
    record.append({
        'timestamp': timestamp,
        'best2_bid': best2_bid_price,
        'best2_bid_qty': best2_bid_qty,
        'best1_bid': best1_bid_price,
        'best1_bid_qty': best1_bid_qty,
        'best1_ask': best1_ask_price,
        'best1_ask_qty': best1_ask_qty,
        'best2_ask': best2_ask_price,
        'best2_ask_qty': best2_ask_qty,
        'mid': mid,
        'spread': spread,
        'microprice': get_mircoprice(best1_bid_price, best1_bid_qty, best1_ask_price, best1_ask_qty)
        })
    if i % 60 == 0:
        print(f'Iteration {i}: mid = {mid}')
    time.sleep(1)


    
df = pd.DataFrame(record)
df.to_csv('Python/Algotrading_learning/order_book_record.csv', index=False)
print('Done')
print(df.head())
