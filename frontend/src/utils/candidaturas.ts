import type { Candidatura, EstadoCandidatura } from '../services/api'

// Orden en el que se muestran los estados en los desplegables
export const ESTADOS: EstadoCandidatura[] = [
  'pendiente',
  'enviada',
  'en_proceso',
  'entrevista',
  'oferta_recibida',
  'rechazada',
  'sin_respuesta',
]

export const ETIQUETAS_ESTADO: Record<EstadoCandidatura, string> = {
  pendiente:       'Pendiente',
  enviada:         'Enviada',
  en_proceso:      'En proceso',
  entrevista:      'Entrevista',
  oferta_recibida: 'Oferta recibida',
  rechazada:       'Rechazada',
  sin_respuesta:   'Sin respuesta',
}

// Estados en los que tiene sentido hacer seguimiento: aún se espera respuesta
const ESTADOS_CON_SEGUIMIENTO: EstadoCandidatura[] = ['enviada', 'en_proceso']

// Fecha de hoy en hora LOCAL con formato YYYY-MM-DD.
// No se usa toISOString() porque devuelve la fecha en UTC y, según la hora,
// podría dar el día anterior o el siguiente.
export function fechaHoy(): string {
  const ahora = new Date()
  const anio = ahora.getFullYear()
  const mes = String(ahora.getMonth() + 1).padStart(2, '0')
  const dia = String(ahora.getDate()).padStart(2, '0')
  return `${anio}-${mes}-${dia}`
}

// Seguimiento vencido: la fecha de seguimiento es hoy o anterior y la
// candidatura sigue esperando respuesta (enviada o en proceso).
// Las fechas YYYY-MM-DD se pueden comparar directamente como texto.
export function seguimientoVencido(
  candidatura: Pick<Candidatura, 'estado' | 'fecha_seguimiento'>,
  hoy: string = fechaHoy()
): boolean {
  if (!candidatura.fecha_seguimiento) return false
  if (!ESTADOS_CON_SEGUIMIENTO.includes(candidatura.estado)) return false
  return candidatura.fecha_seguimiento <= hoy
}

// De YYYY-MM-DD a DD/MM/AAAA partiendo el texto (sin new Date, para que
// la zona horaria no desplace el día).
export function formatearFecha(fecha: string | null): string {
  if (!fecha) return ''
  const [anio, mes, dia] = fecha.split('-')
  return `${dia}/${mes}/${anio}`
}
