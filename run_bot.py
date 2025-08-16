#!/usr/bin/env python3
"""
Script principal para ejecutar el bot de trading
Selecciona automáticamente la mejor versión disponible
"""

import asyncio
import os
import sys
import logging
from pathlib import Path

# Configurar logging básico
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def check_environment():
    """Verificar configuración del entorno"""
    required_vars = ['BOT_TOKEN', 'CHAT_ID']
    missing_vars = []
    
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        logger.error(f"❌ Variables de entorno faltantes: {', '.join(missing_vars)}")
        logger.info("📝 Configura estas variables en el archivo .env:")
        for var in missing_vars:
            logger.info(f"   {var}=tu_valor_aqui")
        return False
    
    return True

def select_bot_version():
    """Seleccionar la mejor versión del bot disponible"""
    bot_files = {
        'ultra_simple_bot.py': 'Bot Ultra Simple (Recomendado para empezar)',
        'simple_bot.py': 'Bot Simple con pandas-ta',
        'advanced_strategy_bot.py': 'Bot Avanzado (Requiere más recursos)',
        'multi_client_bot.py': 'Bot Multi-Cliente (Para cursos)'
    }
    
    available_bots = []
    for bot_file, description in bot_files.items():
        if Path(bot_file).exists():
            available_bots.append((bot_file, description))
    
    if not available_bots:
        logger.error("❌ No se encontraron archivos de bot")
        return None
    
    logger.info("🤖 Versiones de bot disponibles:")
    for i, (bot_file, description) in enumerate(available_bots, 1):
        logger.info(f"   {i}. {description}")
    
    # Seleccionar automáticamente el ultra simple (más estable)
    selected_bot = 'ultra_simple_bot.py'
    if Path(selected_bot).exists():
        logger.info(f"✅ Seleccionado automáticamente: {selected_bot}")
        return selected_bot
    else:
        # Fallback al primer disponible
        return available_bots[0][0]

async def run_selected_bot(bot_file):
    """Ejecutar el bot seleccionado"""
    try:
        logger.info(f"🚀 Iniciando {bot_file}...")
        
        # Importar y ejecutar el bot dinámicamente
        if bot_file == 'ultra_simple_bot.py':
            from ultra_simple_bot import main
        elif bot_file == 'simple_bot.py':
            from simple_bot import main
        elif bot_file == 'advanced_strategy_bot.py':
            from advanced_strategy_bot import main
        elif bot_file == 'multi_client_bot.py':
            from multi_client_bot import main
        else:
            logger.error(f"❌ Bot no reconocido: {bot_file}")
            return
        
        # Ejecutar el bot
        await main()
        
    except ImportError as e:
        logger.error(f"❌ Error importando {bot_file}: {e}")
        logger.info("💡 Instala las dependencias faltantes con: pip install -r requirements.txt")
    except Exception as e:
        logger.error(f"❌ Error ejecutando {bot_file}: {e}")

def main():
    """Función principal"""
    try:
        logger.info("🎯 === INICIANDO BOT DE TRADING DERIV ===")
        
        # Verificar configuración
        if not check_environment():
            logger.info("\n📋 PASOS PARA CONFIGURAR:")
            logger.info("1. Edita el archivo .env con tus datos")
            logger.info("2. Obtén tu BOT_TOKEN de @BotFather en Telegram")
            logger.info("3. Obtén tu CHAT_ID de @get_id_bot en Telegram")
            logger.info("4. Ejecuta nuevamente este script")
            return
        
        # Seleccionar versión del bot
        bot_file = select_bot_version()
        if not bot_file:
            return
        
        # Mostrar configuración actual
        logger.info("⚙️ CONFIGURACIÓN ACTUAL:")
        logger.info(f"   Bot Token: {'✅ Configurado' if os.getenv('BOT_TOKEN') else '❌ Faltante'}")
        logger.info(f"   Chat ID: {os.getenv('CHAT_ID', 'No configurado')}")
        logger.info(f"   Símbolos: {os.getenv('SYMBOLS', 'BOOM500,CRASH500')}")
        logger.info(f"   Intervalo: {os.getenv('SIGNAL_INTERVAL', '300')}s")
        
        # Ejecutar bot
        asyncio.run(run_selected_bot(bot_file))
        
    except KeyboardInterrupt:
        logger.info("\n🛑 Bot detenido por el usuario")
    except Exception as e:
        logger.error(f"❌ Error crítico: {e}")

if __name__ == "__main__":
    main()