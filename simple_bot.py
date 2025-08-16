#!/usr/bin/env python3
"""
Bot de Telegram simplificado para señales de trading de Deriv - versión sin dependencias complejas
"""

import asyncio
import json
import logging
import os
import websockets
import pandas as pd
import pandas_ta as ta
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
                        "close": float(price),
                        "high": float(price),
                        "low": float(price),
                        "open": float(price),
                        "volume": 1000
                    })
                
                return data
            
            return None
            
        except Exception as e:
            logger.error(f"Error obteniendo datos históricos: {e}")
            return None

class SimpleTechnicalAnalysis:
    """Análisis técnico simplificado"""
    
    def calculate_indicators(self, data: List[Dict]) -> Dict[str, Any]:
        """Calcular indicadores técnicos"""
        try:
            if len(data) < 50:
                return {}
            
            df = pd.DataFrame(data)
            df["close"] = pd.to_numeric(df["close"])
            
            # RSI
            rsi = ta.rsi(df["close"], length=14)
            
            # MACD
            macd_data = ta.macd(df["close"])
            
            # Medias móviles
            sma_20 = ta.sma(df["close"], length=20)
            sma_50 = ta.sma(df["close"], length=50)
            
            # Obtener valores actuales
            current_price = df["close"].iloc[-1]
            current_rsi = rsi.iloc[-1] if not rsi.isna().all() else None
            
            indicators = {
                "price": current_price,
                "rsi": current_rsi,
                "sma_20": sma_20.iloc[-1] if not sma_20.isna().all() else None,
                "sma_50": sma_50.iloc[-1] if not sma_50.isna().all() else None
            }
            
            if macd_data is not None and not macd_data.empty:
                macd_col = "MACD_12_26_9"
                if macd_col in macd_data.columns:
                    indicators["macd"] = macd_data[macd_col].iloc[-1]
            
            return indicators
            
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
            
            # Determinar señal
            signals = []
            score = 0
            
            if rsi is not None:
                if rsi > 70:
                    signals.append("🔴 RSI Sobrecompra")
                    score -= 1
                elif rsi < 30:
                    signals.append("🟢 RSI Sobreventa")
                    score += 1
                else:
                    signals.append("🟡 RSI Neutral")
            
            if sma_20 and sma_50:
                if sma_20 > sma_50:
                    signals.append("🟢 Tendencia Alcista")
                    score += 1
                else:
                    signals.append("🔴 Tendencia Bajista")
                    score -= 1
            
            if macd is not None:
                if macd > 0:
                    signals.append("🟢 MACD Positivo")
                    score += 1
                else:
                    signals.append("🔴 MACD Negativo")
                    score -= 1
            
            # Determinar acción
            if score >= 2:
                action = "🟢 COMPRA"
                confidence = min(85, 60 + (score * 5))
            elif score <= -2:
                action = "🔴 VENTA"
                confidence = min(85, 60 + (abs(score) * 5))
            else:
                action = "🟡 MANTENER"
                confidence = 50
            
            # Formatear mensaje
            message = f"""🚨 *SEÑAL DE TRADING - {symbol}*

{action}
🎯 Confianza: *{confidence}%*

💰 *Precio:* `{price:.5f}`

📈 *ANÁLISIS TÉCNICO*
{chr(10).join([f"• {s}" for s in signals])}

⚠️ *Advertencia:* Señal solo para fines educativos.
No constituye asesoría financiera.

⏰ *Generado:* `{datetime.now().strftime('%H:%M:%S')}`"""
            
            return message
            
        except Exception as e:
            logger.error(f"Error generando señal: {e}")
            return f"❌ Error generando señal para {symbol}"

class SimpleTradingBot:
    """Bot de trading simplificado"""
    
    def __init__(self):
        # Configuración desde variables de entorno
        self.bot_token = os.getenv("BOT_TOKEN")
        self.chat_id = os.getenv("CHAT_ID")
        self.symbols = os.getenv("SYMBOLS", "BOOM500,CRASH500").split(",")
        self.interval = int(os.getenv("SIGNAL_INTERVAL", "300"))
        self.auto_signals = os.getenv("AUTO_SIGNALS", "true").lower() == "true"
        
        # Componentes
        self.telegram_bot = None
        self.deriv_api = SimpleDerivAPI()
        self.technical_analysis = SimpleTechnicalAnalysis()
        
    async def initialize(self):
        """Inicializar bot"""
        if not self.bot_token or not self.chat_id:
            logger.error("BOT_TOKEN y CHAT_ID son requeridos")
            return False
        
        self.telegram_bot = SimpleTelegramBot(self.bot_token, self.chat_id)
        
        # Conectar a Deriv API
        await self.deriv_api.connect()
        
        # Enviar mensaje de inicio
        await self.telegram_bot.send_message("🚀 *Bot de Trading Iniciado*\n\nBot listo para generar señales.")
        
        return True
    
    async def generate_signal_for_symbol(self, symbol: str):
        """Generar señal para un símbolo"""
        try:
            logger.info(f"Generando señal para {symbol}")
            
            # Obtener datos
            data = await self.deriv_api.get_historical_data(symbol)
            
            if not data:
                logger.warning(f"No hay datos para {symbol}")
                return
            
            # Calcular indicadores
            indicators = self.technical_analysis.calculate_indicators(data)
            
            if not indicators:
                logger.warning(f"No se pudieron calcular indicadores para {symbol}")
                return
            
            # Generar señal
            signal_message = self.technical_analysis.generate_signal(indicators, symbol)
            
            # Enviar señal si es de compra o venta
            if "🟢 COMPRA" in signal_message or "🔴 VENTA" in signal_message:
                await self.telegram_bot.send_message(signal_message)
                logger.info(f"Señal enviada para {symbol}")
            
        except Exception as e:
            logger.error(f"Error generando señal para {symbol}: {e}")
    
    async def run_signal_loop(self):
        """Loop principal de señales"""
        logger.info("Iniciando generación automática de señales")
        
        while True:
            try:
                for symbol in self.symbols:
                    await self.generate_signal_for_symbol(symbol.strip())
                    await asyncio.sleep(2)  # Pequeño delay entre símbolos
                
                logger.info(f"Ciclo completado. Esperando {self.interval} segundos...")
                await asyncio.sleep(self.interval)
                
            except Exception as e:
                logger.error(f"Error en loop de señales: {e}")
                await asyncio.sleep(60)
    
    async def start(self):
        """Iniciar bot"""
        if not await self.initialize():
            return
        
        if self.auto_signals:
            await self.run_signal_loop()
        else:
            logger.info("Señales automáticas deshabilitadas")
            await asyncio.sleep(3600)  # Mantener vivo por 1 hora

async def main():
    """Función principal"""
    bot = SimpleTradingBot()
    await bot.start()

if __name__ == "__main__":
    asyncio.run(main())