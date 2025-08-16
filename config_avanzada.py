#!/usr/bin/env python3
"""
Configuración avanzada para el bot de trading de Deriv
Personaliza qué índices analizar y parámetros de la estrategia
"""

# === CONFIGURACIÓN DE SÍMBOLOS ===
# Todos los índices sintéticos disponibles en Deriv
AVAILABLE_BOOM_INDICES = [
    "BOOM100",   # Spike cada ~100 ticks en promedio
    "BOOM300",   # Spike cada ~300 ticks en promedio  
    "BOOM500",   # Spike cada ~500 ticks en promedio
    "BOOM600",   # Spike cada ~600 ticks en promedio
    "BOOM900",   # Spike cada ~900 ticks en promedio
    "BOOM1000",  # Spike cada ~1000 ticks en promedio
    "BOOM3000"   # Spike cada ~3000 ticks en promedio
]

AVAILABLE_CRASH_INDICES = [
    "CRASH100",  # Spike cada ~100 ticks en promedio
    "CRASH300",  # Spike cada ~300 ticks en promedio
    "CRASH500",  # Spike cada ~500 ticks en promedio
    "CRASH600",  # Spike cada ~600 ticks en promedio
    "CRASH900",  # Spike cada ~900 ticks en promedio
    "CRASH1000", # Spike cada ~1000 ticks en promedio
    "CRASH3000"  # Spike cada ~3000 ticks en promedio
]

# === CONFIGURACIÓN DE ESTRATEGIA ===
STRATEGY_CONFIG = {
    # Confianza mínima para enviar señales (70-95%)
    "min_confidence": 75,
    
    # Intervalo entre ciclos de análisis (en segundos)
    "signal_interval": 300,  # 5 minutos
    
    # Número mínimo de confirmaciones técnicas requeridas
    "min_confirmations": 3,
    
    # Configuración de indicadores
    "indicators": {
        "rsi_periods": [9, 14],          # Períodos para RSI
        "stochastic": {"k": 14, "d": 3}, # Configuración estocástico
        "bollinger_bands": {"period": 20, "std_dev": 2},  # Bandas de Bollinger
        "moving_averages": [9, 21, 50],  # Períodos de medias móviles
        "ema_periods": [12, 26]          # EMAs para MACD
    },
    
    # Configuración específica para cada tipo de índice
    "boom_settings": {
        "spike_threshold_multiplier": 2.0,  # Multiplicador para detectar spikes
        "accumulation_periods": 20,         # Períodos para detectar acumulación
        "volatility_weight": 1.2            # Peso para análisis de volatilidad
    },
    
    "crash_settings": {
        "spike_threshold_multiplier": 2.0,
        "distribution_periods": 20,
        "volatility_weight": 1.2
    }
}

# === CONFIGURACIÓN DE MERCADOS RECOMENDADA ===
# Para traders principiantes
BEGINNER_SYMBOLS = ["BOOM500", "CRASH500", "BOOM1000", "CRASH1000"]

# Para traders experimentados (más volatilidad)
ADVANCED_SYMBOLS = AVAILABLE_BOOM_INDICES + AVAILABLE_CRASH_INDICES

# Para análisis rápido (índices más activos)
FAST_SYMBOLS = ["BOOM100", "BOOM300", "CRASH100", "CRASH300"]

# Para análisis conservador (menos spikes)
CONSERVATIVE_SYMBOLS = ["BOOM1000", "BOOM3000", "CRASH1000", "CRASH3000"]

# === CONFIGURACIÓN ACTIVA ===
# Cambia esta variable para usar diferentes conjuntos de símbolos
ACTIVE_SYMBOL_SET = "ADVANCED"  # Opciones: "BEGINNER", "ADVANCED", "FAST", "CONSERVATIVE"

def get_symbols_for_analysis():
    """Obtener símbolos según configuración activa"""
    symbol_sets = {
        "BEGINNER": BEGINNER_SYMBOLS,
        "ADVANCED": ADVANCED_SYMBOLS,
        "FAST": FAST_SYMBOLS,
        "CONSERVATIVE": CONSERVATIVE_SYMBOLS
    }
    
    return symbol_sets.get(ACTIVE_SYMBOL_SET, ADVANCED_SYMBOLS)

def get_symbol_info():
    """Información sobre características de cada índice"""
    return {
        # BOOM Indices
        "BOOM100": {"volatility": "muy_alta", "spikes": "muy_frecuentes", "recomendado": "expertos"},
        "BOOM300": {"volatility": "alta", "spikes": "frecuentes", "recomendado": "intermedios"},
        "BOOM500": {"volatility": "media", "spikes": "moderados", "recomendado": "principiantes"},
        "BOOM600": {"volatility": "media", "spikes": "moderados", "recomendado": "principiantes"},
        "BOOM900": {"volatility": "baja", "spikes": "poco_frecuentes", "recomendado": "conservadores"},
        "BOOM1000": {"volatility": "baja", "spikes": "poco_frecuentes", "recomendado": "conservadores"},
        "BOOM3000": {"volatility": "muy_baja", "spikes": "raros", "recomendado": "muy_conservadores"},
        
        # CRASH Indices  
        "CRASH100": {"volatility": "muy_alta", "spikes": "muy_frecuentes", "recomendado": "expertos"},
        "CRASH300": {"volatility": "alta", "spikes": "frecuentes", "recomendado": "intermedios"},
        "CRASH500": {"volatility": "media", "spikes": "moderados", "recomendado": "principiantes"},
        "CRASH600": {"volatility": "media", "spikes": "moderados", "recomendado": "principiantes"},
        "CRASH900": {"volatility": "baja", "spikes": "poco_frecuentes", "recomendado": "conservadores"},
        "CRASH1000": {"volatility": "baja", "spikes": "poco_frecuentes", "recomendado": "conservadores"},
        "CRASH3000": {"volatility": "muy_baja", "spikes": "raros", "recomendado": "muy_conservadores"}
    }

def print_configuration_summary():
    """Imprimir resumen de configuración actual"""
    symbols = get_symbols_for_analysis()
    
    print("=== CONFIGURACIÓN DEL BOT AVANZADO ===")
    print(f"Conjunto de símbolos: {ACTIVE_SYMBOL_SET}")
    print(f"Total de índices: {len(symbols)}")
    print(f"Confianza mínima: {STRATEGY_CONFIG['min_confidence']}%")
    print(f"Intervalo de análisis: {STRATEGY_CONFIG['signal_interval']}s")
    print(f"Confirmaciones requeridas: {STRATEGY_CONFIG['min_confirmations']}")
    print("\nÍndices a analizar:")
    for symbol in symbols:
        print(f"  - {symbol}")
    print("=" * 40)

if __name__ == "__main__":
    print_configuration_summary()