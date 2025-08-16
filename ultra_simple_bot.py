#!/usr/bin/env python3
"""
Bot de Telegram ultraligero para señales de trading de Deriv
Solo usa pandas y cálculos manuales de indicadores técnicos
"""

import asyncio
import json
import logging
import os
import websockets
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
import aiohttp

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class SimpleTelegramBot:
    """Bot de Telegram simplificado usando API directa"""
    
    def __init__(self, bot_token: str, chat_id: str):
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.base_url = f"https://api.telegram.org/bot{bot_token}"
        
    async def send_message(self, text: str) -> bool:
        """Enviar mensaje usando HTTP API"""
        try:
            url = f"{self.base_url}/sendMessage"
            data = {
                "chat_id": self.chat_id,
                "text": text,
                "parse_mode": "Markdown"
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(url, json=data) as response:
                    if response.status == 200:
                        logger.info("Mensaje enviado exitosamente")
                        return True
                    else:
                        logger.error(f"Error enviando mensaje: {response.status}")
                        return False
                        
        except Exception as e:
            logger.error(f"Error en send_message: {e}")
            return False

class SimpleDerivAPI:
    """Cliente simplificado para Deriv API"""
    
    def __init__(self, app_id: int = 1089):
        self.app_id = app_id
        self.ws_url = f"wss://ws.derivws.com/websockets/v3?app_id={app_id}"
        self.websocket = None
        self.request_id = 0
        
    async def connect(self):
        """Conectar al WebSocket"""
        try:
            self.websocket = await websockets.connect(self.ws_url)
            logger.info("Conectado a Deriv API")
            return True
        except Exception as e:
            logger.error(f"Error conectando a Deriv API: {e}")
            return False
    
    async def disconnect(self):
        """Desconectar WebSocket"""
        if self.websocket:
            await self.websocket.close()
            
    def _get_request_id(self):
        """Generar ID de solicitud"""
        self.request_id += 1
        return self.request_id
    
    async def get_historical_data(self, symbol: str, count: int = 100) -> Optional[List[Dict]]:
        """Obtener datos históricos simplificados"""
        try:
            if not self.websocket:
                await self.connect()
            
            request = {
                "ticks_history": symbol,
                "count": count,
                "end": "latest",
                "req_id": self._get_request_id()
            }
            
            await self.websocket.send(json.dumps(request))
            
            # Esperar respuesta
            response_text = await self.websocket.recv()
            response = json.loads(response_text)
            
            if "history" in response:
                history = response["history"]
                prices = history.get("prices", [])
                times = history.get("times", [])
                
                data = []
                for price, timestamp in zip(prices, times):
                    data.append({
                        "timestamp": timestamp,
                        "price": float(price),
                        "close": float(price)
                    })
                
                return data
            
            return None
            
        except Exception as e:
            logger.error(f"Error obteniendo datos históricos: {e}")
            return None

class ManualTechnicalAnalysis:
    """Análisis técnico con cálculos manuales"""
    
    def calculate_rsi(self, prices: List[float], period: int = 14) -> Optional[float]:
        """Calcular RSI manualmente"""
        try:
            if len(prices) < period + 1:
                return None
            
            deltas = np.diff(prices)
            gains = np.where(deltas > 0, deltas, 0)
            losses = np.where(deltas < 0, -deltas, 0)
            
            avg_gain = np.mean(gains[-period:])
            avg_loss = np.mean(losses[-period:])
            
            if avg_loss == 0:
                return 100
            
            rs = avg_gain / avg_loss
            rsi = 100 - (100 / (1 + rs))
            
            return float(rsi)
            
        except Exception as e:
            logger.error(f"Error calculando RSI: {e}")
            return None
    
    def calculate_sma(self, prices: List[float], period: int) -> Optional[float]:
        """Calcular media móvil simple"""
        try:
            if len(prices) < period:
                return None
            
            return float(np.mean(prices[-period:]))
            
        except Exception as e:
            logger.error(f"Error calculando SMA: {e}")
            return None
    
    def calculate_ema(self, prices: List[float], period: int) -> Optional[float]:
        """Calcular media móvil exponencial"""
        try:
            if len(prices) < period:
                return None
            
            alpha = 2 / (period + 1)
            ema = prices[0]
            
            for price in prices[1:]:
                ema = alpha * price + (1 - alpha) * ema
            
            return float(ema)
            
        except Exception as e:
            logger.error(f"Error calculando EMA: {e}")
            return None
    
    def calculate_macd(self, prices: List[float], fast: int = 12, slow: int = 26, signal: int = 9) -> Optional[float]:
        """Calcular MACD básico"""
        try:
            if len(prices) < slow:
                return None
            
            ema_fast = self.calculate_ema(prices, fast)
            ema_slow = self.calculate_ema(prices, slow)
            
            if ema_fast is None or ema_slow is None:
                return None
            
            macd = ema_fast - ema_slow
            return float(macd)
            
        except Exception as e:
            logger.error(f"Error calculando MACD: {e}")
            return None
    
    def calculate_indicators(self, data: List[Dict]) -> Dict[str, Any]:
        """Calcular todos los indicadores"""
        try:
            if len(data) < 50:
                return {}
            
            prices = [item["close"] for item in data]
            current_price = prices[-1]
            
            # Calcular indicadores
            rsi = self.calculate_rsi(prices)
            sma_20 = self.calculate_sma(prices, 20)
            sma_50 = self.calculate_sma(prices, 50)
            ema_12 = self.calculate_ema(prices, 12)
            ema_26 = self.calculate_ema(prices, 26)
            macd = self.calculate_macd(prices)
            
            return {
                "price": current_price,
                "rsi": rsi,
                "sma_20": sma_20,
                "sma_50": sma_50,
                "ema_12": ema_12,
                "ema_26": ema_26,
                "macd": macd
            }
            
        except Exception as e:
            logger.error(f"Error calculando indicadores: {e}")
            return {}
    
    def generate_signal(self, indicators: Dict[str, Any], symbol: str) -> str:
        """Generar señal de trading"""
        try:
            price = indicators.get("price", 0)
            rsi = indicators.get("rsi")
            sma_20 = indicators.get("sma_20")
            sma_50 = indicators.get("sma_50")
            macd = indicators.get("macd")
            
            # Análisis de señales
            signals = []
            score = 0
            
            # RSI Analysis
            if rsi is not None:
                if rsi > 70:
                    signals.append(f"🔴 RSI Sobrecompra ({rsi:.1f})")
                    if "BOOM" in symbol.upper():
                        score -= 2  # En Boom, sobrecompra es más significativa
                    else:
                        score -= 1
                elif rsi < 30:
                    signals.append(f"🟢 RSI Sobreventa ({rsi:.1f})")
                    if "CRASH" in symbol.upper():
                        score += 2  # En Crash, sobreventa es más significativa
                    else:
                        score += 1
                else:
                    signals.append(f"🟡 RSI Neutral ({rsi:.1f})")
            
            # SMA Trend Analysis
            if sma_20 and sma_50 and price:
                if price > sma_20 > sma_50:
                    signals.append("🟢 Tendencia Alcista Fuerte")
                    score += 2
                elif price > sma_20:
                    signals.append("🟢 Precio sobre SMA20")
                    score += 1
                elif price < sma_20 < sma_50:
                    signals.append("🔴 Tendencia Bajista Fuerte")
                    score -= 2
                else:
                    signals.append("🔴 Precio bajo SMA20")
                    score -= 1
            
            # MACD Analysis
            if macd is not None:
                if macd > 0:
                    signals.append(f"🟢 MACD Positivo ({macd:.5f})")
                    score += 1
                else:
                    signals.append(f"🔴 MACD Negativo ({macd:.5f})")
                    score -= 1
            
            # Volatility consideration for Boom/Crash
            if "BOOM" in symbol.upper():
                volatility_note = "📈 Mercado de Spikes Alcistas"
                if score > 0:
                    score += 1  # Boost bullish signals for BOOM
            elif "CRASH" in symbol.upper():
                volatility_note = "📉 Mercado de Spikes Bajistas"
                if score < 0:
                    score -= 1  # Boost bearish signals for CRASH
            else:
                volatility_note = "📊 Mercado Sintético"
            
            # Determinar acción
            if score >= 3:
                action = "🟢 SEÑAL FUERTE DE COMPRA"
                confidence = min(90, 70 + (score * 3))
            elif score >= 1:
                action = "🟢 SEÑAL DE COMPRA"
                confidence = min(80, 60 + (score * 5))
            elif score <= -3:
                action = "🔴 SEÑAL FUERTE DE VENTA"
                confidence = min(90, 70 + (abs(score) * 3))
            elif score <= -1:
                action = "🔴 SEÑAL DE VENTA"
                confidence = min(80, 60 + (abs(score) * 5))
            else:
                action = "🟡 MANTENER - SIN SEÑAL CLARA"
                confidence = 50
            
            # Formatear mensaje
            message = f"""🚨 *SEÑAL DE TRADING - {symbol}*

{action}
🎯 *Confianza:* `{confidence}%`

💰 *Precio Actual:* `{price:.5f}`

{volatility_note}

📊 *ANÁLISIS TÉCNICO:*
{chr(10).join([f"• {s}" for s in signals])}

📈 *PUNTUACIÓN TÉCNICA:* `{score}/10`

⚠️ *ADVERTENCIA:* 
• Solo para fines educativos
• Los índices sintéticos son altamente volátiles
• Use gestión de riesgo apropiada

⏰ `{datetime.now().strftime('%d/%m/%Y %H:%M:%S')}`"""
            
            return message
            
        except Exception as e:
            logger.error(f"Error generando señal: {e}")
            return f"❌ Error generando señal para {symbol}"

class UltraSimpleTradingBot:
    """Bot de trading ultraligero"""
    
    def __init__(self):
        # Configuración desde variables de entorno
        self.bot_token = os.getenv("BOT_TOKEN")
        self.chat_id = os.getenv("CHAT_ID")
        self.symbols = os.getenv("SYMBOLS", "BOOM500,CRASH500").split(",")
        self.interval = int(os.getenv("SIGNAL_INTERVAL", "300"))  # 5 minutos por defecto
        self.auto_signals = os.getenv("AUTO_SIGNALS", "true").lower() == "true"
        
        # Componentes
        self.telegram_bot = None
        self.deriv_api = SimpleDerivAPI()
        self.technical_analysis = ManualTechnicalAnalysis()
        
    async def initialize(self):
        """Inicializar bot"""
        if not self.bot_token or not self.chat_id:
            logger.error("BOT_TOKEN y CHAT_ID son requeridos")
            return False
        
        self.telegram_bot = SimpleTelegramBot(self.bot_token, self.chat_id)
        
        # Conectar a Deriv API
        connected = await self.deriv_api.connect()
        if not connected:
            logger.error("No se pudo conectar a Deriv API")
            return False
        
        # Enviar mensaje de inicio
        start_message = f"""🚀 *BOT DE TRADING DERIV INICIADO*

🎯 *Configuración:*
• Símbolos: `{', '.join(self.symbols)}`
• Intervalo: `{self.interval}s`
• Señales Auto: `{'✅' if self.auto_signals else '❌'}`

🔄 Generando señales para índices Boom & Crash...
"""
        
        await self.telegram_bot.send_message(start_message)
        logger.info("Bot inicializado correctamente")
        
        return True
    
    async def generate_signal_for_symbol(self, symbol: str):
        """Generar señal para un símbolo"""
        try:
            logger.info(f"Analizando {symbol}")
            
            # Obtener datos históricos
            data = await self.deriv_api.get_historical_data(symbol, 100)
            
            if not data:
                logger.warning(f"No hay datos disponibles para {symbol}")
                return
            
            # Calcular indicadores técnicos
            indicators = self.technical_analysis.calculate_indicators(data)
            
            if not indicators:
                logger.warning(f"No se pudieron calcular indicadores para {symbol}")
                return
            
            # Generar señal
            signal_message = self.technical_analysis.generate_signal(indicators, symbol)
            
            # Enviar solo señales de compra/venta (no mantener)
            if "🟢 SEÑAL" in signal_message or "🔴 SEÑAL" in signal_message:
                await self.telegram_bot.send_message(signal_message)
                logger.info(f"Señal enviada para {symbol}")
            else:
                logger.info(f"Sin señal clara para {symbol}")
            
        except Exception as e:
            logger.error(f"Error procesando {symbol}: {e}")
    
    async def run_signal_loop(self):
        """Loop principal de generación de señales"""
        logger.info(f"Iniciando generación automática cada {self.interval}s")
        
        while True:
            try:
                logger.info("--- Nuevo ciclo de análisis ---")
                
                for symbol in self.symbols:
                    symbol = symbol.strip()
                    if symbol:
                        await self.generate_signal_for_symbol(symbol)
                        await asyncio.sleep(3)  # Pausa entre símbolos
                
                logger.info(f"Ciclo completado. Esperando {self.interval}s...")
                await asyncio.sleep(self.interval)
                
            except Exception as e:
                logger.error(f"Error en loop principal: {e}")
                await asyncio.sleep(60)  # Espera 1 minuto en caso de error
    
    async def start(self):
        """Iniciar bot"""
        try:
            if not await self.initialize():
                logger.error("Fallo en inicialización")
                return
            
            if self.auto_signals:
                await self.run_signal_loop()
            else:
                logger.info("Señales automáticas deshabilitadas. Manteniendo conexión...")
                while True:
                    await asyncio.sleep(3600)  # Mantener vivo
                    
        except KeyboardInterrupt:
            logger.info("Bot detenido por usuario")
        except Exception as e:
            logger.error(f"Error crítico: {e}")
        finally:
            await self.deriv_api.disconnect()

async def main():
    """Función principal"""
    logger.info("=== BOT DE TRADING DERIV ===")
    bot = UltraSimpleTradingBot()
    await bot.start()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nBot detenido")