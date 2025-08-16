"""
Generador de señales de trading
"""

import logging
from datetime import datetime
from typing import Optional, Dict, Any

from technical_analysis import TechnicalAnalysis
from utils import format_price, format_percentage

logger = logging.getLogger(__name__)

class SignalGenerator:
    """Generador de señales de trading"""
    
    def __init__(self, config, deriv_api):
        self.config = config
        self.deriv_api = deriv_api
        self.technical_analysis = TechnicalAnalysis(config)
        
        # Emojis para diferentes tipos de señales
        self.signal_emojis = {
            'STRONG_BUY': '🟢🟢',
            'BUY': '🟢',
            'HOLD': '🟡',
            'SELL': '🔴',
            'STRONG_SELL': '🔴🔴'
        }
        
        # Descripciones de acciones
        self.action_descriptions = {
            'STRONG_BUY': 'COMPRA FUERTE',
            'BUY': 'COMPRA',
            'HOLD': 'MANTENER',
            'SELL': 'VENTA',
            'STRONG_SELL': 'VENTA FUERTE'
        }
    
    async def generate_signal(self, symbol: str) -> Optional[str]:
        """Generar señal de trading para un símbolo"""
        try:
            logger.info(f"🔍 Generando señal para {symbol}")
            
            # Obtener datos históricos
            historical_data = await self.deriv_api.get_historical_data(symbol, count=100)
            
            if not historical_data:
                logger.warning(f"⚠️ No se pudieron obtener datos históricos para {symbol}")
                return self._format_error_message(symbol, "No hay datos disponibles")
            
            # Calcular indicadores técnicos
            indicators = self.technical_analysis.calculate_indicators(historical_data)
            
            if not indicators:
                logger.warning(f"⚠️ No se pudieron calcular indicadores para {symbol}")
                return self._format_error_message(symbol, "Error en análisis técnico")
            
            # Analizar tendencia
            trend_analysis = self.technical_analysis.analyze_trend(indicators)
            
            # Generar recomendación
            recommendation = self.technical_analysis.generate_recommendation(trend_analysis, indicators)
            
            # Formatear mensaje de señal
            signal_message = self._format_signal_message(
                symbol, 
                indicators, 
                trend_analysis, 
                recommendation
            )
            
            logger.info(f"✅ Señal generada para {symbol}: {recommendation['action']}")
            return signal_message
            
        except Exception as e:
            logger.error(f"❌ Error generando señal para {symbol}: {e}")
            return self._format_error_message(symbol, "Error interno del sistema")
    
    def _format_signal_message(
        self, 
        symbol: str, 
        indicators: Dict[str, Any], 
        trend_analysis: Dict[str, Any], 
        recommendation: Dict[str, Any]
    ) -> str:
        """Formatear mensaje de señal"""
        try:
            action = recommendation.get('action', 'HOLD')
            confidence = recommendation.get('confidence', 0)
            risk_level = recommendation.get('risk_level', 'HIGH')
            
            # Encabezado de la señal
            emoji = self.signal_emojis.get(action, '🟡')
            action_desc = self.action_descriptions.get(action, 'MANTENER')
            
            message = f"🚨 *SEÑAL DE TRADING - {symbol}*\n\n"
            message += f"{emoji} *{action_desc}*\n"
            message += f"🎯 Confianza: *{confidence}%*\n"
            message += f"⚠️ Riesgo: *{risk_level}*\n\n"
            
            # Información de precio
            if 'price' in indicators:
                price_info = indicators['price']
                current_price = price_info.get('current', 0)
                change = price_info.get('change', 0)
                
                message += f"💰 *Precio Actual:* `{format_price(current_price)}`\n"
                message += f"📊 *Cambio:* {format_percentage(change)}\n\n"
            
            # Análisis técnico detallado
            message += "📈 *ANÁLISIS TÉCNICO*\n"
            
            # RSI
            if 'rsi' in indicators and indicators['rsi']['current'] is not None:
                rsi = indicators['rsi']['current']
                if rsi > indicators['rsi']['overbought']:
                    rsi_status = "🔴 Sobrecompra"
                elif rsi < indicators['rsi']['oversold']:
                    rsi_status = "🟢 Sobreventa"
                else:
                    rsi_status = "🟡 Neutral"
                
                message += f"• RSI (14): `{rsi:.1f}` {rsi_status}\n"
            
            # MACD
            if 'macd' in indicators and indicators['macd']['macd'] is not None:
                macd = indicators['macd']['macd']
                signal_line = indicators['macd'].get('signal')
                
                if signal_line is not None:
                    macd_status = "🟢 Alcista" if macd > signal_line else "🔴 Bajista"
                else:
                    macd_status = "🟢 Positivo" if macd > 0 else "🔴 Negativo"
                
                message += f"• MACD: `{macd:.4f}` {macd_status}\n"
            
            # Medias Móviles
            if 'sma' in indicators and indicators['sma']['short'] and indicators['sma']['long']:
                sma_short = indicators['sma']['short']
                sma_long = indicators['sma']['long']
                sma_status = "🟢 Alcista" if sma_short > sma_long else "🔴 Bajista"
                
                message += f"• SMA 20/50: {sma_status}\n"
            
            # Bandas de Bollinger
            if 'bollinger' in indicators and 'price' in indicators:
                current_price = indicators['price']['current']
                bb_upper = indicators['bollinger'].get('upper')
                bb_lower = indicators['bollinger'].get('lower')
                
                if bb_upper and bb_lower:
                    if current_price > bb_upper:
                        bb_status = "🔴 Sobre banda superior"
                    elif current_price < bb_lower:
                        bb_status = "🟢 Bajo banda inferior"
                    else:
                        bb_status = "🟡 Entre bandas"
                    
                    message += f"• Bollinger: {bb_status}\n"
            
            message += "\n"
            
            # Señales específicas
            signals = trend_analysis.get('signals', [])
            if signals:
                message += "🔍 *SEÑALES DETECTADAS*\n"
                for signal in signals[:5]:  # Mostrar máximo 5 señales
                    message += f"• {signal}\n"
                message += "\n"
            
            # Razonamiento
            reasoning = recommendation.get('reasoning', [])
            if reasoning:
                message += "💡 *JUSTIFICACIÓN*\n"
                for reason in reasoning:
                    message += f"• {reason}\n"
                message += "\n"
            
            # Información específica para Boom/Crash
            message += self._add_boom_crash_info(symbol)
            
            # Timestamp y disclaimer
            message += f"⏰ *Generado:* `{datetime.now().strftime('%H:%M:%S')}`\n\n"
            message += "⚠️ _Esta señal es solo para fines educativos._\n"
            message += "_No constituye asesoría financiera._\n"
            message += "_Opere bajo su propio riesgo._"
            
            return message
            
        except Exception as e:
            logger.error(f"❌ Error formateando mensaje de señal: {e}")
            return self._format_error_message(symbol, "Error formateando señal")
    
    def _add_boom_crash_info(self, symbol: str) -> str:
        """Agregar información específica de Boom/Crash"""
        try:
            info = ""
            
            if "BOOM" in symbol.upper():
                info += "💥 *ÍNDICE BOOM*\n"
                info += "• Simula picos súbitos alcistas\n"
                info += "• Mayor volatilidad en números bajos\n"
                info += "• Ideal para estrategias de momentum\n\n"
                
            elif "CRASH" in symbol.upper():
                info += "💔 *ÍNDICE CRASH*\n"
                info += "• Simula caídas súbitas\n" 
                info += "• Mayor volatilidad en números bajos\n"
                info += "• Ideal para estrategias contrarias\n\n"
            
            # Extraer número del símbolo
            number = ''.join(filter(str.isdigit, symbol))
            if number:
                frequency = int(number)
                if frequency <= 500:
                    info += f"⚡ *Frecuencia {frequency}:* Alta volatilidad\n"
                else:
                    info += f"🐌 *Frecuencia {frequency}:* Menor volatilidad\n"
                info += "\n"
            
            return info
            
        except Exception as e:
            logger.error(f"Error agregando info Boom/Crash: {e}")
            return ""
    
    def _format_error_message(self, symbol: str, error_description: str) -> str:
        """Formatear mensaje de error"""
        return f"""
❌ *ERROR - {symbol}*

No se pudo generar señal: {error_description}

🔄 Intente nuevamente en unos minutos
⚠️ Verifique la conexión a Deriv API
        """.strip()
