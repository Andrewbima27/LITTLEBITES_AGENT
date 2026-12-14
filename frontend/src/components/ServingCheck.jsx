import { useState } from 'react'

const send = payload => ({
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify(payload),
})

export function Precautions({ data, foods, request, onChanged }) {
  const [kind, setKind] = useState('')
  const [target, setTarget] = useState('')
  const [pending, setPending] = useState(false)
  const [error, setError] = useState('')
  const list = data.precautions
  const triggers = data.triggers
  const path = `/baby-profiles/${data.baby_id}/precautions`

  async function save(event, foodId) {
    event.preventDefault()
    if (foodId && !window.confirm('Hapus catatan yang keliru atau sudah dicabut dokter? Riwayat respons tetap tersimpan. Penghapusan tidak berarti bahan boleh dicoba ulang.')) return
    setPending(true)
    setError('')
    try {
      if (foodId) {
        await request(`${path}/${foodId}`, { method: 'DELETE' })
      } else {
        const trigger = new FormData(event.currentTarget).get('trigger')
        await request(path, send({ food_id: Number(target), kind, trigger_id: trigger ? Number(trigger) : null }))
      }
      onChanged()
    } catch (err) {
      setError(err.status === 422 ? 'Periksa bahan yang dipilih dan catatan pemicunya.' : err.message)
    } finally {
      setPending(false)
    }
  }

  return <section className="lb-precautions">
    <h2>Pemicu dan arahan dokter</h2>
    <p>Catatan untuk {data.baby_name} berasal dari pengasuh. Aplikasi belum memverifikasi diagnosis atau hubungan antaralergen.</p>
    {list.map(row => (
      <div className="lb-notice hold" key={row.food_id}>
        <div>
          <strong>{row.food_name} · {row.decision === 'BLOCK' ? 'Dibatasi' : 'Perlu ditinjau'}</strong>
          {row.trigger_name && <p>Arahan terkait {row.trigger_name}.</p>}
          <p>{row.message}</p>
          <button className="lb-text-button" disabled={pending} onClick={event => save(event, row.food_id)}>Koreksi catatan</button>
        </div>
      </div>
    ))}
    <details>
      <summary>Tambah catatan pembatasan</summary>
      <form onSubmit={event => save(event)} className="lb-form-group">
        <label>Bahan yang perlu dibatasi
          <select required value={target} onChange={event => setTarget(event.target.value)}>
            <option value="">Pilih bahan</option>
            {foods.filter(food => !list.some(row => row.food_id === food.food_id)).map(food =>
              <option key={food.food_id} value={food.food_id}>{food.name}</option>)}
          </select>
        </label>
        <label>Dasar catatan
          <select required value={kind} onChange={event => setKind(event.target.value)}>
            <option value="">Pilih alasan</option>
            <option value="suspected">Pengasuh menduga ada reaksi</option>
            <option value="doctor_review">Dokter meminta peninjauan bahan atau bentuk tertentu</option>
            <option value="doctor_avoid_all_forms">Dokter mendiagnosis alergi dan melarang semua bentuk bahan ini</option>
          </select>
        </label>
        {kind === 'doctor_review' && <label>Bila dokter mengaitkannya dengan pemicu lain
          <select name="trigger" key={target}>
            <option value="">Tidak disebutkan</option>
            {triggers.filter(row => row.food_id !== Number(target)).map(row =>
              <option key={row.food_id} value={row.food_id}>{row.food_name}</option>)}
          </select>
        </label>}
        <button disabled={pending} className="lb-button lb-button-primary">Simpan pembatasan</button>
      </form>
    </details>
    {error && <p role="alert">{error}</p>}
  </section>
}

const questions = {
  first_exposure: 'Anak belum pernah mengonsumsi bahan ini.',
  ready: 'Anak bisa duduk dengan bantuan, mengontrol kepala dan leher, membuka mulut dan menelan makanan.',
  texture: 'Tekstur sesuai kemampuan anak, misalnya dilumatkan untuk awal MPASI.',
  choking: 'Tidak ada bagian keras, bulat, lengket, biji, tulang atau duri yang berisiko tersedak.',
  prepared: 'Bahan diolah dengan tepat. Semua yang perlu dimasak sudah matang sempurna.',
  hygiene: 'Tangan, bahan, air dan peralatan bersih.',
  supervised: 'Anak duduk tegak dan diawasi sepanjang makan.',
}
const labels = { REVIEW: 'Perlu ditinjau', MODIFY: 'Perbaiki penyajian', BLOCK: 'Pemberian ditahan' }

