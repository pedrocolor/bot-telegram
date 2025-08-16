"""
Cliente para la API WebSocket de Deriv
"""

import asyncio
import json
import logging
import websockets
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any

from config import Config

logger = logging.getLogger(__name__)

class DerivAPI:
    """Cliente de la API WebSocket de Deriv"""
    
    def __init__(self, config: Config):
        self.config = config
        self.websocket = None
        self.connected = False
        self.request_id = 0
        self.subscriptions = {}
        self.price_cache = {}
        
    async def connect(self):
        """Conectar a la API WebSocket de Deriv"""
        try:
            logger.info("🔌 Conectando a Deriv API...")
            
            self.websocket = await websockets.connect(
                self.config.DERIV_WS_URL,
                ping_interval=20,
                ping_timeout=10
            )
            
            self.connected = True
            logger.info("✅ Conectado a Deriv API")
            
            # Autenticar si hay token disponible
            if self.config.DERIV_API_TOKEN:
                await self._authenticate()
            
            # Iniciar listener de mensajes
            asyncio.create_task(self._message_listener())
            
        except Exception as e:
            logger.error(f"❌ Error conectando a Deriv API: {e}")
            self.connected = False
            raise
    
    async def disconnect(self):
        """Desconectar de la API"""
        try:
            if self.websocket:
                await self.websocket.close()
            self.connected = False
            logger.info("🔌 Desconectado de Deriv API")
        except Exception as e:
            logger.error(f"Error desconectando de Deriv API: {e}")
    
    def is_connected(self) -> bool:
        """Verificar si está conectado"""
        return self.connected and self.websocket and not self.websocket.closed
    
    async def _authenticate(self):
        """Autenticar con token de API"""
        try:
            request = {
                "authorize": self.config.DERIV_API_TOKEN,
                "req_id": self._get_request_id()
            }
            
            await self._send_request(request)
            logger.info("🔐 Autenticación enviada")
            
        except Exception as e:
            logger.error(f"Error en autenticación: {e}")
    
    async def _message_listener(self):
        """Escuchar mensajes del WebSocket"""
        try:
            async for message in self.websocket:
                try:
                    data = json.loads(message)
                    await self._handle_message(data)
                except json.JSONDecodeError as e:
                    logger.error(f"Error decodificando mensaje: {e}")
                except Exception as e:
                    logger.error(f"Error procesando mensaje: {e}")
                    
        except websockets.exceptions.ConnectionClosed:
            logger.warning("⚠️ Conexión WebSocket cerrada")
            self.connected = False
        except Exception as e:
            logger.error(f"Error en listener de mensajes: {e}")
            self.connected = False
    
    async def _handle_message(self, data: Dict[str, Any]):
        """Manejar mensajes recibidos"""
        try:
            # Manejar respuestas de precio
            if "tick" in data:
                await self._handle_tick_data(data["tick"])
            
            # Manejar respuestas de autenticación
            elif "authorize" in data:
                if data.get("authorize"):
                    logger.info("✅ Autenticación exitosa")
                else:
                    logger.error("❌ Error en autenticación")
            
            # Manejar errores
            elif "error" in data:
                logger.error(f"❌ Error de API: {data['error']}")
            
        except Exception as e:
            logger.error(f"Error manejando mensaje: {e}")
    
    async def _handle_tick_data(self, tick_data: Dict[str, Any]):
        """Manejar datos de tick"""
        try:
            symbol = tick_data.get("symbol")
            price = float(tick_data.get("quote", 0))
            timestamp = tick_data.get("epoch")
            
            if symbol and price:
                self.price_cache[symbol] = {
                    "price": price,
                    "timestamp": timestamp,
                    "datetime": datetime.fromtimestamp(timestamp) if timestamp else datetime.now()
                }
                
                logger.debug(f"📈 Precio actualizado {symbol}: {price}")
                
        except Exception as e:
            logger.error(f"Error procesando tick data: {e}")
    
    async def get_current_price(self, symbol: str) -> Optional[Dict[str, Any]]:
        """Obtener precio actual de un símbolo"""
        try:
            if not self.is_connected():
                await self.connect()
            
            deriv_symbol = self.config.get_deriv_symbol(symbol)
            
            # Solicitar precio actual
            request = {
                "ticks": deriv_symbol,
                "subscribe": 1,
                "req_id": self._get_request_id()
            }
            
            await self._send_request(request)
            
            # Esperar respuesta (máximo 10 segundos)
            for _ in range(50):  # 50 * 0.2 = 10 segundos
                if deriv_symbol in self.price_cache:
                    price_data = self.price_cache[deriv_symbol]
                    
                    # Verificar que el dato no sea muy antiguo (> 1 minuto)
                    if price_data["datetime"] > datetime.now() - timedelta(minutes=1):
                        return {
                            "symbol": symbol,
                            "price": price_data["price"],
                            "timestamp": price_data["timestamp"],
                            "change": 0  # Deriv no proporciona cambio directo
                        }
                
                await asyncio.sleep(0.2)
            
            logger.warning(f"⚠️ Timeout obteniendo precio para {symbol}")
            return None
            
        except Exception as e:
            logger.error(f"Error obteniendo precio para {symbol}: {e}")
            return None
    
    async def get_historical_data(self, symbol: str, count: int = 100) -> Optional[List[Dict[str, Any]]]:
        """Obtener datos históricos de un símbolo"""
        try:
            if not self.is_connected():
                await self.connect()
            
            deriv_symbol = self.config.get_deriv_symbol(symbol)
            
            # Solicitar datos históricos (ticks)
            request = {
                "ticks_history": deriv_symbol,
                "count": count,
                "end": "latest",
                "req_id": self._get_request_id()
            }
            
            response = await self._send_request_with_response(request)
            
            if response and "history" in response:
                history = response["history"]
                prices = history.get("prices", [])
                times = history.get("times", [])
                
                if prices and times:
                    historical_data = []
                    for i, (price, timestamp) in enumerate(zip(prices, times)):
                        historical_data.append({
                            "timestamp": timestamp,
                            "datetime": datetime.fromtimestamp(timestamp),
                            "price": float(price),
                            "close": float(price),  # Para compatibilidad con análisis técnico
                            "high": float(price),   # Los ticks no tienen OHLC, usar precio
                            "low": float(price),
                            "open": float(price),
                            "volume": 1000  # Volumen ficticio para análisis
                        })
                    
                    return historical_data
            
            return None
            
        except Exception as e:
            logger.error(f"Error obteniendo datos históricos para {symbol}: {e}")
            return None
    
    async def _send_request(self, request: Dict[str, Any]):
        """Enviar solicitud al WebSocket"""
        try:
            if not self.is_connected():
                raise Exception("WebSocket no conectado")
            
            message = json.dumps(request)
            await self.websocket.send(message)
            logger.debug(f"📤 Solicitud enviada: {request}")
            
        except Exception as e:
            logger.error(f"Error enviando solicitud: {e}")
            raise
    
    async def _send_request_with_response(self, request: Dict[str, Any], timeout: int = 30) -> Optional[Dict[str, Any]]:
        """Enviar solicitud y esperar respuesta específica"""
        try:
            req_id = request.get("req_id")
            if not req_id:
                req_id = self._get_request_id()
                request["req_id"] = req_id
            
            await self._send_request(request)
            
            # Esperar respuesta con el req_id correspondiente
            start_time = asyncio.get_event_loop().time()
            
            while asyncio.get_event_loop().time() - start_time < timeout:
                try:
                    message = await asyncio.wait_for(self.websocket.recv(), timeout=1.0)
                    data = json.loads(message)
                    
                    if data.get("req_id") == req_id:
                        return data
                        
                except asyncio.TimeoutError:
                    continue
                except Exception as e:
                    logger.error(f"Error esperando respuesta: {e}")
                    break
            
            logger.warning(f"⚠️ Timeout esperando respuesta para req_id {req_id}")
            return None
            
        except Exception as e:
            logger.error(f"Error en solicitud con respuesta: {e}")
            return None
    
    def _get_request_id(self) -> int:
        """Generar ID único para solicitud"""
        self.request_id += 1
        return self.request_id
