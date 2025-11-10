import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import threading
import time
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from ibapi.client import EClient
from ibapi.wrapper import EWrapper
from ibapi.contract import Contract
from datetime import datetime
import warnings
warnings.filterwarnings("ignore", category=UserWarning, module="matplotlib")

class IBApp(EWrapper, EClient):

    def __init__(self):
        EClient.__init__(self, self)
        self.connected = False
        self.historical_data = {}

    def error(self, reqId, errorCode, errorString):
        if errorCode == 2176 and 'fractional share' in errorString.lower():
            return
        print(f"Error {reqId} {errorCode} {errorString}")

    def nextValidId(self, orderId):
        self.connected = True
        print("Connected to IBTWS")

    
    def historicalData(self, reqId, bar):
        if reqId not in self.historical_data:
            self.historical_data[reqId] = []
        self.historical_data[reqId].append({
            'date': bar.date,
            'open': bar.open,
            'close': bar.close,
            'high': bar.high,
            'low':bar.low,
            'volume': bar.volume
        })

    def historicalDataEnd(self, reqId, start, end):
        print(f"Historical data has been received for reqId {reqId}")

    class ImpliedVolatilityDashboard:

        def __init__(self, root):
            
            self.root = root

            self.root.title("Implied Volatility Trading Dashboard")
            self.root.geometry("1366x768")

            self.option_data = None
            self.volatility_data = None
            self.current_imlied_vol = None

            ##creamos la licencia del servidor 
            self.ib_app =IBApp()
              ##cada vez que quiera manejar los datos historicos, hago una solicitud al servidor y podre encontrarlos en este campo de la aplicacion 
            self.connected = False 

            self.vol_annualization = 252   

            self.setup_ui()
    def create_equity_contract(self, symbol):
        contract = contract()
        contract.symbol = symbol.upper()
        contract.secType = "STK"
        contract.exchange = "SMART"
        contract.cyrrency = "USD"
        return contract
    ##creamos contrato de IBRK asi sabe que datos enviarnos 
    
    def setup_ui (self):
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        self.root.columnconfig(0, weight=1)
        self.root.rowconfig(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(5, weight=1)
        
        conn_frame = ttk.LabelFrame(main_frame, text="Interactive Brokers Connection", padding="5")
        conn_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10)) 

        