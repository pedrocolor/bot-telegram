"""
Manejador principal del bot de Telegram
"""

import asyncio
import logging
from datetime import datetime
from typing import Optional

from telegram import Bot, Update
from telegram.ext import Application, CommandHandler, ContextTypes
from telegram.constants import ParseMode

from config import Config
from deriv_api import DerivAPI
from signal_generator import SignalGenerator
from utils import format_price, format_percentage

logger = logging.getLogger(__name__)

class TradingSignalBot:
    """Bot principal de trading"""
    
    def __init__(self, config: Config):
        self.config = config
        if not config.BOT_TOKEN:
            raise ValueError("BOT_TOKEN es requerido")
        self.bot = Bot(token=config.BOT_TOKEN)
        self.application = None
        self.deriv_api = DerivAPI(config)
        self.signal_generator = SignalGenerator(config, self.deriv_api)
        self.auto_signal_task = None
        
    async def start(self):
        """Iniciar el bot"""
        try:
            # Crear aplicación
            self.application = Application.builder().token(self.config.BOT_TOKEN).build()
            
            # Registrar manejadores de comandos
            self._register_handlers()
            
            # Inicializar API de Deriv
            await self.deriv_api.connect()
            
            # Iniciar bot de Telegram
            await self.application.initialize()
            await self.application.start()
            await self.application.updater.start_polling()
            
            # Enviar mensaje de inicio
            await self._send_startup_message()
            
            # Iniciar señales automáticas si está habilitado
            if self.config.AUTO_SIGNALS:
                self.auto_signal_task = asyncio.create_task(self._auto_signal_loop())
            
            logger.info("✅ Bot iniciado correctamente")
            
        except Exception as e:
            logger.error(f"❌ Error al iniciar el bot: {e}")
            raise
    
    async def stop(self):
        """Detener el bot"""
        try:
            # Cancelar señales automáticas
            if self.auto_signal_task:
                self.auto_signal_task.cancel()
                try:
                    await self.auto_signal_task
                except asyncio.CancelledError:
                    pass
            
            # Detener bot de Telegram
            if self.application:
                await self.application.updater.stop()
                await self.application.stop()
                await self.application.shutdown()
            
            # Desconectar API de Deriv
            await self.deriv_api.disconnect()
            
            logger.info("✅ Bot detenido correctamente")
            
        except Exception as e:
            logger.error(f"❌ Error al detener el bot: {e}")
    
    def _register_handlers(self):
        """Registrar manejadores de comandos"""
        self.application.add_handler(CommandHandler("start", self._start_command))
        self.application.add_handler(CommandHandler("help", self._help_command))
        self.application.add_handler(CommandHandler("price", self._price_command))
        self.application.add_handler(CommandHandler("signal", self._signal_command))
        self.application.add_handler(CommandHandler("symbols", self._symbols_command))
        self.application.add_handler(CommandHandler("status", self._status_command))
    
    async def _start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Comando /start"""
        welcome_message = """
🤖 *Bot de Trading Deriv - Boom & Crash*

¡Bienvenido al bot de señales automáticas para índices sintéticos!

*Comandos disponibles:*
• `/start` - Mostrar este mensaje
• `/help` - Ayuda detallada
• `/price <símbolo>` - Precio actual
• `/signal <símbolo>` - Generar señal
• `/symbols` - Lista de símbolos disponibles
• `/status` - Estado del bot

*Símbolos disponibles:*
BOOM300, BOOM500, BOOM600, BOOM900, BOOM1000
CRASH300, CRASH500, CRASH600, CRASH900, CRASH1000

⚠️ *Advertencia:* Este bot es solo para fines educativos. No constituye asesoría financiera.
        """
        
        await update.message.reply_text(
            welcome_message,
            parse_mode=ParseMode.MARKDOWN
        )
    
    async def _help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Comando /help"""
        help_message = """
📖 *Guía de Uso del Bot*

*Comandos Básicos:*

🔸 `/price BOOM500` - Obtiene el precio actual del símbolo
🔸 `/signal CRASH300` - Genera una señal de trading
🔸 `/symbols` - Lista todos los símbolos disponibles
🔸 `/status` - Muestra el estado de conexión del bot

*Ejemplos:*
• `/price BOOM1000`
• `/signal CRASH500`

*Indicadores Técnicos Utilizados:*
• RSI (14 períodos)
• MACD (12, 26, 9)
• Medias Móviles (20, 50)

*Tipos de Señales:*
🟢 COMPRA - Condiciones alcistas
🔴 VENTA - Condiciones bajistas  
🟡 NEUTRAL - Sin señal clara

⚠️ *Importante:* Las señales son solo para fines educativos. Siempre haga su propia investigación antes de operar.
        """
        
        await update.message.reply_text(
            help_message,
            parse_mode=ParseMode.MARKDOWN
        )
    
    async def _price_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Comando /price"""
        try:
            if not context.args:
                await update.message.reply_text(
                    "❌ Uso: `/price <símbolo>`\nEjemplo: `/price BOOM500`",
                    parse_mode=ParseMode.MARKDOWN
                )
                return
            
            symbol = context.args[0].upper()
            
            if symbol not in self.config.DERIV_SYMBOL_MAP:
                await update.message.reply_text(
                    f"❌ Símbolo '{symbol}' no válido.\nUse `/symbols` para ver la lista completa.",
                    parse_mode=ParseMode.MARKDOWN
                )
                return
            
            # Obtener precio actual
            price_data = await self.deriv_api.get_current_price(symbol)
            
            if not price_data:
                await update.message.reply_text(
                    f"❌ No se pudo obtener el precio para {symbol}"
                )
                return
            
            # Formatear mensaje
            message = f"""
💰 *{symbol} - Precio Actual*

