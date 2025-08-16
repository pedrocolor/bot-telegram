# Bot de Trading Deriv - Boom & Crash

Bot de Telegram para señales automáticas de trading de índices sintéticos Boom y Crash de Deriv con análisis técnico avanzado.

## 🚀 Características

- **Bot de Telegram funcional** con comandos interactivos
- **Conexión a Deriv API** para datos en tiempo real
- **Análisis técnico automático** con RSI, MACD y medias móviles
- **Señales automáticas** con diferentes niveles de confianza
- **Soporte completo para Boom/Crash** (300, 500, 600, 900, 1000)
- **Formateo profesional** con emojis y estructura clara
- **Sistema de logging** para monitoreo
- **Reconexión automática** y manejo de errores

## 📊 Indicadores Técnicos

- **RSI (14 períodos)**: Identificación de sobrecompra/sobreventa
- **MACD (12,26,9)**: Análisis de momentum y tendencia
- **Medias Móviles (SMA 20/50)**: Dirección de tendencia
- **Medias Móviles Exponenciales (EMA)**: Señales más sensibles
- **Bandas de Bollinger**: Niveles de soporte y resistencia

## 🛠️ Instalación

### Prerrequisitos

```bash
# Python 3.8 o superior
python --version

# Instalar dependencias
pip install python-telegram-bot>=20.0
pip install websocket-client
pip install pandas
pip install pandas-ta
pip install python-dotenv
pip install asyncio
