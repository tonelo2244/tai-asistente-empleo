// URL base del backend
const BASE_URL = 'http://127.0.0.1:8000/api'

// --- Tipos ---

export interface RespuestaLogin {
  token:    string
  rol:      string
  username: string
}

export interface RespuestaRegistro {
  message: string
  token:   string
}

export interface RespuestaYo {
  username: string
  email:    string
  rol:      string
}

export interface PerfilProfesional {
  username:        string
  nombre_completo: string
  telefono:        string
  ciudad:          string
  estudios:        string
  experiencia:     string
  habilidades:     string
}

export interface ResultadoAnalisis {
  id:                     number
  resumen:                string
  fortalezas:             string[]
  aspectos_mejora:        string[]
  recomendaciones:        string[]
  puntuacion_completitud: number
  fecha_creacion:         string
}

export interface Curriculum {
  id:              number
  nombre_archivo:  string
  texto_extraido:  string
  resumen:         string
  puntuacion:      number
  fortalezas:      string[]
  debilidades:     string[]
  recomendaciones: string[]
  fecha_subida:    string
}

export interface DatosOferta {
  titulo_puesto:         string
  empresa:                string
  ubicacion:              string
  descripcion:            string
  requisitos:             string
  habilidades:            string
  estudios_requeridos:    string
  experiencia_requerida:  string
}

export interface Oferta extends DatosOferta {
  id:                            number
  habilidades_coincidentes:      string[]
  habilidades_faltantes:         string[]
  palabras_clave_coincidentes:   string[]
  experiencia_compatible:        boolean
  estudios_compatibles:          boolean
  porcentaje_match:              number
  clasificacion:                 string
  recomendaciones:               string[]
  fecha_creacion:                string
}

export type ModalidadBusqueda = 'cualquiera' | 'presencial' | 'hibrido' | 'remoto'

export interface DatosBusquedaEmpleo {
  puesto_objetivo: string
  ubicacion:       string
  modalidad:       ModalidadBusqueda
}

export interface ResultadoBusquedaEmpleo {
  puesto_sugerido:          string
  nivel_sugerido:           string
  tecnologias_prioritarias: string[]
  consulta:                 string
  ubicacion:                string
  modalidad:                ModalidadBusqueda
  linkedin_url:             string
}

export interface DatosLinkedIn {
  titular_actual: string
  extracto:       string
  experiencia:    string
  estudios:       string
  habilidades:    string
}

export interface OptimizacionLinkedIn extends DatosLinkedIn {
  id:                  number
  puntuacion:          number
  clasificacion:       string
  titular_optimizado:  string
  fortalezas:          string[]
  debilidades:         string[]
  plan_mejora:         string[]
  fecha_creacion:      string
}

export interface PreguntaEntrevista {
  orden:    number
  tipo:     string
  pregunta: string
}

export interface RespuestaEntrevista extends PreguntaEntrevista {
  respuesta: string
}

export interface SimulacionEntrevista {
  id:              number
  puntuacion:      number
  clasificacion:   string
  fortalezas:      string[]
  aspectos_mejora: string[]
  recomendaciones: string[]
  preguntas:       RespuestaEntrevista[]
  fecha_creacion:  string
}

export type EstadoCandidatura =
  | 'pendiente'
  | 'enviada'
  | 'en_proceso'
  | 'entrevista'
  | 'oferta_recibida'
  | 'rechazada'
  | 'sin_respuesta'

export interface DatosCandidatura {
  empresa:           string
  puesto:            string
  url_oferta:        string
  ubicacion:         string
  notas:             string
  estado:            EstadoCandidatura
  fecha_envio:       string | null
  fecha_seguimiento: string | null
}

export interface Candidatura extends DatosCandidatura {
  id:                  number
  oferta:              number | null
  curriculum:          number | null
  fecha_creacion:      string
  fecha_actualizacion: string
}

// --- Autenticación ---

// Los errores de DRF llegan como { campo: ["mensaje"] } o { non_field_errors: ["mensaje"] }.
// Devolvemos el primer mensaje disponible, sin asumir en qué campo vendrá el error.
function extraerPrimerError(errorData: unknown, fallback: string): string {
  if (!errorData || typeof errorData !== 'object') return fallback

  for (const valor of Object.values(errorData as Record<string, unknown>)) {
    if (Array.isArray(valor) && typeof valor[0] === 'string') return valor[0]
  }

  return fallback
}

