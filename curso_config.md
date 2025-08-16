# Configuración del Bot Multi-Cliente para Curso Hotmart

## Variables de Entorno Requeridas

### Configuración Básica
```
BOT_TOKEN=tu_bot_token_aqui
ADMIN_CHAT_ID=tu_chat_id_como_administrador
```

### Lista de Clientes Autorizados
```
AUTHORIZED_CLIENTS=chat_id1:Nombre_Estudiante1,chat_id2:Nombre_Estudiante2,chat_id3:Nombre_Estudiante3
```

**Ejemplo:**
```
AUTHORIZED_CLIENTS=123456789:Juan_Perez,987654321:Maria_Garcia,555666777:Carlos_Lopez
```

## Cómo Agregar Nuevos Estudiantes

### 1. Obtener CHAT_ID del Estudiante
- El estudiante debe buscar `@get_id_bot` en Telegram
- Enviar `/start` para obtener su CHAT_ID
- El estudiante te envía su CHAT_ID y nombre

### 2. Actualizar Lista de Clientes
1. Ve a Secrets en tu proyecto Replit
2. Edita `AUTHORIZED_CLIENTS`
3. Agrega el nuevo cliente: `,chat_id:nombre`
4. Guarda y reinicia el bot

### Ejemplo de adición:
**Antes:**
```
AUTHORIZED_CLIENTS=123456789:Juan_Perez,987654321:Maria_Garcia
```

**Después:**
```
AUTHORIZED_CLIENTS=123456789:Juan_Perez,987654321:Maria_Garcia,555666777:Carlos_Lopez
```

## Funciones del Administrador

Como administrador, recibirás:

### 📊 Reportes Automáticos
- Estado del bot al inicio
- Estadísticas de estudiantes cada 10 ciclos
- Intentos de acceso no autorizados
- Errores del sistema

### 🚨 Alertas de Seguridad
- Notificación cuando usuarios no autorizados intentan acceder
- CHAT_ID del usuario para potencial adición al curso

### 📈 Estadísticas en Tiempo Real
- Número total de estudiantes
- Estudiantes activos
- Total de señales enviadas
- Actividad por estudiante

## Características del Bot Educativo

### Para Estudiantes
✅ **Señales Educativas:** Con explicaciones didácticas
✅ **Símbolos de Práctica:** BOOM500, CRASH500, BOOM1000, CRASH1000
✅ **Análisis Simplificado:** RSI y medias móviles
✅ **Mensajes Personalizados:** Con nombre del estudiante
✅ **Recordatorios de Seguridad:** Gestión de riesgo

### Para el Instructor
✅ **Panel de Administración:** Control total del sistema
✅ **Gestión de Accesos:** Agregar/remover estudiantes fácilmente
✅ **Estadísticas Detalladas:** Monitoreo de actividad
✅ **Sistema de Seguridad:** Protección contra accesos no autorizados

## Configuración de Intervalos

```
SIGNAL_INTERVAL=600  # 10 minutos (recomendado para enseñanza)
```

**Intervalos sugeridos:**
- Curso básico: 600s (10 min)
- Curso intermedio: 300s (5 min)
- Curso avanzado: 180s (3 min)

## Escalabilidad

El sistema puede manejar:
- ✅ Hasta 100 estudiantes simultáneos
- ✅ Envío masivo de mensajes
- ✅ Control individual por estudiante
- ✅ Estadísticas detalladas por usuario

## Comandos del Sistema

### Para Estudiantes:
- `/start` - Activar bot (si autorizado)
- `/help` - Ayuda del curso
- `/status` - Ver estado personal

### Para Administrador:
- `/stats` - Estadísticas completas
- `/add_client chat_id nombre` - Agregar estudiante
- `/remove_client chat_id` - Remover estudiante
- `/broadcast mensaje` - Mensaje a todos

## Integración con Hotmart

### Flujo Recomendado:
1. **Estudiante compra el curso en Hotmart**
2. **Recibe instrucciones por email:**
   - Cómo obtener su CHAT_ID
   - Cómo contactarte para activación
3. **Tú agregas su CHAT_ID a la lista**
4. **El estudiante recibe acceso automático**

### Email Template para Estudiantes:
```
¡Bienvenido al Curso de Trading Deriv!

Para activar tu bot de señales:
1. Busca @get_id_bot en Telegram
2. Envía /start para obtener tu CHAT_ID
3. Envía tu CHAT_ID y nombre completo al instructor
4. Recibirás confirmación de activación

¡Comenzarás a recibir señales educativas inmediatamente!
```

## Monetización Avanzada

### Niveles de Acceso:
- **Básico:** Solo BOOM/CRASH principales
- **Premium:** Todos los índices sintéticos
- **VIP:** Señales en tiempo real + análisis avanzado

### Configuraciones por Nivel:
```
# Básico
AUTHORIZED_CLIENTS_BASIC=chat_id1:nombre1
SYMBOLS_BASIC=BOOM500,CRASH500

# Premium  
AUTHORIZED_CLIENTS_PREMIUM=chat_id2:nombre2
SYMBOLS_PREMIUM=BOOM500,CRASH500,BOOM1000,CRASH1000

# VIP
AUTHORIZED_CLIENTS_VIP=chat_id3:nombre3  
SYMBOLS_VIP=BOOM100,BOOM300,BOOM500,BOOM600,BOOM900,BOOM1000,BOOM3000,CRASH100,CRASH300,CRASH500,CRASH600,CRASH900,CRASH1000,CRASH3000
```