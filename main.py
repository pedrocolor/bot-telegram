#!/usr/bin/env python3
"""
Bot de Telegram para señales de trading automáticas de índices sintéticos Boom y Crash de Deriv
"""

import asyncio
import logging
import os
import signal
import sys
from datetime import datetime

from bot_handler import TradingSignalBot
from config import Config
from utils import setup_logging

# Configurar logging
setup_logging()
logger = logging.getLogger(__name__)

class TradingBotApplication:
    def __init__(self):
        self.config = Config()
        self.bot = None
        self.running = False
        
    async def start(self):
        """Iniciar la aplicación del bot"""
        try:
            logger.info("🚀 Iniciando Bot de Trading de Deriv...")
            
            # Validar configuración
            if not self.config.validate():
                logger.error("❌ Configuración inválida. Revisar variables de entorno.")
                return False
            
            # Inicializar bot
            self.bot = TradingSignalBot(self.config)
            
            # Configurar manejo de señales para cierre limpio
            self._setup_signal_handlers()
            
            # Iniciar bot
            await self.bot.start()
            self.running = True
            
            logger.info("✅ Bot iniciado exitosamente")
            logger.info(f"📊 Monitoreando símbolos: {', '.join(self.config.SYMBOLS)}")
            
            # Mantener el bot corriendo
            while self.running:
                await asyncio.sleep(1)
                
        except KeyboardInterrupt:
            logger.info("🛑 Interrupción por teclado recibida")
        except Exception as e:
            logger.error(f"❌ Error crítico en la aplicación: {e}")
            return False
        finally:
            await self.stop()
    
    async def stop(self):
        """Detener la aplicación del bot"""
        try:
            logger.info("🛑 Deteniendo bot...")
            self.running = False
            
            if self.bot:
                await self.bot.stop()
            
            logger.info("✅ Bot detenido exitosamente")
            
        except Exception as e:
            logger.error(f"❌ Error al detener el bot: {e}")
    
    def _setup_signal_handlers(self):
        """Configurar manejadores de señales para cierre limpio"""
        def signal_handler(signum, frame):
            logger.info(f"📡 Señal {signum} recibida, cerrando aplicación...")
            self.running = False
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)

async def main():
    """Función principal"""
    app = TradingBotApplication()
    
    try:
        success = await app.start()
        if not success:
            sys.exit(1)
    except Exception as e:
        logger.error(f"❌ Error en la función principal: {e}")
        sys.exit(1)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("🛑 Aplicación terminada por el usuario")
    except Exception as e:
        logger.error(f"❌ Error fatal: {e}")
        sys.exit(1)
