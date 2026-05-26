import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import random
import math
random.seed(1)
np.random.seed(1)
# timestamp  best_bid  best_bid_qty  
# best_ask  best_ask_qty        
# mid  spread    microprice
df = pd.read_csv('Python/Algotrading_learning/order_book_record.csv')
df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')

class trading_param:
    def __init__(self, half_spread = 0.05, qty = 0.001, fill_prob = 0.1, gamma = 0.0, pos_limit = math.inf):
        self.half_spread = half_spread
        self.qty = qty
        self.fill_prob = fill_prob
        self.gamma = gamma
        self.pos_limit = pos_limit
    def print_para(self):
        print(f'half_spread = {self.half_spread}  qty = {self.qty}   fill_prob = {self.fill_prob}   gamma = {self.gamma}    position limit = {self.pos_limit}')
        
        
        

def real_market_making(trading_param):
    trading_param.fill_prob = 0.0
    qty = trading_param.qty
    half_spread = trading_param.half_spread
    position = 0
    cash = 0.0
    equity_curve = []

    for i, row in df.iterrows():
        mid = row['mid']
        best_bid = row['best_bid']
        best_ask = row['best_ask']

        bid = mid - half_spread
        ask = mid + half_spread

        if best_bid >= ask:
            position -= qty
            cash += ask * qty
        if best_ask <= bid:
            position += qty
            cash -= bid * qty

        equity = cash + position * mid
        equity_curve.append (equity)

    plt.plot(df['timestamp'], equity_curve)
    plt.title('Equity curve – constant-spread market maker')
    plt.xlabel('Time')
    plt.ylabel('USDT')
    plt.grid()
    #plt.show()
    trading_param.print_para()
    print(f'final profit: {cash + position * mid}')


def probability_backtest(trading_param, silence = False):
    qty = trading_param.qty
    half_spread = trading_param.half_spread
    position = 0
    cash = 0.0
    equity_curve = []

    for i, row in df.iterrows():
        mid = row['mid']
        best_bid = row['best_bid']
        best_ask = row['best_ask']

        bid = mid - half_spread
        ask = mid + half_spread

        if random.random() < trading_param.fill_prob:
            if random.random() < 0.5:
                position -= qty
                cash += ask * qty
            else: 
                position += qty
                cash -= bid * qty

        equity = cash + position * mid
        equity_curve.append (equity)

    plt.plot(df['timestamp'], equity_curve)
    plt.title('Equity curve – constant-spread market maker')
    plt.xlabel('Time')
    plt.ylabel('USDT')
    plt.grid()
    if silence == False:
        trading_param.print_para()
        print(f'final profit: {cash + position * mid}')
        plt.show()

    return cash + position * mid

def multi_test(param: trading_param, n = 100):
    results = np.zeros(n)
    for i in range(n):
        results[i] = probability_backtest(param, True)
    param.print_para()
    print(f'Mean profit: {results.mean():.4f}, Std: {results.std():.4f}')


class downloaded_data_backtest: 
    def __init__(self, trading_param, trade_path = 'Python/Algotrading_learning/BTCUSDT-aggTrades-2026-05-23.csv', result = False, graph = False):
        self.trading_param = trading_param
        self.trade_path = trade_path
        self.result = result
        self.graph = graph
    def market_making(self):
        minMaxPos = [0, 0]
        df_trades = pd.read_csv(self.trade_path)
        df_trades['timestamp'] = pd.to_datetime(df_trades['transact_time'], unit='ms')
        trading_param = self.trading_param
        qty = trading_param.qty
        half_spread = trading_param.half_spread
        gamma = self.trading_param.gamma
        position = 0.0
        cash = 0.0
        reser_price = None
        equity_curve = []
        pos_limit = trading_param.pos_limit
        hit_pos_limit = False


        best_bid = None
        best_ask = None

        for _, trade in df_trades.iterrows():
            price = trade['price']
            is_buyer_maker = trade['is_buyer_maker']
            

        # Update best bid/ask from this trade
            if is_buyer_maker:
                best_bid = price      # seller taker hit a resting bid
            else:
                best_ask = price      # buyer taker hit a resting ask

        # Only quote when we have both sides
            if best_bid is not None and best_ask is not None:
                mid = (best_bid + best_ask) / 2
                reser_price = mid - gamma * position
                bid = reser_price - half_spread
                ask = reser_price + half_spread

            
            # Could this trade have filled our resting orders?
                if not is_buyer_maker and ask <= price:
                # our ask was lifted → we sell
                    position -= qty
                    cash += ask * qty
                elif is_buyer_maker and bid >= price:
                # our bid was hit → we buy
                    position += qty
                    cash -= bid * qty

        # Mark‑to‑market equity (use last known mid if available)
            if self.graph:
                if best_bid is not None and best_ask is not None:
                    equity = cash + position * (best_bid + best_ask) / 2
                    equity_curve.append(equity)

            if position < minMaxPos[0]:
                minMaxPos[0] = position
            if position > minMaxPos[1]:
                minMaxPos[1] = position
            if minMaxPos[0] < -1 * pos_limit or minMaxPos[1] > pos_limit:
                hit_pos_limit = True
                break
        if self.result:
            trading_param.print_para()
            if hit_pos_limit == False:
                print(f'Final position: {position:.4f} BTC')
                print(f'Final cash: {cash:.2f} USDT')
                print(f'final profit: {equity_curve[-1]:.2f}')
                print(f'Record lowest position: {minMaxPos[0]}, Record highest position: {minMaxPos[1]}')
            if hit_pos_limit == True:
                print(f"Hit position limit of +-{pos_limit}")
        if self.graph:
            plt.plot(df_trades['timestamp'][:len(equity_curve)], equity_curve)
            plt.title('Equity curve – trade‑driven market maker')
            plt.xlabel('Time')
            plt.ylabel('USDT')
            plt.grid()
            plt.xticks(rotation=45)
            plt.tight_layout()
            plt.show()

        return equity_curve[-1] if equity_curve else 0.0

def main():
    #   def __init__(self, half_spread = 0.05, qty = 0.001, fill_prob = 0.1)
    gamma_list = [0.001, 0.01, 0.1, 1]
    half_spread_list = [0.05, 0.1, 0.2, 0.5, 1]
    for g in gamma_list:
        for s in half_spread_list:
            para = trading_param(half_spread=s, qty = 0.001, fill_prob=0, gamma = g, pos_limit=10)
            day0523 = downloaded_data_backtest(para, 'Python/Algotrading_learning/BTCUSDT-aggTrades-2026-05-23.csv', True, False)
            day0523.market_making()

if __name__ == '__main__':
    main()