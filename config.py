"""
Configuración del bot de trading
"""

import os
from typing import List
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

class Config:
    """Clase de configuración del bot"""
    
    def __init__(self):
        # Configuración de Telegram
        self.BOT_TOKEN = os.getenv("BOT_TOKEN")
        self.CHAT_ID = os.getenv("CHAT_ID")
        
        # Configuración de Deriv API
        self.DERIV_APP_ID = int(os.getenv("DERIV_APP_ID", "1089"))
        self.DERIV_API_TOKEN = os.getenv("DERIV_API_TOKEN")
        self.DERIV_WS_URL = f"wss://ws.derivws.com/websockets/v3?app_id={self.DERIV_APP_ID}"
        
        # Configuración de trading
        symbols_str = os.getenv("SYMBOLS", "BOOM300,BOOM500,CRASH300,CRASH500")
        self.SYMBOLS = [s.strip().upper() for s in symbols_str.split(",")]
        
        self.SIGNAL_INTERVAL = int(os.getenv("SIGNAL_INTERVAL", "300"))  # 5 minutos
        self.AUTO_SIGNALS = os.getenv("AUTO_SIGNALS", "true").lower() == "true"
        
        # Configuración de análisis técnico
        self.RSI_PERIOD = 14
        self.RSI_OVERBOUGHT = 70
        self.RSI_OVERSOLD = 30
        
        self.MACD_FAST = 12
        self.MACD_SLOW = 26
        self.MACD_SIGNAL = 9
        
        self.SMA_SHORT = 20
        self.SMA_LONG = 50
        
        # Configuración de logging
        self.LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
        
        # Mapeo de símbolos Deriv
        self.DERIV_SYMBOL_MAP = {
            "BOOM300": "BOOM300",
            "BOOM500": "BOOM500", 
            "BOOM600": "BOOM600",
            "BOOM900": "BOOM900",
            "BOOM1000": "BOOM1000",
            "CRASH300": "CRASH300",
            "CRASH500": "CRASH500",
            "CRASH600": "CRASH600", 
            "CRASH900": "CRASH900",
            "CRASH1000": "CRASH1000"
        }
    
    def validate(self) -> bool:
        """Validar configuración"""
        required_vars = [
            ("BOT_TOKEN", self.BOT_TOKEN),
            ("CHAT_ID", self.CHAT_ID)
        ]
        
        missing_vars = []
        for var_name, var_value in required_vars:
            if not var_value:
                missing_vars.append(var_name)
        
        if missing_vars:
            print(f"❌ Variables de entorno faltantes: {', '.join(missing_vars)}")
            return False
        
        # Validar símbolos
        invalid_symbols = []
        for symbol in self.SYMBOLS:
            if symbol not in self.DERIV_SYMBOL_MAP:
                invalid_symbols.append(symbol)
        
        if invalid_symbols:
            print(f"⚠️ Símbolos no válidos: {', '.join(invalid_symbols)}")
            print(f"✅ Símbolos válidos: {', '.join(self.DERIV_SYMBOL_MAP.keys())}")
        
        return True
    
    def get_deriv_symbol(self, symbol: str) -> str:
        """Obtener símbolo de Deriv"""
        return self.DERIV_SYMBOL_MAP.get(symbol.upper(), symbol)