🔸 Precio: *{format_price(price_data['price'])}*
🔸 Cambio: {format_percentage(price_data.get('change', 0))}
🔸 Última actualización: `{datetime.now().strftime('%H:%M:%S')}`

📊 Use `/signal {symbol}` para generar una señal de trading
            """
            
            await update.message.reply_text(
                message.strip(),
                parse_mode=ParseMode.MARKDOWN
            )
            
        except Exception as e:
            logger.error(f"Error en comando price: {e}")
            await update.message.reply_text(
                "❌ Error al obtener el precio. Inténtelo nuevamente."
            )
    
    async def _signal_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Comando /signal"""
        try:
            if not context.args:
                await update.message.reply_text(
                    "❌ Uso: `/signal <símbolo>`\nEjemplo: `/signal BOOM500`",
                    parse_mode=ParseMode.MARKDOWN
                )
                return
            
            symbol = context.args[0].upper()
            
            if symbol not in self.config.DERIV_SYMBOL_MAP:
                await update.message.reply_text(
                    f"❌ Símbolo '{symbol}' no válido.\nUse `/symbols` para ver la lista completa.",
                    parse_mode=ParseMode.MARKDOWN
                )
                return
            
            # Mostrar mensaje de procesamiento
            processing_msg = await update.message.reply_text(
                f"🔄 Generando señal para {symbol}..."
            )
            
            # Generar señal
            signal = await self.signal_generator.generate_signal(symbol)
            
            # Eliminar mensaje de procesamiento
            await processing_msg.delete()
            
            if signal:
                await update.message.reply_text(
                    signal,
                    parse_mode=ParseMode.MARKDOWN
                )
            else:
                await update.message.reply_text(
                    f"❌ No se pudo generar señal para {symbol}"
                )
                
        except Exception as e:
            logger.error(f"Error en comando signal: {e}")
            await update.message.reply_text(
                "❌ Error al generar la señal. Inténtelo nuevamente."
            )
    
    async def _symbols_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Comando /symbols"""
        message = """
📊 *Símbolos Disponibles*

*Índices BOOM:*
• `BOOM300` - Boom 300
• `BOOM500` - Boom 500  
• `BOOM600` - Boom 600
• `BOOM900` - Boom 900
• `BOOM1000` - Boom 1000

*Índices CRASH:*
• `CRASH300` - Crash 300
• `CRASH500` - Crash 500
• `CRASH600` - Crash 600
• `CRASH900` - Crash 900
• `CRASH1000` - Crash 1000

*Uso:*
• `/price BOOM500`
• `/signal CRASH300`
        """
        
        await update.message.reply_text(
            message,
            parse_mode=ParseMode.MARKDOWN
        )
    
    async def _status_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Comando /status"""
        try:
            # Verificar conexión a Deriv
            deriv_status = "🟢 Conectado" if self.deriv_api.is_connected() else "🔴 Desconectado"
            
            # Estado de señales automáticas
            auto_signals_status = "🟢 Activo" if self.config.AUTO_SIGNALS else "🔴 Inactivo"
            
            message = f"""
📊 *Estado del Bot*

🔸 Conexión Deriv: {deriv_status}
🔸 Señales automáticas: {auto_signals_status}
🔸 Símbolos monitoreados: `{len(self.config.SYMBOLS)}`
🔸 Intervalo de señales: `{self.config.SIGNAL_INTERVAL}s`
🔸 Uptime: `{datetime.now().strftime('%H:%M:%S')}`

*Símbolos activos:*
{', '.join([f'`{s}`' for s in self.config.SYMBOLS])}
            """
            
            await update.message.reply_text(
                message,
                parse_mode=ParseMode.MARKDOWN
            )
            
        except Exception as e:
            logger.error(f"Error en comando status: {e}")
            await update.message.reply_text(
                "❌ Error al obtener el estado del bot"
            )
    
    async def _send_startup_message(self):
        """Enviar mensaje de inicio al canal configurado"""
        try:
            if self.config.CHAT_ID:
                startup_message = f"""
🚀 *Bot de Trading Iniciado*

✅ Conexión establecida con Deriv API
📊 Monitoreando {len(self.config.SYMBOLS)} símbolos
⏰ Iniciado: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

El bot está listo para generar señales automáticas.
                """
                
                await self.bot.send_message(
                    chat_id=self.config.CHAT_ID,
                    text=startup_message.strip(),
                    parse_mode=ParseMode.MARKDOWN
                )
        except Exception as e:
            logger.error(f"Error enviando mensaje de inicio: {e}")
    
    async def _auto_signal_loop(self):
        """Loop de señales automáticas"""
        logger.info("🔄 Iniciando generación automática de señales")
        
        while True:
            try:
                for symbol in self.config.SYMBOLS:
                    try:
                        signal = await self.signal_generator.generate_signal(symbol)
                        
                        if signal and ("🟢 COMPRA" in signal or "🔴 VENTA" in signal):
                            # Enviar señal al canal
                            await self.bot.send_message(
                                chat_id=self.config.CHAT_ID,
                                text=signal,
                                parse_mode=ParseMode.MARKDOWN
                            )
                            logger.info(f"📤 Señal enviada para {symbol}")
                        
                        # Pequeño delay entre símbolos
                        await asyncio.sleep(2)
                        
                    except Exception as e:
                        logger.error(f"Error generando señal automática para {symbol}: {e}")
                
                # Esperar hasta el próximo ciclo
                await asyncio.sleep(self.config.SIGNAL_INTERVAL)
                
            except asyncio.CancelledError:
                logger.info("🛑 Loop de señales automáticas cancelado")
                break
            except Exception as e:
                logger.error(f"Error en loop de señales automáticas: {e}")
                await asyncio.sleep(60)  # Esperar 1 minuto antes de reintentar
