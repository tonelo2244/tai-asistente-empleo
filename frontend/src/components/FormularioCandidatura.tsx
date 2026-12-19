import { useState } from 'react'
import { Save } from 'lucide-react'
import type { DatosCandidatura, EstadoCandidatura } from '../services/api'
import { ESTADOS, ETIQUETAS_ESTADO } from '../utils/candidaturas'
import Alert from './Alert'
import Spinner from './Spinner'

interface FormularioCandidaturaProps {
  datosIniciales: DatosCandidatura
  guardando: boolean
  textoGuardar: string
  onGuardar: (datos: DatosCandidatura) => void
  onCancelar: () => void
}

// Formulario controlado para crear o editar una candidatura.
// Solo se inicializa con datosIniciales al montarse: para cargar otra
// candidatura, quien lo usa debe cambiarle la prop `key`.
function FormularioCandidatura({
  datosIniciales,
  guardando,
  textoGuardar,
  onGuardar,
  onCancelar,
}: FormularioCandidaturaProps) {
  const [form, setForm] = useState<DatosCandidatura>(datosIniciales)
  const [error, setError] = useState('')

  function handleChange(
    e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement>
  ) {
    const { name, value } = e.target
    setForm(prev => ({ ...prev, [name]: value }))
  }

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault()

    const empresa = form.empresa.trim()
    const puesto = form.puesto.trim()

    if (!empresa || !puesto) {
      setError('La empresa y el puesto son obligatorios.')
      return
    }

    // Los inputs de fecha dan '' cuando están vacíos; el backend espera null
    const fechaEnvio = form.fecha_envio || null
    const fechaSeguimiento = form.fecha_seguimiento || null

    // YYYY-MM-DD se puede comparar como texto. Fechas iguales son válidas.
    if (fechaEnvio && fechaSeguimiento && fechaSeguimiento < fechaEnvio) {
      setError('La fecha de seguimiento no puede ser anterior a la fecha de envío.')
      return
    }

    setError('')
    onGuardar({
      ...form,
      empresa,
      puesto,
      url_oferta: form.url_oferta.trim(),
      ubicacion: form.ubicacion.trim(),
      notas: form.notas.trim(),
      fecha_envio: fechaEnvio,
      fecha_seguimiento: fechaSeguimiento,
    })
  }

  return (
    <form onSubmit={handleSubmit} className="profile-form">
      <div className="form-field">
        <label htmlFor="empresa">Empresa *</label>
        <input
          id="empresa"
          type="text"
          name="empresa"
          maxLength={150}
          placeholder="Ej: Acme Software"
          value={form.empresa}
          onChange={handleChange}
          disabled={guardando}
        />
      </div>

      <div className="form-field">
        <label htmlFor="puesto">Puesto *</label>
        <input
          id="puesto"
          type="text"
          name="puesto"
          maxLength={150}
          placeholder="Ej: Desarrollador backend junior"
          value={form.puesto}
          onChange={handleChange}
          disabled={guardando}
        />
      </div>

      <div className="form-field">
        <label htmlFor="url_oferta">Enlace a la oferta</label>
        <input
          id="url_oferta"
          type="url"
          name="url_oferta"
          maxLength={500}
          placeholder="https://..."
          value={form.url_oferta}
          onChange={handleChange}
          disabled={guardando}
        />
      </div>

      <div className="form-field">
        <label htmlFor="ubicacion">Ubicación</label>
        <input
          id="ubicacion"
          type="text"
          name="ubicacion"
          maxLength={100}
          placeholder="Ej: Madrid / Remoto"
          value={form.ubicacion}
          onChange={handleChange}
          disabled={guardando}
        />
      </div>

      <div className="form-field">
        <label htmlFor="estado">Estado</label>
        <select
          id="estado"
          name="estado"
          value={form.estado}
          onChange={e => setForm(prev => ({ ...prev, estado: e.target.value as EstadoCandidatura }))}
          disabled={guardando}
        >
          {ESTADOS.map(estado => (
            <option key={estado} value={estado}>
              {ETIQUETAS_ESTADO[estado]}
            </option>
          ))}
        </select>
      </div>

      <div className="candidatura-fechas">
        <div className="form-field">
          <label htmlFor="fecha_envio">Fecha de envío</label>
          <input
            id="fecha_envio"
            type="date"
            name="fecha_envio"
            value={form.fecha_envio ?? ''}
            onChange={handleChange}
            disabled={guardando}
          />
        </div>

        <div className="form-field">
          <label htmlFor="fecha_seguimiento">Fecha de seguimiento</label>
          <input
            id="fecha_seguimiento"
            type="date"
            name="fecha_seguimiento"
            value={form.fecha_seguimiento ?? ''}
            onChange={handleChange}
            disabled={guardando}
          />
        </div>
      </div>

      <div className="form-field">
        <label htmlFor="notas">Notas</label>
        <textarea
          id="notas"
          name="notas"
          placeholder="Ej: Contacto de RRHH, requisitos clave, qué preguntar en la entrevista..."
          value={form.notas}
          onChange={handleChange}
          disabled={guardando}
        />
      </div>

      {error && <Alert type="error">{error}</Alert>}

      <div className="profile-actions">
        <button type="submit" disabled={guardando} className="btn-primary">
          {guardando ? <Spinner size={14} variant="light" /> : <Save size={16} />}
          {guardando ? 'Guardando...' : textoGuardar}
        </button>
        <button type="button" onClick={onCancelar} disabled={guardando} className="btn-secondary">
          Cancelar
        </button>
      </div>
    </form>
  )
}

export default FormularioCandidatura
