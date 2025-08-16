#!/usr/bin/env python3
"""
Bot de Trading Multi-Cliente para Curso de Hotmart
Sistema de administración de clientes con acceso individual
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
from risk_management import RiskManagementRules, TradingPsychology, get_educational_risk_tips

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class ClientManager:
    """Gestor de clientes del curso"""
    
    def __init__(self):
        self.clients = {}
        self.admin_id = os.getenv("ADMIN_CHAT_ID", "")  # ID del administrador del curso
        self.load_clients()
    
    def load_clients(self):
        """Cargar lista de clientes autorizados"""
        try:
            # Los clientes se pueden configurar via variables de entorno
            clients_data = os.getenv("AUTHORIZED_CLIENTS", "")
            
            if clients_data:
                # Formato: "chat_id1:nombre1,chat_id2:nombre2"
                for client_info in clients_data.split(","):
                    if ":" in client_info:
                        chat_id, name = client_info.strip().split(":", 1)
                        self.clients[chat_id] = {
                            "name": name,
                            "active": True,
                            "joined_date": datetime.now().isoformat(),
                            "signals_received": 0,
                            "last_activity": None
                        }
            
            logger.info(f"Clientes cargados: {len(self.clients)}")
            
        except Exception as e:
            logger.error(f"Error cargando clientes: {e}")
    
    def is_client_authorized(self, chat_id: str) -> bool:
        """Verificar si un cliente está autorizado"""
        return chat_id in self.clients and self.clients[chat_id]["active"]
    
    def is_admin(self, chat_id: str) -> bool:
        """Verificar si es el administrador"""
        return chat_id == self.admin_id
    
    def add_client(self, chat_id: str, name: str) -> bool:
        """Agregar nuevo cliente"""
        try:
            self.clients[chat_id] = {
                "name": name,
                "active": True,
                "joined_date": datetime.now().isoformat(),
                "signals_received": 0,
                "last_activity": datetime.now().isoformat()
            }
            logger.info(f"Cliente agregado: {name} ({chat_id})")
            return True
        except Exception as e:
            logger.error(f"Error agregando cliente: {e}")
            return False
    
    def deactivate_client(self, chat_id: str) -> bool:
        """Desactivar cliente"""
        if chat_id in self.clients:
            self.clients[chat_id]["active"] = False
            logger.info(f"Cliente desactivado: {chat_id}")
            return True
        return False
    
    def get_client_stats(self) -> Dict:
        """Obtener estadísticas de clientes"""
        active_clients = sum(1 for c in self.clients.values() if c["active"])
        total_signals = sum(c["signals_received"] for c in self.clients.values())
        
        return {
            "total_clients": len(self.clients),
            "active_clients": active_clients,
            "total_signals_sent": total_signals,
            "clients": self.clients
        }
    
    def update_client_activity(self, chat_id: str):
        """Actualizar actividad del cliente"""
        if chat_id in self.clients:
            self.clients[chat_id]["last_activity"] = datetime.now().isoformat()
            self.clients[chat_id]["signals_received"] += 1

class MultiClientTelegramBot:
    """Bot de Telegram para múltiples clientes"""
    
    def __init__(self, bot_token: str):
        self.bot_token = bot_token
        self.base_url = f"https://api.telegram.org/bot{bot_token}"
        self.client_manager = ClientManager()
        
    async def send_message_to_client(self, chat_id: str, text: str, parse_mode: str = "Markdown") -> bool:
        """Enviar mensaje a cliente específico"""
        try:
            # Agregar encabezado personalizado para curso
            course_header = f"🎓 *CURSO DE TRADING DERIV* - Cliente: {self.client_manager.clients.get(chat_id, {}).get('name', 'Usuario')}\n\n"
            full_text = course_header + text
            
            url = f"{self.base_url}/sendMessage"
            data = {
                "chat_id": chat_id,
                "text": full_text,
                "parse_mode": parse_mode,
                "disable_web_page_preview": True
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(url, json=data) as response:
                    if response.status == 200:
                        self.client_manager.update_client_activity(chat_id)
                        logger.info(f"Mensaje enviado a cliente: {chat_id}")
                        return True
                    else:
                        logger.error(f"Error enviando mensaje a {chat_id}: {response.status}")
                        return False
                        
        except Exception as e:
            logger.error(f"Error en send_message_to_client: {e}")
            return False
    
    async def broadcast_to_all_clients(self, text: str) -> int:
        """Enviar mensaje a todos los clientes activos"""
        successful_sends = 0
        
        for chat_id, client_info in self.client_manager.clients.items():
            if client_info["active"]:
                if await self.send_message_to_client(chat_id, text):
                    successful_sends += 1
                await asyncio.sleep(0.5)  # Evitar rate limiting
        
        logger.info(f"Mensaje enviado a {successful_sends} clientes")
        return successful_sends
    
    async def send_admin_message(self, text: str) -> bool:
        """Enviar mensaje al administrador"""
        if self.client_manager.admin_id:
            admin_header = "👨‍💼 *PANEL DE ADMINISTRACIÓN - CURSO HOTMART*\n\n"
            full_text = admin_header + text
            
            try:
                url = f"{self.base_url}/sendMessage"
                data = {
                    "chat_id": self.client_manager.admin_id,
                    "text": full_text,
                    "parse_mode": "Markdown",
                    "disable_web_page_preview": True
                }
                
                async with aiohttp.ClientSession() as session:
                    async with session.post(url, json=data) as response:
                        return response.status == 200
                        
            except Exception as e:
                logger.error(f"Error enviando mensaje a admin: {e}")
                return False
        return False
    
    async def handle_unauthorized_access(self, user_id: str) -> bool:
        """Manejar acceso no autorizado"""
        try:
            unauthorized_message = f"""🚫 *ACCESO RESTRINGIDO*

