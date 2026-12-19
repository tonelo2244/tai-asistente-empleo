import { useState, useEffect } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import { ArrowLeft, Plus, Pencil, Trash2, ExternalLink, AlertTriangle } from 'lucide-react'
import { useAuth } from '../context/AuthContext'
import {
  obtenerCandidaturas,
  crearCandidatura,
  actualizarCandidatura,
  eliminarCandidatura,
} from '../services/api'
import type { Candidatura, DatosCandidatura, EstadoCandidatura } from '../services/api'
import {
  ESTADOS,
  ETIQUETAS_ESTADO,
  fechaHoy,
  seguimientoVencido,
  formatearFecha,
} from '../utils/candidaturas'
import FormularioCandidatura from '../components/FormularioCandidatura'
import Spinner from '../components/Spinner'
import Alert from '../components/Alert'

const DATOS_INICIALES: DatosCandidatura = {
  empresa: '',
  puesto: '',
  url_oferta: '',
  ubicacion: '',
  notas: '',
  estado: 'pendiente',
  fecha_envio: null,
  fecha_seguimiento: null,
}

function mensajeDeError(err: unknown): string {
  return err instanceof Error ? err.message : 'Ha ocurrido un error inesperado'
}

function CandidaturasPage() {
  const { token } = useAuth()
  const navigate = useNavigate()

  const [candidaturas, setCandidaturas] = useState<Candidatura[]>([])
  const [cargando, setCargando] = useState(true)
  const [error, setError] = useState('')
  const [exito, setExito] = useState('')
  const [filtroEstado, setFiltroEstado] = useState<EstadoCandidatura | 'todos'>('todos')

  // null = formulario cerrado, 'nueva' = creando, número = id de la candidatura que se edita
  const [formAbierto, setFormAbierto] = useState<'nueva' | number | null>(null)
  const [guardando, setGuardando] = useState(false)
  const [cambiandoId, setCambiandoId] = useState<number | null>(null)

  useEffect(() => {
    if (!token) {
      navigate('/login')
      return
    }

    obtenerCandidaturas(token)
      .then(setCandidaturas)
      .catch(err => setError(mensajeDeError(err)))
      .finally(() => setCargando(false))
  }, [token, navigate])

  function abrirFormulario(destino: 'nueva' | number) {
    setError('')
    setExito('')
    setFormAbierto(destino)
  }

  async function handleGuardar(datos: DatosCandidatura) {
    if (!token || formAbierto === null) return

    setGuardando(true)
    setError('')
    setExito('')

    try {
      if (formAbierto === 'nueva') {
        const nueva = await crearCandidatura(token, datos)
        setCandidaturas(prev => [nueva, ...prev])
        setExito('Candidatura creada.')
      } else {
        const editada = await actualizarCandidatura(token, formAbierto, datos)
        setCandidaturas(prev => prev.map(c => (c.id === editada.id ? editada : c)))
        setExito('Candidatura actualizada.')
      }
      setFormAbierto(null)
    } catch (err) {
      setError(mensajeDeError(err))
    } finally {
      setGuardando(false)
    }
  }

  async function handleCambiarEstado(candidatura: Candidatura, estado: EstadoCandidatura) {
    if (!token) return

    setCambiandoId(candidatura.id)
    setError('')
    setExito('')

    try {
      const actualizada = await actualizarCandidatura(token, candidatura.id, { estado })
      setCandidaturas(prev => prev.map(c => (c.id === actualizada.id ? actualizada : c)))
    } catch (err) {
      setError(mensajeDeError(err))
    } finally {
      setCambiandoId(null)
    }
  }

  async function handleBorrar(candidatura: Candidatura) {
    if (!token) return
    if (!window.confirm(`¿Borrar la candidatura de ${candidatura.empresa} (${candidatura.puesto})?`)) {
      return
    }

    setError('')
    setExito('')

    try {
      await eliminarCandidatura(token, candidatura.id)
      setCandidaturas(prev => prev.filter(c => c.id !== candidatura.id))
      if (formAbierto === candidatura.id) setFormAbierto(null)
      setExito('Candidatura borrada.')
    } catch (err) {
      setError(mensajeDeError(err))
    }
  }

  const hoy = fechaHoy()
  const visibles = candidaturas.filter(c => filtroEstado === 'todos' || c.estado === filtroEstado)
  const totalVencidas = candidaturas.filter(c => seguimientoVencido(c, hoy)).length
  const candidaturaEditada =
    typeof formAbierto === 'number' ? candidaturas.find(c => c.id === formAbierto) : undefined

  return (
    <div className="analysis-page">
      <div className="analysis-container">
        <Link to="/dashboard" className="back-link">
          <ArrowLeft size={16} /> Volver al dashboard
        </Link>

        <div className="analysis-header">
          <h1>Mis candidaturas</h1>
          <p className="text-muted">
            Anota a qué empleos te has presentado y no se te pasará ningún seguimiento
          </p>
        </div>

        {error && <Alert type="error">{error}</Alert>}
        {exito && <Alert type="success">{exito}</Alert>}

        {formAbierto !== null && (
          <FormularioCandidatura
            key={formAbierto === 'nueva' ? 'nueva' : formAbierto}
            datosIniciales={candidaturaEditada ?? DATOS_INICIALES}
            guardando={guardando}
            textoGuardar={formAbierto === 'nueva' ? 'Crear candidatura' : 'Guardar cambios'}
            onGuardar={handleGuardar}
            onCancelar={() => setFormAbierto(null)}
          />
        )}

        {cargando ? (
          <div className="loading-state">
            <Spinner size={28} variant="dark" />
            <p>Cargando tus candidaturas...</p>
          </div>
        ) : (
          <>
            <div className="analysis-actions">
              {formAbierto === null && (
                <button onClick={() => abrirFormulario('nueva')} className="btn-primary">
                  <Plus size={16} /> Nueva candidatura
                </button>
              )}

              <select
                aria-label="Filtrar por estado"
                value={filtroEstado}
                onChange={e => setFiltroEstado(e.target.value as EstadoCandidatura | 'todos')}
              >
                <option value="todos">Todos los estados</option>
                {ESTADOS.map(estado => (
                  <option key={estado} value={estado}>
                    {ETIQUETAS_ESTADO[estado]}
                  </option>
                ))}
              </select>
            </div>

            {totalVencidas > 0 && (
              <Alert type="error">
                {totalVencidas === 1
                  ? 'Tienes 1 candidatura con el seguimiento vencido.'
                  : `Tienes ${totalVencidas} candidaturas con el seguimiento vencido.`}
              </Alert>
            )}

            {visibles.length === 0 ? (
              <p className="no-content">
                {candidaturas.length === 0
                  ? 'Todavía no has añadido ninguna candidatura.'
                  : 'No hay candidaturas con ese estado.'}
              </p>
            ) : (
              <div className="history-list">
                {visibles.map(c => {
                  const vencida = seguimientoVencido(c, hoy)

                  return (
                    <div
                      key={c.id}
                      className={vencida ? 'history-item candidatura-vencida' : 'history-item'}
                    >
                      <div className="history-item-header">
                        <div className="history-item-id">
                          {c.empresa} — {c.puesto}
                        </div>
                        <select
                          aria-label={`Estado de la candidatura de ${c.empresa}`}
                          value={c.estado}
                          onChange={e => handleCambiarEstado(c, e.target.value as EstadoCandidatura)}
                          disabled={cambiandoId === c.id}
                        >
                          {ESTADOS.map(estado => (
                            <option key={estado} value={estado}>
                              {ETIQUETAS_ESTADO[estado]}
                            </option>
                          ))}
                        </select>
                      </div>

                      <div className="history-item-date">
                        {c.ubicacion && <>{c.ubicacion} · </>}
                        Envío: {formatearFecha(c.fecha_envio) || '—'} · Seguimiento:{' '}
                        {formatearFecha(c.fecha_seguimiento) || '—'}
                      </div>

                      {vencida && (
                        <p className="candidatura-aviso">
                          <AlertTriangle size={14} /> Seguimiento vencido
                        </p>
                      )}

                      {c.notas && <p className="history-item-summary">{c.notas}</p>}

                      <div className="candidatura-acciones">
                        {c.url_oferta && (
                          <a
                            href={c.url_oferta}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="btn-secondary"
                          >
                            <ExternalLink size={14} /> Ver oferta
                          </a>
                        )}
                        <button onClick={() => abrirFormulario(c.id)} className="btn-secondary">
                          <Pencil size={14} /> Editar
                        </button>
                        <button onClick={() => handleBorrar(c)} className="btn-secondary">
                          <Trash2 size={14} /> Borrar
                        </button>
                      </div>
                    </div>
                  )
                })}
              </div>
            )}
          </>
        )}
      </div>
    </div>
  )
}

export default CandidaturasPage
