import streamlit as st
import websocket
import json
import numpy as np
from sklearn.linear_model import LinearRegression
import threading
import time


def calculate_fee(order_value_usd, fee_rate=0.001):
    return order_value_usd * fee_rate

X_train = np.array([[10], [20], [30], [40], [50]])
y_train = np.array([0.05, 0.1, 0.2, 0.4, 0.6])
slip_model = LinearRegression().fit(X_train, y_train)

def predict_slippage(order_size):
    return slip_model.predict([[order_size]])[0]

def market_impact(order_size, eta=0.01, gamma=0.002):
    return eta * order_size + gamma * order_size


ORDER_VALUE_USD = 100
SOCKET = "wss://ws.gomarket-cpp.goquant.io/ws/l2-orderbook/okx/BTC-USDT"

order_data = {
    "timestamp": "",
    "mid_price": 0,
    "quantity": 0,
    "fee": 0,
    "slippage": 0,
    "impact": 0,
    "net_cost": 0
}


def on_message(ws, message):
    try:
        data = json.loads(message)
        if not data["bids"] or not data["asks"]:
            return

        best_bid = float(data["bids"][0][0])
        best_ask = float(data["asks"][0][0])
        timestamp = data["timestamp"]

        mid_price = (best_bid + best_ask) / 2
        quantity = ORDER_VALUE_USD / mid_price
        fee = calculate_fee(ORDER_VALUE_USD)
        slippage = predict_slippage(ORDER_VALUE_USD) * ORDER_VALUE_USD
        impact = market_impact(ORDER_VALUE_USD)
        net_cost = fee + slippage + impact

        
        order_data["timestamp"] = timestamp
        order_data["mid_price"] = mid_price
        order_data["quantity"] = quantity
        order_data["fee"] = fee
        order_data["slippage"] = slippage
        order_data["impact"] = impact
        order_data["net_cost"] = net_cost

        print(f"✅ Updated: Mid=${mid_price:.2f} | Qty={quantity:.6f} BTC")

    except Exception as e:
        print(" Tick error:", e)

def start_websocket():
    ws = websocket.WebSocketApp(
        SOCKET,
        on_message=on_message,
        on_error=lambda w,e: print(" WS Error:", e),
        on_close=lambda w,c,m: print(" WS Closed"),
        on_open=lambda w: print(" WS Connected")
    )
    ws.run_forever()


threading.Thread(target=start_websocket, daemon=True).start()


st.set_page_config(page_title="GoQuant Trade Simulator", layout="wide")
st.title(" GoQuant Trade Simulator")
st.caption("Live simulation of trading a $100 market order on OKX BTC-USDT using real-time L2 orderbook data.")


placeholder = st.empty()

while True:
    with placeholder.container():
        col1, col2 = st.columns(2)

        with col1:
            st.header("Input Parameters")
            st.markdown("**Exchange**: OKX")
            st.markdown("**Asset**: BTC-USDT")
            st.markdown(f"**Order Value**: ${ORDER_VALUE_USD}")
            st.markdown("**Order Type**: Market")
            st.markdown("**Fee Tier**: 0.1% Taker")

        with col2:
            st.header("📤 Output Metrics")
            st.metric("Mid Price", f"${order_data['mid_price']:.2f}")
            st.metric("Quantity (BTC)", f"{order_data['quantity']:.6f}")
            st.metric("Slippage", f"${order_data['slippage']:.2f}")
            st.metric("Fee", f"${order_data['fee']:.2f}")
            st.metric("Market Impact", f"${order_data['impact']:.2f}")
            st.metric("Net Cost", f"${order_data['net_cost']:.2f}")
            st.markdown(f"⏱️ **Last Updated**: `{order_data['timestamp']}`")

        st.markdown(" Auto-refreshing every 2 seconds...")
    time.sleep(2)