export async function loginUsuario(username: string, password: string): Promise<RespuestaLogin> {
  const respuesta = await fetch(`${BASE_URL}/usuarios/login/`, {
    method:  'POST',
    headers: { 'Content-Type': 'application/json' },
    body:    JSON.stringify({ username, password })
  })
  if (!respuesta.ok) {
    const error = await respuesta.json()
    throw new Error(extraerPrimerError(error, 'Error al iniciar sesión'))
  }
  return respuesta.json()
}

export async function registrarUsuario(
  username: string,
  email:    string,
  password: string,
  rol:      string
): Promise<RespuestaRegistro> {
  const respuesta = await fetch(`${BASE_URL}/usuarios/registro/`, {
    method:  'POST',
    headers: { 'Content-Type': 'application/json' },
    body:    JSON.stringify({ username, email, password, rol })
  })
  if (!respuesta.ok) {
    const error = await respuesta.json()
    throw new Error(extraerPrimerError(error, 'Error al registrarse'))
  }
  return respuesta.json()
}

export async function obtenerUsuarioAutenticado(token: string): Promise<RespuestaYo> {
  const respuesta = await fetch(`${BASE_URL}/usuarios/yo/`, {
    headers: { 'Authorization': `Token ${token}` }
  })
  if (!respuesta.ok) throw new Error('Token inválido o expirado')
  return respuesta.json()
}

export async function ping(): Promise<{ message: string }> {
  const respuesta = await fetch(`${BASE_URL}/ping/`)
  return respuesta.json()
}

// --- Perfil profesional ---

export async function obtenerPerfilProfesional(token: string): Promise<PerfilProfesional> {
  const respuesta = await fetch(`${BASE_URL}/usuarios/perfil-profesional/`, {
    headers: { 'Authorization': `Token ${token}` }
  })
  if (!respuesta.ok) throw new Error('Error al obtener el perfil profesional')
  return respuesta.json()
}

export async function actualizarPerfilProfesional(
  token: string,
  datos: Partial<PerfilProfesional>
): Promise<PerfilProfesional> {
  const respuesta = await fetch(`${BASE_URL}/usuarios/perfil-profesional/`, {
    method:  'PUT',
    headers: {
      'Content-Type':  'application/json',
      'Authorization': `Token ${token}`
    },
    body: JSON.stringify(datos)
  })
  if (!respuesta.ok) {
    const error = await respuesta.json()
    throw new Error(extraerPrimerError(error, 'Error al guardar el perfil profesional'))
  }
  return respuesta.json()
}

// --- Análisis persistente (Fase 5) ---

// POST — genera un análisis nuevo y lo guarda
export async function generarAnalisisPerfil(token: string): Promise<ResultadoAnalisis> {
  const respuesta = await fetch(`${BASE_URL}/usuarios/analisis/generar/`, {
    method:  'POST',
    headers: { 'Authorization': `Token ${token}` }
  })
  if (!respuesta.ok) throw new Error('Error al generar el análisis')
  return respuesta.json()
}

// GET — devuelve el análisis más reciente
export async function obtenerUltimoAnalisis(token: string): Promise<ResultadoAnalisis> {
  const respuesta = await fetch(`${BASE_URL}/usuarios/analisis/ultimo/`, {
    headers: { 'Authorization': `Token ${token}` }
  })
  if (!respuesta.ok) throw new Error('Sin análisis previo')
  return respuesta.json()
}

// GET — devuelve todos los análisis del usuario
export async function obtenerHistorialAnalisis(token: string): Promise<ResultadoAnalisis[]> {
  const respuesta = await fetch(`${BASE_URL}/usuarios/analisis/historial/`, {
    headers: { 'Authorization': `Token ${token}` }
  })
  if (!respuesta.ok) throw new Error('Error al obtener el historial')
  return respuesta.json()
}

// --- Análisis de CV (Fase 6) ---

