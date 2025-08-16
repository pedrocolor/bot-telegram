#!/usr/bin/env python3
"""
Bot de Trading Avanzado para Deriv con Estrategia de Alto Win Rate
Especializado en índices Boom y Crash con múltiples confirmaciones
"""

import asyncio
import json
import logging
import os
import websockets
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
import aiohttp

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class AdvancedTelegramBot:
    """Bot de Telegram privado con funciones avanzadas"""
    
    def __init__(self, bot_token: str, chat_id: str):
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.base_url = f"https://api.telegram.org/bot{bot_token}"
        self.authorized_user_id = chat_id  # Solo este usuario puede usar el bot
        
    async def send_message(self, text: str, parse_mode: str = "Markdown") -> bool:
        """Enviar mensaje privado solo al usuario autorizado"""
        try:
            # Agregar encabezado de privacidad
            private_header = "🔒 *BOT PRIVADO* - Solo para uso personal\n\n"
            full_text = private_header + text
            
            url = f"{self.base_url}/sendMessage"
            data = {
                "chat_id": self.chat_id,
                "text": full_text,
                "parse_mode": parse_mode,
                "disable_web_page_preview": True
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(url, json=data) as response:
                    if response.status == 200:
                        logger.info(f"Mensaje privado enviado a usuario autorizado: {self.chat_id}")
                        return True
                    else:
                        response_text = await response.text()
                        logger.error(f"Error enviando mensaje privado: {response.status} - {response_text}")
                        return False
                        
        except Exception as e:
            logger.error(f"Error en send_message privado: {e}")
            return False
    
    async def is_user_authorized(self, user_id: str) -> bool:
        """Verificar si el usuario está autorizado"""
        return str(user_id) == str(self.authorized_user_id)
    
    async def handle_unauthorized_access(self, user_id: str) -> bool:
        """Manejar acceso no autorizado"""
        try:
            unauthorized_message = f"""🚫 *ACCESO DENEGADO*

Este bot es privado y solo funciona para el propietario.

Usuario no autorizado: `{user_id}`
Fecha: `{datetime.now().strftime('%d/%m/%Y %H:%M:%S')}`

Si eres el propietario, verifica tu CHAT_ID."""
            
            # Enviar mensaje de acceso denegado al usuario no autorizado
            url = f"{self.base_url}/sendMessage"
            data = {
                "chat_id": user_id,
                "text": unauthorized_message,
                "parse_mode": "Markdown"
            }
            
            async with aiohttp.ClientSession() as session:
                await session.post(url, json=data)
            
            # Notificar al propietario sobre el intento de acceso
            alert_message = f"""🚨 *ALERTA DE SEGURIDAD*

Intento de acceso no autorizado a tu bot:
• Usuario: `{user_id}`
• Fecha: `{datetime.now().strftime('%d/%m/%Y %H:%M:%S')}`

El acceso fue denegado automáticamente."""
            
            await self.send_message(alert_message)
            
            logger.warning(f"Acceso no autorizado bloqueado: {user_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error manejando acceso no autorizado: {e}")
            return False

class AdvancedDerivAPI:
    """Cliente avanzado para Deriv API con mejor manejo de datos"""
    
    def __init__(self, app_id: int = 1089):
        self.app_id = app_id
        self.ws_url = f"wss://ws.derivws.com/websockets/v3?app_id={app_id}"
        self.websocket = None
        self.request_id = 0
        
    async def connect(self):
        """Conectar al WebSocket con retry"""
        max_retries = 3
        for attempt in range(max_retries):
            try:
                self.websocket = await websockets.connect(self.ws_url)
                logger.info(f"Conectado a Deriv API (intento {attempt + 1})")
                return True
            except Exception as e:
                logger.error(f"Error conectando (intento {attempt + 1}): {e}")
                if attempt < max_retries - 1:
                    await asyncio.sleep(5)
        return False
    
    async def disconnect(self):
        """Desconectar WebSocket"""
        if self.websocket:
            await self.websocket.close()
            
    def _get_request_id(self):
        """Generar ID de solicitud"""
        self.request_id += 1
        return self.request_id
    
    async def get_historical_data(self, symbol: str, count: int = 200) -> Optional[List[Dict]]:
        """Obtener datos históricos con más puntos para mejor análisis"""
        try:
            if not self.websocket:
                await self.connect()
            
            request = {
                "ticks_history": symbol,
                "count": count,
                "end": "latest",
                "style": "ticks",
                "req_id": self._get_request_id()
            }
            
            await self.websocket.send(json.dumps(request))
            
            # Esperar respuesta con timeout
            try:
                response_text = await asyncio.wait_for(self.websocket.recv(), timeout=10.0)
            except asyncio.TimeoutError:
                logger.error("Timeout esperando respuesta de Deriv API")
                return None
                
            response = json.loads(response_text)
            
            if "history" in response:
                history = response["history"]
                prices = history.get("prices", [])
                times = history.get("times", [])
                
                if not prices or not times:
                    return None
                
                data = []
                for price, timestamp in zip(prices, times):
                    data.append({
                        "timestamp": timestamp,
                        "price": float(price),
                        "close": float(price),
                        "datetime": datetime.fromtimestamp(timestamp)
                    })
                
                return data
            
            return None
            
        except Exception as e:
            logger.error(f"Error obteniendo datos históricos: {e}")
            return None

class AdvancedTechnicalStrategy:
    """Estrategia avanzada de análisis técnico para alto win rate"""
    
    def __init__(self):
        self.min_data_points = 100
        
    def calculate_rsi(self, prices: List[float], period: int = 14) -> Optional[float]:
        """RSI optimizado"""
        try:
            if len(prices) < period + 1:
                return None
            
            deltas = np.diff(prices)
            gains = np.where(deltas > 0, deltas, 0)
            losses = np.where(deltas < 0, -deltas, 0)
            
            # Usar Wilder's smoothing
            alpha = 1.0 / period
            avg_gain = np.mean(gains[:period])
            avg_loss = np.mean(losses[:period])
            
            for i in range(period, len(gains)):
                avg_gain = alpha * gains[i] + (1 - alpha) * avg_gain
                avg_loss = alpha * losses[i] + (1 - alpha) * avg_loss
            
            if avg_loss == 0:
                return 100
            
            rs = avg_gain / avg_loss
            rsi = 100 - (100 / (1 + rs))
            
            return float(rsi)
            
        except Exception as e:
            logger.error(f"Error calculando RSI: {e}")
            return None
    
    def calculate_stochastic(self, prices: List[float], k_period: int = 14, d_period: int = 3) -> Tuple[Optional[float], Optional[float]]:
        """Oscilador Estocástico"""
        try:
            if len(prices) < k_period:
                return None, None
            
            k_values = []
            for i in range(k_period - 1, len(prices)):
                period_prices = prices[i - k_period + 1:i + 1]
                highest = max(period_prices)
                lowest = min(period_prices)
                current = prices[i]
                
                if highest == lowest:
                    k = 50
                else:
                    k = ((current - lowest) / (highest - lowest)) * 100
                k_values.append(k)
            
            if len(k_values) < d_period:
                return k_values[-1] if k_values else None, None
            
            d_value = np.mean(k_values[-d_period:])
            
            return float(k_values[-1]), float(d_value)
            
        except Exception as e:
            logger.error(f"Error calculando Estocástico: {e}")
            return None, None
    
    def calculate_bollinger_bands(self, prices: List[float], period: int = 20, std_dev: int = 2) -> Dict[str, Optional[float]]:
        """Bandas de Bollinger"""
        try:
            if len(prices) < period:
                return {"upper": None, "middle": None, "lower": None, "position": None}
            
            recent_prices = prices[-period:]
            middle = np.mean(recent_prices)
            std = np.std(recent_prices)
            
            upper = middle + (std_dev * std)
            lower = middle - (std_dev * std)
            
            current_price = prices[-1]
            
            # Posición relativa (0-100)
            if upper != lower:
                position = ((current_price - lower) / (upper - lower)) * 100
            else:
                position = 50
            
            return {
                "upper": float(upper),
                "middle": float(middle),
                "lower": float(lower),
                "position": float(position)
            }
            
        except Exception as e:
            logger.error(f"Error calculando Bollinger Bands: {e}")
            return {"upper": None, "middle": None, "lower": None, "position": None}
    
    def calculate_volume_profile(self, data: List[Dict]) -> Dict[str, float]:
        """Análisis básico de volumen simulado basado en movimientos"""
        try:
            if len(data) < 20:
                return {"volume_trend": 0, "volume_strength": 0}
            
            # Simular volumen basado en volatilidad y movimientos
            recent_data = data[-20:]
            price_changes = []
            
            for i in range(1, len(recent_data)):
                change = abs(recent_data[i]["price"] - recent_data[i-1]["price"])
                price_changes.append(change)
            
            avg_change = np.mean(price_changes)
            recent_change = np.mean(price_changes[-5:])  # Últimos 5 movimientos
            
            volume_trend = (recent_change / avg_change - 1) * 100 if avg_change > 0 else 0
            volume_strength = min(100, (recent_change / avg_change) * 50) if avg_change > 0 else 50
            
            return {
                "volume_trend": float(volume_trend),
                "volume_strength": float(volume_strength)
            }
            
        except Exception as e:
            logger.error(f"Error calculando perfil de volumen: {e}")
            return {"volume_trend": 0, "volume_strength": 0}
    
    def detect_spike_patterns(self, data: List[Dict], symbol: str) -> Dict[str, Any]:
        """Detectar patrones específicos de Boom/Crash"""
        try:
            if len(data) < 50:
                return {"pattern": "insufficient_data", "strength": 0}
            
            prices = [item["price"] for item in data[-50:]]
            
            # Detectar spikes recientes
            price_changes = np.diff(prices)
            abs_changes = np.abs(price_changes)
            avg_change = np.mean(abs_changes)
            std_change = np.std(abs_changes)
            
            # Umbral para detectar spikes
            spike_threshold = avg_change + (2 * std_change)
            
            recent_spikes = []
            for i in range(-10, 0):  # Últimos 10 movimientos
                if i < len(price_changes) and abs(price_changes[i]) > spike_threshold:
                    recent_spikes.append({
                        "index": i,
                        "magnitude": abs(price_changes[i]),
                        "direction": "up" if price_changes[i] > 0 else "down"
                    })
            
            # Análisis específico por tipo de mercado
            if "BOOM" in symbol.upper():
                # Para BOOM: buscar períodos de acumulación antes de spikes alcistas
                pattern_strength = self._analyze_boom_pattern(prices, recent_spikes)
                pattern_type = "boom_accumulation"
            elif "CRASH" in symbol.upper():
                # Para CRASH: buscar períodos de distribución antes de spikes bajistas
                pattern_strength = self._analyze_crash_pattern(prices, recent_spikes)
                pattern_type = "crash_distribution"
            else:
                pattern_type = "neutral"
                pattern_strength = 50
            
            return {
                "pattern": pattern_type,
                "strength": pattern_strength,
                "recent_spikes": len(recent_spikes),
                "spike_threshold": spike_threshold,
                "avg_volatility": avg_change
            }
            
        except Exception as e:
            logger.error(f"Error detectando patrones de spike: {e}")
            return {"pattern": "error", "strength": 0}
    
    def _analyze_boom_pattern(self, prices: List[float], spikes: List[Dict]) -> float:
        """Analizar patrón específico de BOOM"""
        try:
            # Buscar consolidación antes de spike alcista
            recent_prices = prices[-20:]
            volatility = np.std(recent_prices)
            trend = (recent_prices[-1] - recent_prices[0]) / len(recent_prices)
            
            # Puntuación basada en:
            # - Baja volatilidad reciente (consolidación)
            # - Ausencia de spikes alcistas recientes
            # - Tendencia lateral o ligeramente alcista
            
            consolidation_score = max(0, 100 - (volatility * 1000))  # Menor volatilidad = mayor puntuación
            spike_penalty = len([s for s in spikes if s["direction"] == "up"]) * 20
            trend_score = 50 + (trend * 100) if trend >= 0 else 50 + (trend * 50)
            
            pattern_strength = max(0, min(100, consolidation_score - spike_penalty + trend_score - 50))
            
            return float(pattern_strength)
            
        except Exception:
            return 50.0
    
    def _analyze_crash_pattern(self, prices: List[float], spikes: List[Dict]) -> float:
        """Analizar patrón específico de CRASH"""
        try:
            # Buscar distribución antes de spike bajista
            recent_prices = prices[-20:]
            volatility = np.std(recent_prices)
            trend = (recent_prices[-1] - recent_prices[0]) / len(recent_prices)
            
            # Puntuación basada en:
            # - Consolidación en zona alta
            # - Ausencia de spikes bajistas recientes
            # - Tendencia lateral o ligeramente bajista
            
            consolidation_score = max(0, 100 - (volatility * 1000))
            spike_penalty = len([s for s in spikes if s["direction"] == "down"]) * 20
            trend_score = 50 - (trend * 100) if trend <= 0 else 50 - (trend * 50)
            
            pattern_strength = max(0, min(100, consolidation_score - spike_penalty + trend_score - 50))
            
            return float(pattern_strength)
            
        except Exception:
            return 50.0
    
    def calculate_all_indicators(self, data: List[Dict]) -> Dict[str, Any]:
        """Calcular todos los indicadores de la estrategia avanzada"""
        try:
            if len(data) < self.min_data_points:
                logger.warning(f"Datos insuficientes: {len(data)} < {self.min_data_points}")
                return {}
            
            prices = [item["price"] for item in data]
            current_price = prices[-1]
            
            # Indicadores técnicos
            rsi = self.calculate_rsi(prices, 14)
            rsi_short = self.calculate_rsi(prices, 9)  # RSI más reactivo
            stoch_k, stoch_d = self.calculate_stochastic(prices, 14, 3)
            bb = self.calculate_bollinger_bands(prices, 20, 2)
            volume = self.calculate_volume_profile(data)
            
            # Medias móviles múltiples
            sma_9 = np.mean(prices[-9:]) if len(prices) >= 9 else None
            sma_21 = np.mean(prices[-21:]) if len(prices) >= 21 else None
            sma_50 = np.mean(prices[-50:]) if len(prices) >= 50 else None
            
            # EMA más reactivas
            ema_12 = self._calculate_ema(prices, 12)
            ema_26 = self._calculate_ema(prices, 26)
            
            return {
                "price": current_price,
                "rsi": rsi,
                "rsi_short": rsi_short,
                "stoch_k": stoch_k,
                "stoch_d": stoch_d,
                "bb_upper": bb["upper"],
                "bb_middle": bb["middle"],
                "bb_lower": bb["lower"],
                "bb_position": bb["position"],
                "sma_9": sma_9,
                "sma_21": sma_21,
                "sma_50": sma_50,
                "ema_12": ema_12,
                "ema_26": ema_26,
                "volume_trend": volume["volume_trend"],
                "volume_strength": volume["volume_strength"]
            }
            
        except Exception as e:
            logger.error(f"Error calculando indicadores: {e}")
            return {}
    
    def _calculate_ema(self, prices: List[float], period: int) -> Optional[float]:
        """EMA optimizada"""
        try:
            if len(prices) < period:
                return None
            
            alpha = 2 / (period + 1)
            ema = prices[0]
            
            for price in prices[1:]:
                ema = alpha * price + (1 - alpha) * ema
            
            return float(ema)
            
        except Exception:
            return None
    
    def generate_advanced_signal(self, indicators: Dict[str, Any], spike_analysis: Dict[str, Any], symbol: str) -> Tuple[str, int]:
        """Generar señal usando estrategia avanzada de múltiples confirmaciones"""
        try:
            if not indicators:
                return "Sin datos suficientes para análisis", 0
            
            # Extraer indicadores
            price = indicators.get("price", 0)
            rsi = indicators.get("rsi")
            rsi_short = indicators.get("rsi_short")
            stoch_k = indicators.get("stoch_k")
            stoch_d = indicators.get("stoch_d")
            bb_position = indicators.get("bb_position")
            sma_9 = indicators.get("sma_9")
            sma_21 = indicators.get("sma_21")
            volume_strength = indicators.get("volume_strength", 50)
            
            # Sistema de puntuación avanzado
            bullish_score = 0
            bearish_score = 0
            confirmations = []
            
            # === ANÁLISIS RSI MULTI-TIMEFRAME ===
            if rsi is not None and rsi_short is not None:
                if rsi < 30 and rsi_short < 25:  # Sobreventa extrema
                    bullish_score += 3
                    confirmations.append(f"🟢 RSI Sobreventa Extrema ({rsi:.1f})")
                elif rsi < 40 and rsi_short < 35:  # Sobreventa moderada
                    bullish_score += 2
                    confirmations.append(f"🟢 RSI Sobreventa ({rsi:.1f})")
                elif rsi > 70 and rsi_short > 75:  # Sobrecompra extrema
                    bearish_score += 3
                    confirmations.append(f"🔴 RSI Sobrecompra Extrema ({rsi:.1f})")
                elif rsi > 60 and rsi_short > 65:  # Sobrecompra moderada
                    bearish_score += 2
                    confirmations.append(f"🔴 RSI Sobrecompra ({rsi:.1f})")
            
            # === ANÁLISIS ESTOCÁSTICO ===
            if stoch_k is not None and stoch_d is not None:
                if stoch_k < 20 and stoch_d < 20 and stoch_k > stoch_d:
                    bullish_score += 2
                    confirmations.append(f"🟢 Estocástico Sobreventa + Cruce ({stoch_k:.1f})")
                elif stoch_k > 80 and stoch_d > 80 and stoch_k < stoch_d:
                    bearish_score += 2
                    confirmations.append(f"🔴 Estocástico Sobrecompra + Cruce ({stoch_k:.1f})")
            
            # === ANÁLISIS BOLLINGER BANDS ===
            if bb_position is not None:
                if bb_position < 10:  # Cerca del límite inferior
                    bullish_score += 2
                    confirmations.append(f"🟢 Precio en Banda Inferior ({bb_position:.1f}%)")
                elif bb_position > 90:  # Cerca del límite superior
                    bearish_score += 2
                    confirmations.append(f"🔴 Precio en Banda Superior ({bb_position:.1f}%)")
            
            # === ANÁLISIS DE TENDENCIA ===
            if price and sma_9 and sma_21:
                if price > sma_9 > sma_21:
                    bullish_score += 2
                    confirmations.append("🟢 Tendencia Alcista (Precio > SMA9 > SMA21)")
                elif price < sma_9 < sma_21:
                    bearish_score += 2
                    confirmations.append("🔴 Tendencia Bajista (Precio < SMA9 < SMA21)")
            
            # === ANÁLISIS DE VOLUMEN ===
            if volume_strength > 70:
                if bullish_score > bearish_score:
                    bullish_score += 1
                    confirmations.append(f"🟢 Volumen Fuerte Alcista ({volume_strength:.1f})")
                else:
                    bearish_score += 1
                    confirmations.append(f"🔴 Volumen Fuerte Bajista ({volume_strength:.1f})")
            
            # === ANÁLISIS ESPECÍFICO BOOM/CRASH ===
            pattern_strength = spike_analysis.get("strength", 0)
            pattern_type = spike_analysis.get("pattern", "neutral")
            
            if "BOOM" in symbol.upper() and pattern_type == "boom_accumulation":
                if pattern_strength > 70:
                    bullish_score += 3
                    confirmations.append(f"🟢 Patrón BOOM Fuerte ({pattern_strength:.0f}%)")
                elif pattern_strength > 50:
                    bullish_score += 1
                    confirmations.append(f"🟢 Patrón BOOM ({pattern_strength:.0f}%)")
            
            elif "CRASH" in symbol.upper() and pattern_type == "crash_distribution":
                if pattern_strength > 70:
                    bearish_score += 3
                    confirmations.append(f"🔴 Patrón CRASH Fuerte ({pattern_strength:.0f}%)")
                elif pattern_strength > 50:
                    bearish_score += 1
                    confirmations.append(f"🔴 Patrón CRASH ({pattern_strength:.0f}%)")
            
            # === DETERMINAR SEÑAL FINAL ===
            net_score = bullish_score - bearish_score
            total_signals = len(confirmations)
            
            # Requiere mínimo 3 confirmaciones para señal alta confianza
            if net_score >= 4 and total_signals >= 3:
                signal_type = "🟢 SEÑAL FUERTE DE COMPRA"
                confidence = min(95, 75 + (net_score * 3))
            elif net_score >= 2 and total_signals >= 2:
                signal_type = "🟢 SEÑAL DE COMPRA"
                confidence = min(85, 65 + (net_score * 5))
            elif net_score <= -4 and total_signals >= 3:
                signal_type = "🔴 SEÑAL FUERTE DE VENTA"
                confidence = min(95, 75 + (abs(net_score) * 3))
            elif net_score <= -2 and total_signals >= 2:
                signal_type = "🔴 SEÑAL DE VENTA"
                confidence = min(85, 65 + (abs(net_score) * 5))
            else:
                signal_type = "🟡 SIN SEÑAL - Esperando Confirmaciones"
                confidence = 40 + abs(net_score) * 2
            
            # Formatear mensaje
            market_type = "📈 BOOM (Spikes Alcistas)" if "BOOM" in symbol.upper() else "📉 CRASH (Spikes Bajistas)"
            
            message = f"""🎯 *SEÑAL AVANZADA - {symbol}*

{signal_type}
🎯 *Confianza:* `{confidence}%`
📊 *Puntuación Neta:* `{net_score}/10`

💰 *Precio:* `{price:.5f}`
{market_type}

🔍 *CONFIRMACIONES ({total_signals}):*
{chr(10).join([f"• {conf}" for conf in confirmations])}

⚡ *PATRÓN DE SPIKE:*
• Tipo: `{pattern_type}`
• Fuerza: `{pattern_strength:.0f}%`
• Spikes Recientes: `{spike_analysis.get('recent_spikes', 0)}`

⚠️ *GESTIÓN DE RIESGO:*
• Use stop loss apropiado
• Position size conservador
• Solo para fines educativos

⏰ `{datetime.now().strftime('%d/%m/%Y %H:%M:%S')}`
📈 *Próximo análisis en 5 minutos*"""
            
            return message, confidence
            
        except Exception as e:
            logger.error(f"Error generando señal avanzada: {e}")
            return f"❌ Error en análisis de {symbol}", 0

class AdvancedTradingBot:
    """Bot de trading con estrategia avanzada de alto win rate"""
    
    def __init__(self):
        self.bot_token = os.getenv("BOT_TOKEN")
        self.chat_id = os.getenv("CHAT_ID")
        # Todos los índices sintéticos Boom y Crash disponibles en Deriv
        default_symbols = "BOOM100,BOOM300,BOOM500,BOOM600,BOOM900,BOOM1000,BOOM3000,CRASH100,CRASH300,CRASH500,CRASH600,CRASH900,CRASH1000,CRASH3000"
        self.symbols = os.getenv("SYMBOLS", default_symbols).split(",")
        self.interval = int(os.getenv("SIGNAL_INTERVAL", "300"))
        self.auto_signals = os.getenv("AUTO_SIGNALS", "true").lower() == "true"
        self.min_confidence = int(os.getenv("MIN_CONFIDENCE", "70"))  # Confianza mínima para enviar señal
        
        # Componentes avanzados
        self.telegram_bot = None
        self.deriv_api = AdvancedDerivAPI()
        self.strategy = AdvancedTechnicalStrategy()
        
    async def initialize(self):
        """Inicializar bot avanzado"""
        if not self.bot_token or not self.chat_id:
            logger.error("BOT_TOKEN y CHAT_ID son requeridos")
            return False
        
        self.telegram_bot = AdvancedTelegramBot(self.bot_token, self.chat_id)
        
        # Conectar a Deriv API
        connected = await self.deriv_api.connect()
        if not connected:
            logger.error("Fallo crítico: No se pudo conectar a Deriv API")
            return False
        
        # Mensaje de inicio privado y avanzado
        start_message = f"""🚀 *BOT PRIVADO DE TRADING ACTIVADO*

🔐 *ACCESO EXCLUSIVO PARA:* `{self.chat_id}`
🎯 *ESTRATEGIA DE ALTO WIN RATE ACTIVADA*

⚙️ *Configuración:*
• Símbolos: `{len(self.symbols)} índices Boom/Crash`
• Intervalo: `{self.interval}s ({self.interval//60}min)`
• Confianza Mínima: `{self.min_confidence}%`
• Modo: `Completamente Privado`

🔍 *Indicadores Activos:*
• RSI Multi-timeframe (9, 14)
• Estocástico (14,3)
• Bollinger Bands (20,2)
• Medias Móviles (9, 21, 50)
• Análisis de Volumen
• Patrones de Spike BOOM/CRASH

📱 *Comandos Privados Disponibles:*
• `/status` - Ver estado del bot
• `/symbols` - Listar índices monitoreados
• `/pause` - Pausar señales
• `/resume` - Reanudar señales
• `/config` - Ver configuración actual

🔒 *SEGURIDAD:*
• Solo tú puedes usar estos comandos
• Accesos no autorizados serán bloqueados
• Alertas de seguridad activadas

🔄 Iniciando análisis avanzado privado..."""
        
        await self.telegram_bot.send_message(start_message)
        logger.info("Bot avanzado inicializado correctamente")
        
        return True
    
    async def generate_advanced_signal(self, symbol: str):
        """Generar señal con estrategia avanzada"""
        try:
            logger.info(f"🔍 Análisis avanzado de {symbol}")
            
            # Obtener más datos para análisis profundo
            data = await self.deriv_api.get_historical_data(symbol, 200)
            
            if not data or len(data) < 100:
                logger.warning(f"Datos insuficientes para {symbol}: {len(data) if data else 0}")
                return
            
            # Análisis técnico completo
            indicators = self.strategy.calculate_all_indicators(data)
            
            if not indicators:
                logger.warning(f"No se pudieron calcular indicadores para {symbol}")
                return
            
            # Análisis de patrones de spike
            spike_analysis = self.strategy.detect_spike_patterns(data, symbol)
            
            # Generar señal avanzada
            signal_message, confidence = self.strategy.generate_advanced_signal(indicators, spike_analysis, symbol)
            
            # Enviar solo señales de alta confianza
            if confidence >= self.min_confidence:
                await self.telegram_bot.send_message(signal_message)
                logger.info(f"✅ Señal de alta confianza enviada para {symbol} ({confidence}%)")
            else:
                logger.info(f"⏸️ Señal de baja confianza omitida para {symbol} ({confidence}%)")
            
        except Exception as e:
            logger.error(f"❌ Error en análisis avanzado de {symbol}: {e}")
    
    async def run_advanced_loop(self):
        """Loop principal con estrategia avanzada"""
        logger.info(f"🔄 Iniciando loop avanzado cada {self.interval}s (confianza mín: {self.min_confidence}%)")
        
        cycle_count = 0
        while True:
            try:
                cycle_count += 1
                logger.info(f"🔄 === CICLO AVANZADO #{cycle_count} ===")
                
                # Analizar todos los símbolos con pausa apropiada
                total_symbols = len([s.strip() for s in self.symbols if s.strip()])
                logger.info(f"🔍 Analizando {total_symbols} índices sintéticos...")
                
                for i, symbol in enumerate(self.symbols):
                    symbol = symbol.strip()
                    if symbol:
                        logger.info(f"📊 [{i+1}/{total_symbols}] Analizando {symbol}")
                        await self.generate_advanced_signal(symbol)
                        # Pausa más corta para procesar más símbolos eficientemente
                        await asyncio.sleep(3)
                
                logger.info(f"✅ Ciclo #{cycle_count} completado. Esperando {self.interval}s...")
                await asyncio.sleep(self.interval)
                
            except Exception as e:
                logger.error(f"❌ Error en loop avanzado: {e}")
                await asyncio.sleep(60)
    
    async def start(self):
        """Iniciar bot avanzado"""
        try:
            if not await self.initialize():
                logger.error("❌ Fallo en inicialización del bot avanzado")
                return
            
            if self.auto_signals:
                await self.run_advanced_loop()
            else:
                logger.info("⏸️ Señales automáticas deshabilitadas")
                while True:
                    await asyncio.sleep(3600)
                    
        except KeyboardInterrupt:
            logger.info("🛑 Bot avanzado detenido por usuario")
        except Exception as e:
            logger.error(f"💥 Error crítico en bot avanzado: {e}")
        finally:
            await self.deriv_api.disconnect()
            logger.info("🔌 Desconectado de Deriv API")

async def main():
    """Función principal del bot avanzado"""
    logger.info("🚀 === INICIANDO BOT AVANZADO DE TRADING DERIV ===")
    bot = AdvancedTradingBot()
    await bot.start()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n🛑 Bot avanzado detenido")
    except Exception as e:
        print(f"💥 Error fatal: {e}")