"""
Módulo de Gestión de Riesgo para Trading Bot
Implementa reglas profesionales de trading
"""

from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import logging

logger = logging.getLogger(__name__)

class RiskManagementRules:
    """Reglas de gestión de riesgo para trading educativo"""
    
    def __init__(self):
        # Regla de las 13 velas - consejo del instructor
        self.max_candles_without_reaction = 13
        
        # Otras reglas importantes
        self.max_position_size_percent = 2.0  # Máximo 2% del capital
        self.max_daily_loss_percent = 5.0     # Máximo 5% pérdida diaria
        self.max_consecutive_losses = 3       # Máximo 3 pérdidas seguidas
        
    def get_13_candle_rule_message(self) -> str:
        """Obtener mensaje educativo de la regla de 13 velas"""
        return f"""⏰ *REGLA DE LAS 13 VELAS* (Consejo del Instructor):

🎯 **Concepto Clave:**
• Si después de {self.max_candles_without_reaction} velas no hay reacción favorable
• CIERRE la operación inmediatamente
• No espere más - proteja su capital

📚 **¿Por qué funciona esta regla?**
• Los mercados sintéticos tienen patrones específicos
• Si no hay movimiento en 13 velas, la señal perdió fuerza
• Es mejor preservar capital que esperar "milagros"

🔥 **Disciplina Mental:**
• La regla elimina la emoción de la decisión
• Previene el "revenge trading" (trading por venganza)
• Mantiene pérdidas pequeñas y manejables

💡 **Aplicación Práctica:**
• Contar velas desde la entrada
• Al llegar a la vela #13 sin ganancia → SALIR
• No importa si "se ve prometedor" → DISCIPLINA

⚠️ **Recuerde:** Es mejor salir con pérdida pequeña que esperar pérdida grande"""
    
    def get_position_sizing_rules(self, account_balance: float = 1000) -> Dict[str, any]:
        """Calcular tamaño de posición basado en reglas de riesgo"""
        max_risk_amount = account_balance * (self.max_position_size_percent / 100)
        
        return {
            "account_balance": account_balance,
            "max_risk_percent": self.max_position_size_percent,
            "max_risk_amount": max_risk_amount,
            "recommended_stake": max_risk_amount,
            "message": f"""💰 *GESTIÓN DE CAPITAL*

🏦 **Regla del {self.max_position_size_percent}%:**
• Balance simulado: ${account_balance:.2f}
• Riesgo máximo por operación: ${max_risk_amount:.2f}
• Esto protege su capital a largo plazo

📊 **¿Por qué solo {self.max_position_size_percent}%?**
• Permite 50 operaciones consecutivas perdedoras sin quebrar
• Da espacio para que la estrategia funcione
• Reduce el estrés psicológico

🎯 **Objetivo:** Preservar capital mientras aprende"""
        }
    
    def get_daily_limits_warning(self) -> str:
        """Obtener advertencia sobre límites diarios"""
        return f"""🚨 *LÍMITES DIARIOS DE TRADING*

📉 **Regla del {self.max_daily_loss_percent}% Diario:**
• Si pierde {self.max_daily_loss_percent}% del capital en un día → PARE
• Cierre la plataforma y descanse
• Mañana será un nuevo día

🔄 **Regla de {self.max_consecutive_losses} Pérdidas Consecutivas:**
• Si tiene {self.max_consecutive_losses} pérdidas seguidas → PARE
• Analice qué está pasando mal
• Revise la estrategia antes de continuar

🧠 **Psicología del Trading:**
• Las emociones nublan el juicio
• Los límites protegen de decisiones impulsivas
• La consistencia vence a las "rachas"

💡 **Consejo del Instructor:** 
El trading exitoso no es sobre ganar siempre, sino sobre perder poco cuando se equivoca."""
    
    def format_complete_risk_message(self, symbol: str) -> str:
        """Formatear mensaje completo de gestión de riesgo"""
        position_rules = self.get_position_sizing_rules()
        
        return f"""🛡️ *GESTIÓN DE RIESGO COMPLETA - {symbol}*

{self.get_13_candle_rule_message()}

{position_rules["message"]}

{self.get_daily_limits_warning()}

📋 **CHECKLIST ANTES DE OPERAR:**
✅ ¿Entiendo la señal?
✅ ¿Calculé mi riesgo (máx {self.max_position_size_percent}%)?
✅ ¿Tengo mi plan de salida?
✅ ¿Estoy emocionalmente estable?

🎓 **RECUERDE:** Estas reglas separan a los traders exitosos de los que pierden dinero."""

class TradingPsychology:
    """Mensajes educativos sobre psicología del trading"""
    
    @staticmethod
    def get_discipline_message() -> str:
        """Mensaje sobre disciplina en el trading"""
        return """🧠 *PSICOLOGÍA DEL TRADING EXITOSO*

💪 **La Disciplina es el 80% del Éxito:**
• Seguir las reglas incluso cuando "no quiera"
• Aceptar pérdidas pequeñas sin emocionarse
• No cambiar la estrategia por una mala racha

😤 **Enemigos del Trader:**
• FOMO (Fear of Missing Out) - Miedo a perderse
• Revenge Trading - Operar por venganza
• Overconfidence - Exceso de confianza

🎯 **Mentalidad Ganadora:**
• "Soy un gestor de riesgo, no un apostador"
• "Las pérdidas son parte del negocio"
• "La consistencia vence a la suerte"

📚 **Tarea:** Escriba estas reglas y léalas antes de cada sesión de trading."""
    
    @staticmethod
    def get_patience_message() -> str:
        """Mensaje sobre paciencia en el trading"""
        return """⏳ *LA PACIENCIA DEL TRADER PROFESIONAL*

🎯 **Calidad sobre Cantidad:**
• Mejor 3 señales excelentes que 10 mediocres
• El mercado siempre tendrá oportunidades
• La prisa es enemiga de la precisión

🚫 **Evite el Overtrading:**
• No opere por aburrimiento
• No "fuerce" señales que no existen
• Aprenda a decir "hoy no hay oportunidades"

💎 **La Espera es Parte del Trading:**
• Los mejores traders esperan su momento
• Una buena configuración puede tomar horas
• La paciencia se recompensa con mejores resultados

🧘 **Ejercicio Mental:** Antes de cada operación, respire profundo y pregunte: "¿Esta es realmente una buena oportunidad?\""""

def get_educational_risk_tips() -> List[str]:
    """Obtener tips educativos rotativos sobre gestión de riesgo"""
    tips = [
        "💡 **Tip del Día:** La regla de las 13 velas previene el 70% de las pérdidas grandes",
        "🎯 **Recuerde:** Solo arriesgue 2% por operación - su capital es su herramienta de trabajo",
        "⚡ **Importante:** 3 pérdidas consecutivas = hora de parar y analizar qué pasa",
        "🛡️ **Protección:** Un stop loss pequeño es mejor que una pérdida grande",
        "📊 **Estadística:** Los traders exitosos tienen razón solo 40-60% del tiempo, pero gestionan bien el riesgo",
        "🧠 **Psicología:** Si se siente ansioso por una operación, probablemente está arriesgando demasiado",
        "⏰ **Timing:** Es mejor perderse una buena operación que entrar en una mala",
        "💪 **Disciplina:** Seguir las reglas cuando no quiere es lo que lo hace profesional"
    ]
    
    return tips