// POST — sube un PDF, extrae su texto y genera el análisis
export async function subirCV(token: string, archivo: File): Promise<Curriculum> {
  const formData = new FormData()
  formData.append('archivo', archivo)

  const respuesta = await fetch(`${BASE_URL}/usuarios/cv/subir/`, {
    method:  'POST',
    // Sin Content-Type manual: el navegador añade el boundary multipart correcto.
    headers: { 'Authorization': `Token ${token}` },
    body:    formData
  })
  if (!respuesta.ok) {
    const error = await respuesta.json()
    throw new Error(extraerPrimerError(error, 'Error al subir el CV'))
  }
  return respuesta.json()
}

// GET — devuelve el CV analizado más reciente
export async function obtenerUltimoCV(token: string): Promise<Curriculum> {
  const respuesta = await fetch(`${BASE_URL}/usuarios/cv/ultimo/`, {
    headers: { 'Authorization': `Token ${token}` }
  })
  if (!respuesta.ok) throw new Error('Sin CV previo')
  return respuesta.json()
}

// GET — devuelve todos los CV analizados del usuario
export async function obtenerHistorialCV(token: string): Promise<Curriculum[]> {
  const respuesta = await fetch(`${BASE_URL}/usuarios/cv/historial/`, {
    headers: { 'Authorization': `Token ${token}` }
  })
  if (!respuesta.ok) throw new Error('Error al obtener el historial de CV')
  return respuesta.json()
}

// --- Comparación con ofertas de empleo (Fase 7) ---

// POST — guarda la oferta y devuelve la comparación con el perfil y el CV del usuario
export async function crearOferta(token: string, datos: DatosOferta): Promise<Oferta> {
  const respuesta = await fetch(`${BASE_URL}/usuarios/ofertas/crear/`, {
    method:  'POST',
    headers: {
      'Content-Type':  'application/json',
      'Authorization': `Token ${token}`
    },
    body: JSON.stringify(datos)
  })
  if (!respuesta.ok) {
    const error = await respuesta.json()
    throw new Error(extraerPrimerError(error, 'Error al comparar la oferta'))
  }
  return respuesta.json()
}

// GET — devuelve todas las ofertas comparadas del usuario
export async function obtenerHistorialOfertas(token: string): Promise<Oferta[]> {
  const respuesta = await fetch(`${BASE_URL}/usuarios/ofertas/historial/`, {
    headers: { 'Authorization': `Token ${token}` }
  })
  if (!respuesta.ok) throw new Error('Error al obtener el historial de ofertas')
  return respuesta.json()
}

// POST — genera una búsqueda optimizada de LinkedIn Jobs a partir del perfil y el CV del usuario
export async function generarBusquedaEmpleo(
  token: string,
  datos: Partial<DatosBusquedaEmpleo>
): Promise<ResultadoBusquedaEmpleo> {
  const respuesta = await fetch(`${BASE_URL}/usuarios/ofertas/generar-busqueda/`, {
    method:  'POST',
    headers: {
      'Content-Type':  'application/json',
      'Authorization': `Token ${token}`
    },
    body: JSON.stringify(datos)
  })
  if (!respuesta.ok) {
    const error = await respuesta.json()
    throw new Error(extraerPrimerError(error, 'Error al generar la búsqueda de empleo'))
  }
  return respuesta.json()
}

// --- Optimización de LinkedIn (Fase 8) ---

// POST — analiza el perfil de LinkedIn y devuelve la optimización
export async function crearOptimizacionLinkedIn(
  token: string,
  datos: DatosLinkedIn
): Promise<OptimizacionLinkedIn> {
  const respuesta = await fetch(`${BASE_URL}/usuarios/linkedin/crear/`, {
    method:  'POST',
    headers: {
      'Content-Type':  'application/json',
      'Authorization': `Token ${token}`
    },
    body: JSON.stringify(datos)
  })
  if (!respuesta.ok) {
    const error = await respuesta.json()
    throw new Error(extraerPrimerError(error, 'Error al optimizar el perfil de LinkedIn'))
  }
  return respuesta.json()
}