Este bot es exclusivo para estudiantes del curso de trading.

Para acceder necesitas:
✅ Estar inscrito en el curso
✅ Tener tu CHAT_ID autorizado por el instructor

Usuario: `{user_id}`
Fecha: `{datetime.now().strftime('%d/%m/%Y %H:%M:%S')}`

Contacta al instructor para obtener acceso."""
            
            # Enviar mensaje al usuario no autorizado
            url = f"{self.base_url}/sendMessage"
            data = {
                "chat_id": user_id,
                "text": unauthorized_message,
                "parse_mode": "Markdown"
            }
            
            async with aiohttp.ClientSession() as session:
                await session.post(url, json=data)
            
            # Alertar al admin
            await self.send_admin_message(f"""🚨 *INTENTO DE ACCESO NO AUTORIZADO*

Usuario no registrado intentó acceder:
• CHAT_ID: `{user_id}`
• Fecha: `{datetime.now().strftime('%d/%m/%Y %H:%M:%S')}`

¿Deseas agregar este usuario al curso?""")
            
            logger.warning(f"Acceso no autorizado bloqueado: {user_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error manejando acceso no autorizado: {e}")
            return False

class CourseDerivAPI:
    """Cliente Deriv API optimizado para curso"""
    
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
        """Obtener datos históricos"""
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

class CourseStrategy:
    """Estrategia de trading simplificada para enseñanza"""
    
    def __init__(self):
        self.risk_manager = RiskManagementRules()
        self.psychology = TradingPsychology()
        self.risk_tips = get_educational_risk_tips()
        self.current_tip_index = 0
    
    def get_rotating_risk_tip(self) -> str:
        """Obtener tip rotativo de gestión de riesgo"""
        tip = self.risk_tips[self.current_tip_index]
        self.current_tip_index = (self.current_tip_index + 1) % len(self.risk_tips)
        return tip
    
    def calculate_basic_indicators(self, data: List[Dict]) -> Dict[str, Any]:
        """Calcular indicadores básicos para enseñanza"""
        try:
            if len(data) < 50:
                return {}
            
            prices = [item["price"] for item in data]
            current_price = prices[-1]
            
            # RSI simple
            rsi = self._calculate_rsi(prices, 14)
            
            # Medias móviles
            sma_20 = np.mean(prices[-20:]) if len(prices) >= 20 else None
            sma_50 = np.mean(prices[-50:]) if len(prices) >= 50 else None
            
            # Tendencia básica
            trend = "Alcista" if current_price > sma_20 else "Bajista" if sma_20 else "Neutral"
            
            return {
                "price": current_price,
                "rsi": rsi,
                "sma_20": sma_20,
                "sma_50": sma_50,
                "trend": trend
            }
            
        except Exception as e:
            logger.error(f"Error calculando indicadores: {e}")
            return {}
    
    def _calculate_rsi(self, prices: List[float], period: int = 14) -> Optional[float]:
        """RSI simplificado"""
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
            
        except Exception:
            return None
    
    def generate_educational_signal(self, indicators: Dict[str, Any], symbol: str) -> Tuple[str, int]:
        """Generar señal educativa con explicaciones"""
        try:
            if not indicators:
                return "Datos insuficientes para análisis", 0
            
            price = indicators.get("price", 0)
            rsi = indicators.get("rsi")
            sma_20 = indicators.get("sma_20")
            trend = indicators.get("trend", "Neutral")
            
            # Análisis educativo
            analysis = []
            score = 0
            
            # RSI Analysis
            if rsi is not None:
                if rsi > 70:
                    analysis.append(f"🔴 RSI ({rsi:.1f}) - Zona de sobrecompra")
                    analysis.append("📚 *Enseñanza:* Posible reversión bajista")
                    score -= 1
                elif rsi < 30:
                    analysis.append(f"🟢 RSI ({rsi:.1f}) - Zona de sobreventa")
                    analysis.append("📚 *Enseñanza:* Posible reversión alcista")
                    score += 1
                else:
                    analysis.append(f"🟡 RSI ({rsi:.1f}) - Zona neutral")
                    analysis.append("📚 *Enseñanza:* Esperemos confirmación")
            
            # Trend Analysis
            if trend == "Alcista":
                analysis.append("🟢 Tendencia alcista confirmada")
                analysis.append("📚 *Enseñanza:* El precio está por encima de SMA20")
                score += 1
            elif trend == "Bajista":
                analysis.append("🔴 Tendencia bajista confirmada")
                analysis.append("📚 *Enseñanza:* El precio está por debajo de SMA20")
                score -= 1
            
            # Generar señal educativa
            if score >= 2:
                signal_type = "🟢 SEÑAL DE COMPRA"
                confidence = 75
                action = "Considerar posición de compra"
            elif score <= -2:
                signal_type = "🔴 SEÑAL DE VENTA"
                confidence = 75
                action = "Considerar posición de venta"
            else:
                signal_type = "🟡 SIN SEÑAL CLARA"
                confidence = 50
                action = "Esperar mejor oportunidad"
            
            # Formatear mensaje educativo completo
            market_info = "📈 Mercado BOOM (Spikes alcistas esperados)" if "BOOM" in symbol else "📉 Mercado CRASH (Spikes bajistas esperados)"
            risk_tip = self.get_rotating_risk_tip()
            
            message = f"""📊 *SEÑAL EDUCATIVA - {symbol}*

