"""
Utilidades y funciones auxiliares
"""

import logging
import os
from datetime import datetime
from typing import Union

def setup_logging():
    """Configurar sistema de logging"""
    log_level = os.getenv('LOG_LEVEL', 'INFO').upper()
    
    # Configurar formato de logging
    log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    date_format = '%Y-%m-%d %H:%M:%S'
    
    # Configurar logging básico
    logging.basicConfig(
        level=getattr(logging, log_level, logging.INFO),
        format=log_format,
        datefmt=date_format,
        handlers=[
            logging.StreamHandler(),  # Console output
            logging.FileHandler('trading_bot.log', encoding='utf-8')  # File output
        ]
    )
    
    # Reducir verbosidad de librerías externas
    logging.getLogger('websockets').setLevel(logging.WARNING)
    logging.getLogger('telegram').setLevel(logging.WARNING)
    logging.getLogger('httpx').setLevel(logging.WARNING)

def format_price(price: Union[float, int], decimals: int = 5) -> str:
    """Formatear precio con número apropiado de decimales"""
    try:
        if price is None:
            return "N/A"
        
        price = float(price)
        
        # Para precios muy pequeños, usar más decimales
        if price < 1:
            return f"{price:.{decimals}f}"
        elif price < 100:
            return f"{price:.4f}"
        else:
            return f"{price:,.2f}"
            
    except (ValueError, TypeError):
        return "N/A"

def format_percentage(percentage: Union[float, int], decimals: int = 2) -> str:
    """Formatear porcentaje con color y símbolo"""
    try:
        if percentage is None:
            return "N/A"
        
        percentage = float(percentage)
        
        if percentage > 0:
            return f"🟢 +{percentage:.{decimals}f}%"
        elif percentage < 0:
            return f"🔴 {percentage:.{decimals}f}%"
        else:
            return f"🟡 {percentage:.{decimals}f}%"
            
    except (ValueError, TypeError):
        return "N/A"

def format_timestamp(timestamp: Union[int, float, datetime]) -> str:
    """Formatear timestamp a string legible"""
    try:
        if isinstance(timestamp, datetime):
            return timestamp.strftime('%Y-%m-%d %H:%M:%S')
        elif isinstance(timestamp, (int, float)):
            dt = datetime.fromtimestamp(timestamp)
            return dt.strftime('%Y-%m-%d %H:%M:%S')
        else:
            return str(timestamp)
    except (ValueError, TypeError, OSError):
        return "N/A"

def validate_symbol(symbol: str, valid_symbols: list) -> bool:
    """Validar si un símbolo es válido"""
    try:
        return symbol.upper() in [s.upper() for s in valid_symbols]
    except (AttributeError, TypeError):
        return False

def safe_float_conversion(value: any, default: float = 0.0) -> float:
    """Conversión segura a float"""
    try:
        return float(value)
    except (ValueError, TypeError):
        return default

def safe_int_conversion(value: any, default: int = 0) -> int:
    """Conversión segura a int"""
    try:
        return int(value)
    except (ValueError, TypeError):
        return default

def truncate_string(text: str, max_length: int = 100) -> str:
    """Truncar string a longitud máxima"""
    try:
        if len(text) <= max_length:
            return text
        return text[:max_length-3] + "..."
    except (AttributeError, TypeError):
        return str(text)[:max_length]

def get_emoji_for_trend(trend: str) -> str:
    """Obtener emoji para tipo de tendencia"""
    emoji_map = {
        'BULLISH': '🟢📈',
        'BEARISH': '🔴📉',
        'NEUTRAL': '🟡➡️',
        'SIDEWAYS': '🟡↔️'
    }
    return emoji_map.get(trend.upper(), '❓')

def get_risk_emoji(risk_level: str) -> str:
    """Obtener emoji para nivel de riesgo"""
    risk_emojis = {
        'LOW': '🟢🔒',
        'MEDIUM': '🟡⚠️',
        'HIGH': '🔴⚡'
    }
    return risk_emojis.get(risk_level.upper(), '❓')

def format_volume(volume: Union[float, int]) -> str:
    """Formatear volumen en formato legible"""
    try:
        volume = float(volume)
        
        if volume >= 1_000_000_000:
            return f"{volume / 1_000_000_000:.1f}B"
        elif volume >= 1_000_000:
            return f"{volume / 1_000_000:.1f}M"
        elif volume >= 1_000:
            return f"{volume / 1_000:.1f}K"
        else:
            return f"{volume:.0f}"
            
    except (ValueError, TypeError):
        return "N/A"

def calculate_risk_reward_ratio(entry_price: float, stop_loss: float, take_profit: float) -> float:
    """Calcular ratio riesgo/beneficio"""
    try:
        entry_price = float(entry_price)
        stop_loss = float(stop_loss)
        take_profit = float(take_profit)
        
        risk = abs(entry_price - stop_loss)
        reward = abs(take_profit - entry_price)
        
        if risk == 0:
            return 0
        
        return reward / risk
        
    except (ValueError, TypeError, ZeroDivisionError):
        return 0

def is_market_hours() -> bool:
    """Verificar si es horario de mercado (para índices sintéticos siempre es True)"""
    # Los índices sintéticos operan 24/7
    return True

def get_timeframe_description(timeframe: str) -> str:
    """Obtener descripción legible del timeframe"""
    timeframe_map = {
        '1m': '1 minuto',
        '5m': '5 minutos',
        '15m': '15 minutos',
        '30m': '30 minutos',
        '1h': '1 hora',
        '4h': '4 horas',
        '1d': '1 día'
    }
    return timeframe_map.get(timeframe.lower(), timeframe)

class Logger:
    """Clase helper para logging contextual"""
    
    def __init__(self, name: str):
        self.logger = logging.getLogger(name)
    
    def log_trade_signal(self, symbol: str, action: str, confidence: float):
        """Log específico para señales de trading"""
        self.logger.info(f"SIGNAL: {symbol} - {action} (Confidence: {confidence}%)")
    
    def log_api_call(self, endpoint: str, status: str):
        """Log específico para llamadas de API"""
        self.logger.debug(f"API: {endpoint} - {status}")
    
    def log_error_with_context(self, error: Exception, context: dict):
        """Log de errores con contexto adicional"""
        self.logger.error(f"ERROR: {str(error)} | Context: {context}")