// GET — devuelve todas las optimizaciones de LinkedIn del usuario
export async function obtenerHistorialLinkedIn(token: string): Promise<OptimizacionLinkedIn[]> {
  const respuesta = await fetch(`${BASE_URL}/usuarios/linkedin/historial/`, {
    headers: { 'Authorization': `Token ${token}` }
  })
  if (!respuesta.ok) throw new Error('Error al obtener el historial de LinkedIn')
  return respuesta.json()
}

// --- Simulador de entrevistas (Fase 9) ---

// POST — genera las preguntas de una nueva simulación (sin persistir todavía)
export async function iniciarEntrevista(token: string): Promise<{ preguntas: PreguntaEntrevista[] }> {
  const respuesta = await fetch(`${BASE_URL}/usuarios/entrevista/iniciar/`, {
    method:  'POST',
    headers: { 'Authorization': `Token ${token}` }
  })
  if (!respuesta.ok) throw new Error('Error al iniciar la simulación de entrevista')
  return respuesta.json()
}

// POST — envía todas las respuestas, genera el feedback y persiste la simulación
export async function finalizarEntrevista(
  token: string,
  respuestas: RespuestaEntrevista[]
): Promise<SimulacionEntrevista> {
  const respuesta = await fetch(`${BASE_URL}/usuarios/entrevista/finalizar/`, {
    method:  'POST',
    headers: {
      'Content-Type':  'application/json',
      'Authorization': `Token ${token}`
    },
    body: JSON.stringify({ respuestas })
  })
  if (!respuesta.ok) {
    const error = await respuesta.json()
    throw new Error(extraerPrimerError(error, 'Error al finalizar la entrevista'))
  }
  return respuesta.json()
}

// GET — devuelve todas las simulaciones de entrevista del usuario
export async function obtenerHistorialEntrevistas(token: string): Promise<SimulacionEntrevista[]> {
  const respuesta = await fetch(`${BASE_URL}/usuarios/entrevista/historial/`, {
    headers: { 'Authorization': `Token ${token}` }
  })
  if (!respuesta.ok) throw new Error('Error al obtener el historial de entrevistas')
  return respuesta.json()
}

// --- Tracker de candidaturas ---

// GET — devuelve todas las candidaturas del usuario
export async function obtenerCandidaturas(token: string): Promise<Candidatura[]> {
  const respuesta = await fetch(`${BASE_URL}/candidaturas/`, {
    headers: { 'Authorization': `Token ${token}` }
  })
  if (!respuesta.ok) throw new Error('Error al obtener las candidaturas')
  return respuesta.json()
}

// POST — crea una candidatura
export async function crearCandidatura(token: string, datos: DatosCandidatura): Promise<Candidatura> {
  const respuesta = await fetch(`${BASE_URL}/candidaturas/`, {
    method:  'POST',
    headers: {
      'Content-Type':  'application/json',
      'Authorization': `Token ${token}`
    },
    body: JSON.stringify(datos)
  })
  if (!respuesta.ok) {
    const error = await respuesta.json()
    throw new Error(extraerPrimerError(error, 'Error al crear la candidatura'))
  }
  return respuesta.json()
}

// PATCH — modifica solo los campos indicados (sirve para editar y para cambiar el estado)
export async function actualizarCandidatura(
  token: string,
  id: number,
  datos: Partial<DatosCandidatura>
): Promise<Candidatura> {
  const respuesta = await fetch(`${BASE_URL}/candidaturas/${id}/`, {
    method:  'PATCH',
    headers: {
      'Content-Type':  'application/json',
      'Authorization': `Token ${token}`
    },
    body: JSON.stringify(datos)
  })
  if (!respuesta.ok) {
    const error = await respuesta.json()
    throw new Error(extraerPrimerError(error, 'Error al actualizar la candidatura'))
  }
  return respuesta.json()
}

// DELETE — borra una candidatura (el backend responde 204 sin cuerpo)
export async function eliminarCandidatura(token: string, id: number): Promise<void> {
  const respuesta = await fetch(`${BASE_URL}/candidaturas/${id}/`, {
    method:  'DELETE',
    headers: { 'Authorization': `Token ${token}` }
  })
  if (!respuesta.ok) throw new Error('Error al borrar la candidatura')
}