{signal_type}
🎯 *Confianza:* `{confidence}%`

💰 *Precio Actual:* `{price:.5f}`
{market_info}

📖 *ANÁLISIS TÉCNICO EDUCATIVO:*
{chr(10).join([f"• {a}" for a in analysis])}

🎓 *PLAN DE TRADING PROFESIONAL:*
• {action}
• Posición máxima: 2% del capital total
• Stop Loss: Obligatorio en toda operación

⏰ *REGLA CLAVE DE LAS 13 VELAS:*
• Cuente desde su entrada: 1, 2, 3... hasta 13
• Si al llegar a la vela #13 no hay ganancia → CIERRE
• Esta regla del instructor previene 70% de pérdidas grandes
• Disciplina mental > Esperanza ciega

💡 *GESTIÓN DE RIESGO AVANZADA:*
• Máximo 3 operaciones perdedoras seguidas → PARE
• Pérdida diaria máxima: 5% del capital → PARE
• Use cuenta demo hasta dominar la estrategia

{risk_tip}

⚠️ *RECORDATORIO DEL CURSO:*
• Esta señal es para aprendizaje y práctica
• Aplique primero en cuenta demo de Deriv
• El trading exitoso requiere disciplina y paciencia
• Sus emociones son su mayor enemigo

🎯 *OBJETIVO DE HOY:* Ejecutar con disciplina, no buscar ganancias rápidas
⏰ `{datetime.now().strftime('%d/%m/%Y %H:%M:%S')}`"""
            
            return message, confidence
            
        except Exception as e:
            logger.error(f"Error generando señal educativa: {e}")
            return f"❌ Error en análisis educativo de {symbol}", 0

class MultiClientTradingBot:
    """Bot principal para curso con múltiples clientes"""
    
    def __init__(self):
        self.bot_token = os.getenv("BOT_TOKEN")
        
        # Configuración del curso
        self.symbols = ["BOOM500", "CRASH500", "BOOM1000", "CRASH1000"]  # Símbolos principales para enseñanza
        self.interval = int(os.getenv("SIGNAL_INTERVAL", "600"))  # 10 minutos para enseñanza
        self.auto_signals = os.getenv("AUTO_SIGNALS", "true").lower() == "true"
        
        # Componentes
        self.telegram_bot = None
        self.deriv_api = CourseDerivAPI()
        self.strategy = CourseStrategy()
        
    async def initialize(self):
        """Inicializar bot multi-cliente"""
        if not self.bot_token:
            logger.error("BOT_TOKEN es requerido")
            return False
        
        self.telegram_bot = MultiClientTelegramBot(self.bot_token)
        
        # Conectar a Deriv API
        connected = await self.deriv_api.connect()
        if not connected:
            logger.error("No se pudo conectar a Deriv API")
            return False
        
        # Mensaje de inicio para admin
        stats = self.telegram_bot.client_manager.get_client_stats()
        admin_message = f"""🚀 *BOT EDUCATIVO INICIADO*