export default function ServingCheck({ data, item, request, onChanged, foods, result, setResult }) {
  const [pending, setPending] = useState(false)
  const [mixture, setMixture] = useState('')
  const { food_id: id, food_name: name } = item
  async function check(event) {
    event.preventDefault()
    const values = new FormData(event.currentTarget)
    const answers = {}
    for (const key of [...Object.keys(questions), 'allergy_clear']) {
      const value = values.get(key)
      if (value) answers[key] = value === 'yes'
    }
    const ingredients = mixture === 'single' ? [id] : mixture === 'mixed' && values.has('additional')
      ? [id, ...values.getAll('additional').map(Number)] : null
    setPending(true)
    setResult(null)
    try {
      const response = await request('/recommendations/assess', send({
        baby_id: data.baby_id, food_id: id, ingredient_ids: ingredients, ...answers,
        trigger_checks: data.triggers.map(row => ({
          trigger_id: row.food_id, assessment: values.get(`trigger-${row.food_id}`),
        })),
      }))
      if (response.baby_id !== data.baby_id || response.food_id !== id) throw new Error()
      if (response.emergency_alert) onChanged()
      setResult(response)
    } catch {
      setResult({ message: 'Pemeriksaan gagal. Coba lagi sebelum mempertimbangkan sajian ini.' })
    } finally {
      setPending(false)
    }
  }
  const passed = result?.recommendation_eligibility === 'PASS'
  return <details className="lb-serving">
    <summary>Periksa sajian {name}</summary>
    <form onSubmit={check} onChange={() => setResult(null)}>
      <fieldset disabled={pending}>
        <legend>Jawab untuk satu kali penyajian</legend>
        <label className="lb-form-group">Komposisi
          <select value={mixture} onChange={event => setMixture(event.target.value)}>
            <option value="">Belum tahu</option>
            <option value="single">Hanya {name}, tanpa tambahan pangan lain</option>
            <option value="mixed">Ada bahan tambahan</option>
          </select>
        </label>
        {mixture === 'mixed' && <>
          <p>Tandai bahan lain untuk memeriksa pembatasan. Campuran tetap perlu ditinjau.</p>
          <div className="lb-ingredients">
            {foods.filter(food => food.food_id !== id).map(food =>
              <label key={food.food_id}><input type="checkbox" name="additional" value={food.food_id} />{food.name}</label>)}
          </div>
        </>}
        <p>Bila anak punya alergi, eksim atau riwayat alergi dalam keluarga, konsultasikan dahulu dengan dokter. Jika ragu, biarkan jawaban kosong.</p>
        {data.triggers.map(row => (
          <label className="lb-form-group" key={row.food_id}>
            Apakah sajian {name} berkaitan dengan catatan {row.food_name}?
            <select name={`trigger-${row.food_id}`}>
              <option value="uncertain">Mungkin berkaitan atau belum tahu</option>
              {!row.needs_guidance && <option value="distinct">Bahan berbeda tanpa kaitan yang diketahui</option>}
              <option value="clinician_guidance">Dokter telah menilai dan mengizinkan sajian ini</option>
            </select>
          </label>
        ))}
        <label><input type="checkbox" name="allergy_clear" value="yes" />
          Saya telah memeriksa komposisi dan kemungkinan kontak dengan pemicu. Tidak ada kekhawatiran alergi yang belum ditinjau untuk {name}.</label>
        {Object.entries(questions).map(([key, text]) => (
          <label key={key} className="lb-yes-no">{text}
            <select aria-label={text} name={key}>
              <option value="">Belum tahu</option>
              <option value="yes">Ya</option>
              <option value="no">Tidak</option>
            </select>
          </label>
        ))}
        <button className="lb-button lb-button-primary">Periksa sekarang</button>
      </fieldset>
    </form>
    {result && <div className={`lb-notice ${passed ? '' : 'hold'}`} role="status">
      <div>
        <strong>{passed ? result.message : labels[result.recommendation_eligibility] || 'Belum dinilai'}</strong>
        <p>{passed ? result.reason : result.message}</p>
        {result.checks?.length > 0 && <details className="lb-steps">
          <summary>Bagaimana hasil ini ditentukan?</summary>
          <ol>{result.checks.map((label, index) => (
            <li key={label}>{label} · {index === result.checks.length - 1 && !passed
              ? 'Pemeriksaan berhenti di sini' : 'Lanjut'}</li>
          ))}</ol>
          <p>{passed ? 'Semua tahap yang tersedia dilalui.' : 'Tahap berikutnya belum dinilai.'} Jawaban pengasuh belum diverifikasi secara klinis.</p>
          {Object.entries(result.sources || {}).map(([label, url]) =>
            <a key={url} href={url} target="_blank" rel="noreferrer">{label}</a>)}
        </details>}
        {result.source && <a href={result.source} rel="noreferrer" target="_blank">Rujukan CDC</a>}
        {passed && result.nutrition_references?.length > 0 && <p>Di antara catatan tanpa reaksi, komposisi gizi paling mirip dengan {result.nutrition_references[0].food_name}. Kemiripan ini tidak memprediksi alergi.</p>}
      </div>
    </div>}
  </details>
}
