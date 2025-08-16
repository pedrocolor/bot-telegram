# Cómo usar tu Bot de Trading de Deriv

## El problema actual
Tu bot está funcionando correctamente y analizando los mercados, pero hay un error 400 al enviar mensajes. Esto indica que el CHAT_ID no está configurado correctamente.

## Pasos para configurar y usar el bot:

### 1. Obtener tu CHAT_ID correcto

**Opción A - Usando tu ID personal:**
1. Abre Telegram
2. Busca el bot `@get_id_bot` 
3. Envía `/start`
4. El bot te dará tu ID personal (será un número como `123456789`)

**Opción B - Para un grupo/canal:**
1. Agrega tu bot al grupo/canal
2. El ID del grupo será negativo (como `-987654321`)
3. Puedes usar `@get_id_bot` en el grupo también

### 2. Actualizar el CHAT_ID
Ve a la sección "Secrets" de tu proyecto en Replit y actualiza el valor de `CHAT_ID` con el número correcto.

### 3. Usar el bot
Una vez configurado correctamente:
- El bot enviará señales automáticamente cada 5 minutos
- Las señales aparecerán directamente en tu chat de Telegram
- No necesitas enviar comandos al bot, funciona automáticamente

## Ejemplo de señal que recibirás:
```
🚨 SEÑAL DE TRADING - BOOM500

🟢 SEÑAL DE COMPRA
🎯 Confianza: 75%

💰 Precio Actual: 1234.56789

📈 Mercado de Spikes Alcistas

📊 ANÁLISIS TÉCNICO:
• 🟢 RSI Sobreventa (28.5)
• 🟢 Precio sobre SMA20
• 🟢 MACD Positivo

⚠️ ADVERTENCIA: Solo para fines educativos
```

## Estado actual
✅ Bot conectado a Deriv API
✅ Análisis técnico funcionando
✅ Generando señales para BOOM500 y CRASH500
❌ Error enviando mensajes (CHAT_ID incorrecto)

Una vez actualices el CHAT_ID, las señales llegarán automáticamente a tu Telegram.