📊 *ESTADÍSTICAS DEL CURSO:*
• Total estudiantes: `{stats['total_clients']}`
• Estudiantes activos: `{stats['active_clients']}`
• Señales enviadas: `{stats['total_signals_sent']}`

⚙️ *Configuración:*
• Símbolos educativos: `{', '.join(self.symbols)}`
• Intervalo: `{self.interval}s ({self.interval//60}min)`
• Modo: `Educativo/Enseñanza`

🎓 Sistema listo para estudiantes del curso Hotmart"""
        
        await self.telegram_bot.send_admin_message(admin_message)
        
        # Mensaje de bienvenida para estudiantes
        welcome_message = f"""🎓 *BIENVENIDO AL CURSO DE TRADING DERIV*

¡Tu bot educativo está activo!

📚 *LO QUE APRENDERÁS:*
• Análisis técnico básico (RSI, Medias móviles)
• Identificación de tendencias
• Gestión de riesgo
• Psicología del trading

📊 *SÍMBOLOS DE PRÁCTICA:*
• {', '.join(self.symbols)}

⏰ *SEÑALES CADA:* {self.interval//60} minutos

🔄 Comenzando análisis educativo..."""
        
        await self.telegram_bot.broadcast_to_all_clients(welcome_message)
        
        logger.info("Bot multi-cliente inicializado correctamente")
        return True
    
    async def generate_educational_signal(self, symbol: str):
        """Generar señal educativa"""
        try:
            logger.info(f"Generando señal educativa para {symbol}")
            
            # Obtener datos
            data = await self.deriv_api.get_historical_data(symbol, 100)
            
            if not data or len(data) < 50:
                logger.warning(f"Datos insuficientes para {symbol}")
                return
            
            # Calcular indicadores básicos
            indicators = self.strategy.calculate_basic_indicators(data)
            
            if not indicators:
                logger.warning(f"No se pudieron calcular indicadores para {symbol}")
                return
            
            # Generar señal educativa
            signal_message, confidence = self.strategy.generate_educational_signal(indicators, symbol)
            
            # Enviar solo señales claras para enseñanza
            if confidence >= 70:
                sent_count = await self.telegram_bot.broadcast_to_all_clients(signal_message)
                logger.info(f"Señal educativa enviada a {sent_count} estudiantes para {symbol}")
            
        except Exception as e:
            logger.error(f"Error generando señal educativa para {symbol}: {e}")
    
    async def run_educational_loop(self):
        """Loop principal educativo"""
        logger.info(f"Iniciando loop educativo cada {self.interval}s")
        
        cycle_count = 0
        while True:
            try:
                cycle_count += 1
                logger.info(f"🎓 === CICLO EDUCATIVO #{cycle_count} ===")
                
                for symbol in self.symbols:
                    await self.generate_educational_signal(symbol)
                    await asyncio.sleep(3)
                
                # Enviar estadísticas al admin cada 10 ciclos
                if cycle_count % 10 == 0:
                    stats = self.telegram_bot.client_manager.get_client_stats()
                    await self.telegram_bot.send_admin_message(f"""📊 *REPORTE CICLO #{cycle_count}*

👨‍🎓 Estudiantes activos: `{stats['active_clients']}`
📨 Total señales enviadas: `{stats['total_signals_sent']}`
🎯 Sistema funcionando correctamente""")
                
                logger.info(f"Ciclo #{cycle_count} completado. Esperando {self.interval}s...")
                await asyncio.sleep(self.interval)
                
            except Exception as e:
                logger.error(f"Error en loop educativo: {e}")
                await asyncio.sleep(60)
    
    async def start(self):
        """Iniciar bot educativo"""
        try:
            if not await self.initialize():
                logger.error("Fallo en inicialización")
                return
            
            if self.auto_signals:
                await self.run_educational_loop()
            else:
                logger.info("Señales automáticas deshabilitadas")
                while True:
                    await asyncio.sleep(3600)
                    
        except KeyboardInterrupt:
            logger.info("Bot educativo detenido por usuario")
        except Exception as e:
            logger.error(f"Error crítico: {e}")
        finally:
            await self.deriv_api.disconnect()

async def main():
    """Función principal"""
    logger.info("🎓 === INICIANDO BOT EDUCATIVO HOTMART ===")
    bot = MultiClientTradingBot()
    await bot.start()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n🎓 Bot educativo detenido")