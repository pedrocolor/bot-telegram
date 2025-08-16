"""
Módulo de análisis técnico para indicadores de trading
"""

import logging
import pandas as pd
import pandas_ta as ta
from typing import Dict, List, Optional, Any
from datetime import datetime

logger = logging.getLogger(__name__)

class TechnicalAnalysis:
    """Clase para cálculos de análisis técnico"""
    
    def __init__(self, config):
        self.config = config
    
    def calculate_indicators(self, data: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """Calcular todos los indicadores técnicos"""
        try:
            if not data or len(data) < 50:
                logger.warning("⚠️ Datos insuficientes para análisis técnico")
                return None
            
            # Convertir a DataFrame
            df = pd.DataFrame(data)
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='s')
            df.set_index('timestamp', inplace=True)
            df.sort_index(inplace=True)
            
            # Asegurar que las columnas sean numéricas
            numeric_columns = ['open', 'high', 'low', 'close', 'volume']
            for col in numeric_columns:
                if col in df.columns:
                    df[col] = pd.to_numeric(df[col], errors='coerce')
            
            # Usar 'price' como 'close' si no existe 'close'
            if 'close' not in df.columns and 'price' in df.columns:
                df['close'] = pd.to_numeric(df['price'], errors='coerce')
            
            # Verificar que tenemos datos de precio
            if 'close' not in df.columns or df['close'].isna().all():
                logger.error("❌ No hay datos de precio válidos")
                return None
            
            # Rellenar valores NaN con el método forward fill
            df['close'].fillna(method='ffill', inplace=True)
            
            # Calcular indicadores
            indicators = self._calculate_all_indicators(df)
            
            return indicators
            
        except Exception as e:
            logger.error(f"❌ Error calculando indicadores: {e}")
            return None
    
    def _calculate_all_indicators(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Calcular todos los indicadores técnicos"""
        try:
            indicators = {}
            
            # RSI
            rsi_values = ta.rsi(df['close'], length=self.config.RSI_PERIOD)
            if not rsi_values.isna().all():
                indicators['rsi'] = {
                    'current': float(rsi_values.iloc[-1]) if not pd.isna(rsi_values.iloc[-1]) else None,
                    'previous': float(rsi_values.iloc[-2]) if len(rsi_values) > 1 and not pd.isna(rsi_values.iloc[-2]) else None,
                    'overbought': self.config.RSI_OVERBOUGHT,
                    'oversold': self.config.RSI_OVERSOLD
                }
            
            # MACD
            macd_data = ta.macd(
                df['close'], 
                fast=self.config.MACD_FAST,
                slow=self.config.MACD_SLOW,
                signal=self.config.MACD_SIGNAL
            )
            
            if macd_data is not None and not macd_data.empty:
                macd_col = f'MACD_{self.config.MACD_FAST}_{self.config.MACD_SLOW}_{self.config.MACD_SIGNAL}'
                signal_col = f'MACDs_{self.config.MACD_FAST}_{self.config.MACD_SLOW}_{self.config.MACD_SIGNAL}'
                hist_col = f'MACDh_{self.config.MACD_FAST}_{self.config.MACD_SLOW}_{self.config.MACD_SIGNAL}'
                
                indicators['macd'] = {
                    'macd': float(macd_data[macd_col].iloc[-1]) if macd_col in macd_data.columns and not pd.isna(macd_data[macd_col].iloc[-1]) else None,
                    'signal': float(macd_data[signal_col].iloc[-1]) if signal_col in macd_data.columns and not pd.isna(macd_data[signal_col].iloc[-1]) else None,
                    'histogram': float(macd_data[hist_col].iloc[-1]) if hist_col in macd_data.columns and not pd.isna(macd_data[hist_col].iloc[-1]) else None
                }
            
            # Medias Móviles
            sma_short = ta.sma(df['close'], length=self.config.SMA_SHORT)
            sma_long = ta.sma(df['close'], length=self.config.SMA_LONG)
            
            indicators['sma'] = {
                'short': float(sma_short.iloc[-1]) if not sma_short.isna().all() and not pd.isna(sma_short.iloc[-1]) else None,
                'long': float(sma_long.iloc[-1]) if not sma_long.isna().all() and not pd.isna(sma_long.iloc[-1]) else None,
                'short_period': self.config.SMA_SHORT,
                'long_period': self.config.SMA_LONG
            }
            
            # EMA (Exponential Moving Average)
            ema_short = ta.ema(df['close'], length=self.config.SMA_SHORT)
            ema_long = ta.ema(df['close'], length=self.config.SMA_LONG)
            
            indicators['ema'] = {
                'short': float(ema_short.iloc[-1]) if not ema_short.isna().all() and not pd.isna(ema_short.iloc[-1]) else None,
                'long': float(ema_long.iloc[-1]) if not ema_long.isna().all() and not pd.isna(ema_long.iloc[-1]) else None
            }
            
            # Bandas de Bollinger
            bb_data = ta.bbands(df['close'], length=20, std=2)
            if bb_data is not None and not bb_data.empty:
                indicators['bollinger'] = {
                    'upper': float(bb_data['BBU_20_2.0'].iloc[-1]) if 'BBU_20_2.0' in bb_data.columns and not pd.isna(bb_data['BBU_20_2.0'].iloc[-1]) else None,
                    'middle': float(bb_data['BBM_20_2.0'].iloc[-1]) if 'BBM_20_2.0' in bb_data.columns and not pd.isna(bb_data['BBM_20_2.0'].iloc[-1]) else None,
                    'lower': float(bb_data['BBL_20_2.0'].iloc[-1]) if 'BBL_20_2.0' in bb_data.columns and not pd.isna(bb_data['BBL_20_2.0'].iloc[-1]) else None
                }
            
            # Precio actual
            current_price = float(df['close'].iloc[-1])
            previous_price = float(df['close'].iloc[-2]) if len(df) > 1 else current_price
            
            indicators['price'] = {
                'current': current_price,
                'previous': previous_price,
                'change': ((current_price - previous_price) / previous_price * 100) if previous_price != 0 else 0
            }
            
            # Volumen (si está disponible)
            if 'volume' in df.columns and not df['volume'].isna().all():
                indicators['volume'] = {
                    'current': float(df['volume'].iloc[-1]),
                    'average': float(df['volume'].tail(20).mean()) if len(df) >= 20 else float(df['volume'].mean())
                }
            
            return indicators
            
        except Exception as e:
            logger.error(f"❌ Error en cálculo de indicadores: {e}")
            return {}
    
    def analyze_trend(self, indicators: Dict[str, Any]) -> Dict[str, Any]:
        """Analizar tendencia basado en indicadores"""
        try:
            trend_analysis = {
                'trend': 'NEUTRAL',
                'strength': 0,
                'confidence': 0,
                'signals': []
            }
            
            signals = []
            strength_score = 0
            
            # Análisis RSI
            if 'rsi' in indicators and indicators['rsi']['current'] is not None:
                rsi = indicators['rsi']['current']
                
                if rsi > indicators['rsi']['overbought']:
                    signals.append(f"🔴 RSI Sobrecompra ({rsi:.1f})")
                    strength_score -= 2
                elif rsi < indicators['rsi']['oversold']:
                    signals.append(f"🟢 RSI Sobreventa ({rsi:.1f})")
                    strength_score += 2
                else:
                    signals.append(f"🟡 RSI Neutral ({rsi:.1f})")
            
            # Análisis MACD
            if 'macd' in indicators and indicators['macd']['macd'] is not None:
                macd = indicators['macd']['macd']
                signal = indicators['macd']['signal']
                
                if signal is not None:
                    if macd > signal:
                        signals.append("🟢 MACD Alcista")
                        strength_score += 1
                    else:
                        signals.append("🔴 MACD Bajista")
                        strength_score -= 1
                
                if macd > 0:
                    signals.append("🟢 MACD > 0")
                    strength_score += 1
                else:
                    signals.append("🔴 MACD < 0")
                    strength_score -= 1
            
            # Análisis Medias Móviles
            if 'sma' in indicators and indicators['sma']['short'] and indicators['sma']['long']:
                sma_short = indicators['sma']['short']
                sma_long = indicators['sma']['long']
                
                if sma_short > sma_long:
                    signals.append(f"🟢 SMA {indicators['sma']['short_period']} > SMA {indicators['sma']['long_period']}")
                    strength_score += 1
                else:
                    signals.append(f"🔴 SMA {indicators['sma']['short_period']} < SMA {indicators['sma']['long_period']}")
                    strength_score -= 1
            
            # Análisis EMA
            if 'ema' in indicators and indicators['ema']['short'] and indicators['ema']['long']:
                ema_short = indicators['ema']['short']
                ema_long = indicators['ema']['long']
                
                if ema_short > ema_long:
                    signals.append("🟢 EMA Tendencia Alcista")
                    strength_score += 1
                else:
                    signals.append("🔴 EMA Tendencia Bajista")
                    strength_score -= 1
            
            # Análisis Bandas de Bollinger
            if 'bollinger' in indicators and 'price' in indicators:
                current_price = indicators['price']['current']
                bb_upper = indicators['bollinger'].get('upper')
                bb_lower = indicators['bollinger'].get('lower')
                bb_middle = indicators['bollinger'].get('middle')
                
                if bb_upper and bb_lower and bb_middle:
                    if current_price > bb_upper:
                        signals.append("🔴 Precio > Banda Superior")
                        strength_score -= 1
                    elif current_price < bb_lower:
                        signals.append("🟢 Precio < Banda Inferior")
                        strength_score += 1
                    else:
                        signals.append("🟡 Precio entre Bandas")
            
            # Determinar tendencia general
            if strength_score >= 3:
                trend_analysis['trend'] = 'BULLISH'
                trend_analysis['confidence'] = min(85, 50 + (strength_score * 5))
            elif strength_score <= -3:
                trend_analysis['trend'] = 'BEARISH'
                trend_analysis['confidence'] = min(85, 50 + (abs(strength_score) * 5))
            else:
                trend_analysis['trend'] = 'NEUTRAL'
                trend_analysis['confidence'] = 50
            
            trend_analysis['strength'] = strength_score
            trend_analysis['signals'] = signals
            
            return trend_analysis
            
        except Exception as e:
            logger.error(f"❌ Error analizando tendencia: {e}")
            return {
                'trend': 'NEUTRAL',
                'strength': 0,
                'confidence': 0,
                'signals': ['❌ Error en análisis']
            }
    
    def generate_recommendation(self, trend_analysis: Dict[str, Any], indicators: Dict[str, Any]) -> Dict[str, Any]:
        """Generar recomendación de trading"""
        try:
            recommendation = {
                'action': 'HOLD',
                'confidence': trend_analysis.get('confidence', 0),
                'reasoning': [],
                'risk_level': 'MEDIUM'
            }
            
            trend = trend_analysis.get('trend', 'NEUTRAL')
            strength = trend_analysis.get('strength', 0)
            confidence = trend_analysis.get('confidence', 0)
            
            # Determinar acción basada en tendencia y fuerza
            if trend == 'BULLISH' and strength >= 3:
                if confidence >= 70:
                    recommendation['action'] = 'STRONG_BUY'
                    recommendation['risk_level'] = 'LOW'
                else:
                    recommendation['action'] = 'BUY'
                    recommendation['risk_level'] = 'MEDIUM'
                
                recommendation['reasoning'].append("Múltiples indicadores señalan tendencia alcista")
                
            elif trend == 'BEARISH' and strength <= -3:
                if confidence >= 70:
                    recommendation['action'] = 'STRONG_SELL'
                    recommendation['risk_level'] = 'LOW'
                else:
                    recommendation['action'] = 'SELL'
                    recommendation['risk_level'] = 'MEDIUM'
                
                recommendation['reasoning'].append("Múltiples indicadores señalan tendencia bajista")
                
            else:
                recommendation['action'] = 'HOLD'
                recommendation['risk_level'] = 'HIGH'
                recommendation['reasoning'].append("Señales mixtas o insuficientes para operar")
            
            # Consideraciones específicas para Boom/Crash
            if 'price' in indicators:
                current_price = indicators['price']['current']
                change = indicators['price'].get('change', 0)
                
                if abs(change) > 5:  # Cambio > 5%
                    recommendation['risk_level'] = 'HIGH'
                    recommendation['reasoning'].append(f"Alta volatilidad detectada ({change:+.1f}%)")
            
            return recommendation
            
        except Exception as e:
            logger.error(f"❌ Error generando recomendación: {e}")
            return {
                'action': 'HOLD',
                'confidence': 0,
                'reasoning': ['❌ Error generando recomendación'],
                'risk_level': 'HIGH'
            }
