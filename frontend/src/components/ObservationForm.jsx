import { useState } from 'react'

const choices = [
  ['none', 'Tidak ada reaksi'],
  ['symptom', 'Ada gejala'],
  ['unsure', 'Belum bisa memastikan'],
  ['danger', 'Ada tanda bahaya'],
]

export default function ObservationForm({ food, onSave, pending, error }) {
  const [choice, setChoice] = useState('')
  const [severity, setSeverity] = useState('')
  const [category, setCategory] = useState('')
  const danger = choice === 'danger' || severity === 'berat' || category === 'gangguan_pernapasan'
  const detail = choice === 'symptom' || choice === 'danger'

  function submit(event) {
    event.preventDefault()
    const fields = new FormData(event.currentTarget)
    const minutes = fields.get('minutes')
    const label = choices.find(([key]) => key === choice)[1]
    onSave({
      observed_response: choice === 'symptom' ? fields.get('symptom').trim() : label,
      symptom_category: { danger: 'tanda_bahaya', unsure: 'belum_pasti' }[choice] || category || null,
      caregiver_notes: fields.get('notes').trim() || null,
      onset_minutes: minutes ? Number(minutes) : null,
      severity: severity || null,
      action_taken: fields.get('action')?.trim() || null,
    })
  }

  return (
    <form className="lb-response-form" onSubmit={submit}>
      <fieldset className="lb-observation-options" disabled={pending}>
        <legend>Apa yang diamati setelah anak makan {food}?</legend>
        {choices.map(([key, label]) => (
          <label key={key}>
            <input type="radio" name="observation" value={key} required checked={choice === key}
              onChange={() => { setChoice(key); setSeverity(''); setCategory('') }} />
            {label}
          </label>
        ))}
      </fieldset>
      <p className={danger ? 'lb-observation-help lb-urgent' : 'lb-observation-help'}
        role={danger ? 'alert' : undefined}>
        Jika anak sekarang sulit bernapas, lidah atau tenggorokan membengkak, atau tidak merespons,
        segera hubungi layanan darurat atau pergi ke IGD. Jangan menunggu pengisian formulir.
      </p>
      {choice === 'symptom' && (
        <>
          <label className="lb-form-group">Gejala yang terlihat
            <input name="symptom" placeholder="Misalnya, muncul ruam di pipi" required pattern=".*\S.*" maxLength={150} />
          </label>
          <div className="lb-form-two-columns">
            <label className="lb-form-group">Kategori gejala
              <select value={category} required onChange={e => setCategory(e.target.value)}>
                <option value="">Pilih kategori</option>
                <option value="perubahan_kulit">Kulit</option>
                <option value="perubahan_pencernaan">Pencernaan</option>
                <option value="gangguan_pernapasan">Kesulitan bernapas</option>
                <option value="perubahan_perilaku">Perilaku</option>
                <option value="lainnya">Lainnya</option>
              </select>
            </label>
            <label className="lb-form-group">Keparahan
              <select value={severity} onChange={e => setSeverity(e.target.value)}>
                <option value="">Belum tahu</option>
                <option value="ringan">Ringan</option>
                <option value="sedang">Sedang</option>
                <option value="berat">Berat</option>
              </select>
            </label>
          </div>
        </>
      )}
      {detail && (
        <div className="lb-form-two-columns">
          <label className="lb-form-group">Menit setelah makan
            <input type="number" name="minutes" min="0" placeholder="Opsional" />
          </label>
          <label className="lb-form-group">Tindakan pengasuh
            <input name="action" placeholder="Opsional" maxLength={200} />
          </label>
        </div>
      )}
      <label className="lb-form-group">Catatan tambahan (opsional)
        <textarea name="notes" rows={2} placeholder="Ceritakan apa yang diamati" />
      </label>
      <button className="lb-button lb-button-primary" disabled={pending || !choice}>
        {pending ? 'Menyimpan…' : 'Simpan respons'}
      </button>
      {error && <div role="alert" className="lb-inline-error">{error}</div>}
    </form>
  )
}
