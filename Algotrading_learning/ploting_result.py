import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

def my_data():
    df = pd.read_csv('Python/Algotrading_learning/order_book_record.csv')
    print(df)
    fig, ax = plt.subplots(figsize = (10, 6))
    ax.plot(df[['spread']], df[['timestamp']])
    #plt.show()
    print(df['spread'].hist())

def downloaded_data():
    df_trades0523 = pd.read_csv('Python/Algotrading_learning/BTCUSDT-aggTrades-2026-05-23.csv')
    df_depth0523 = pd.read_csv('Python/Algotrading_learning/BTCUSDT-bookDepth-2026-05-23.csv')
    df_trades0523['timestamp'] = pd.to_datetime(df_trades0523['transact_time'], unit='ms')
    df_depth0523['timestamp'] = pd.to_datetime(df_depth0523['timestamp'], unit='us')
    df_trades0523.set_index('timestamp', inplace=True)
    df_depth0523.set_index('timestamp', inplace=True)

    print("AggTrades:", df_trades0523.index.min(), "–", df_trades0523.index.max())
    print("Depth:", df_depth0523.index.min(), "–", df_depth0523.index.max())
def main():
    downloaded_data()

if __name__ == '__main__':
    main()
