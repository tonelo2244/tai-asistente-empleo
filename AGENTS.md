# AGENTS.md — TAI (tai-asistente-empleo)

## Qué es

TAI es un asistente de empleo: análisis de perfil y de CV, comparación con ofertas, generación de búsqueda en LinkedIn, optimización de LinkedIn y simulador de entrevistas.
Se está adaptando para que su dueño (Toni, desarrollador junior) encuentre su primer empleo cuanto antes.

## Stack

- Backend: Django 6 + Django REST Framework, SQLite en local y PostgreSQL en producción, autenticación por token. Carpeta backend/.
- Frontend: React 19 + TypeScript + Vite + React Router. Carpeta frontend/.
- IA: OpenAI, solo a través de usuarios/openai_service.py y usuarios/openai_prompts.py.

## Comandos

- Tests backend (desde backend/): OPENAI_API_KEY= venv/bin/python manage.py test → hoy hay 171 tests y todos deben pasar.
- Frontend (desde frontend/): npm run build y npm run lint

## Arquitectura actual (verificada en el código)

- Backend: una única app, `usuarios`, con models.py, views.py, serializers.py, urls.py y tests.py.
- Las vistas son funciones con @api_view y @permission_classes([IsAuthenticated]). Toda consulta filtra por request.user.
- Los motores de reglas (utils.py, comparador.py, optimizador_linkedin.py, evaluador_entrevista.py, generador_busqueda_empleo.py) son Python puro, sin imports de Django. Debe seguir así.
- Principio del proyecto: reglas primero, IA después. Puntuaciones y clasificaciones las calculan reglas; la IA solo redacta o enriquece texto, siempre con fallback si falla.
- Tests: tests.py usa SimpleTestCase para reglas y TestCase para endpoints. Las llamadas a OpenAI se simulan con unittest.mock; nunca hay red real en los tests.
- Frontend: pages/ (una por pantalla), services/api.ts (todas las llamadas HTTP, con interfaces TypeScript, el token se pasa como parámetro), context/AuthContext.tsx, rutas en App.tsx con RutaProtegida, tarjetas de acceso en Dashboard.tsx.

## Objetivo único

Solo se implementa lo que ayude a enviar mejores candidaturas o a rendir mejor en entrevistas, en este orden:

1. Tracker de candidaturas.
2. Versiones de CV.
3. Filtro tipo ATS por oferta (keywords que faltan, requisitos no cumplidos).
4. Preparación de entrevistas ligada a cada oferta.
   Cualquier otra idea se anota en docs/PENDIENTES.md y NO se implementa.

## Cómo trabajar

- Plan primero: antes de escribir código, explica qué harás, qué archivos tocas y qué riesgos hay. Espera mi confirmación.
- Un paso pequeño cada vez. El backend se prueba (con tests) antes de empezar el frontend de esa funcionalidad.
- Al terminar cada paso, da el comando exacto para verificarlo y el resultado esperado.
- Si hay una decisión de diseño (modelos, relaciones, endpoints), preséntala con opciones y trade-offs y espera mi decisión.
- Si no estás seguro de algo, pregunta en lugar de suponer.

## Reglas de código

- Cambios aditivos: no modifiques código existente y aprobado salvo que sea imprescindible; si lo es, avísame antes y explica por qué.
- No modifiques las migraciones existentes. Los cambios de modelos van en migraciones nuevas.
- Código simple y mantenible, sin sobreingeniería ni abstracciones innecesarias.
- Nombres descriptivos en español, como en el resto del proyecto. Comentarios solo donde aporten comprensión.
- Nivel junior: tengo que poder explicar y defender cada línea en una entrevista.
- Cada usuario solo accede a sus propios datos.
- Nunca pongas claves ni credenciales en el código. No leas ni modifiques archivos .env, db.sqlite3 ni la carpeta media/.

## Prohibido sin pedirme permiso

- Hacer commit, push o cambiar de rama.
- Instalar o actualizar dependencias.
- Borrar archivos o migraciones.
- Tocar la configuración de despliegue ni la BASE_URL de frontend/src/services/api.ts (es una tarea aparte).
- Hacer scraping de portales de empleo o enviar candidaturas automáticamente. TAI prepara y el usuario revisa y envía a mano.

## Estilo de respuesta

En español. Directo, sin relleno. Comandos listos para copiar y pegar.

## Ahorro de contexto
- No leas archivos completos de más de 300 líneas (usuarios/tests.py, usuarios/views.py): usa grep o lee solo el rango necesario.
- No leas frontend/node_modules, dist ni la carpeta media/.
