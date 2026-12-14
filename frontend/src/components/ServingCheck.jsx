import { ArrowRight, X, ClipboardCheck, ShieldCheck } from "lucide-react"
import { useRef, useState } from 'react'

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

  return <details className="lb-precautions" open={list.length > 0}>
    <summary><ShieldCheck size={17}/>Pemicu dan arahan dokter {list.length > 0 && ' · ' + list.length}</summary>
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
    <strong>Tambah catatan pembatasan</strong>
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
    {error && <p role="alert">{error}</p>}
  </details>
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
  const dialog = useRef(null)
  const [step, setStep] = useState(0)
  const titles = ['Bahan dan kesiapan', 'Riwayat alergi', 'Cara penyajian', 'Hasil pemeriksaan']
  function go(next) {
    setStep(next)
    dialog.current.scrollTop = 0
    dialog.current.focus()
  }
  const [mixture, setMixture] = useState('')
  const { food_id: id, food_name: name } = item
  async function check(event) {
    event.preventDefault()
    if (step < 2) return go(step + 1)
    const values = new FormData(event.currentTarget)
    const answers = {}
    for (const key of [...Object.keys(questions), 'allergy_clear']) {
      const value = values.get(key)
      if (value && value !== 'unknown') answers[key] = value === 'yes'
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
      go(3)
    }
  }
  const passed = result?.recommendation_eligibility === 'PASS'
  function question(key) {
    return <fieldset className="lb-choice" key={key}>
      <legend>{questions[key]}</legend>
      {['Ya', 'Tidak', 'Belum tahu'].map((choice, index) =>
        <label key={choice}><input type="radio" name={key} value={['yes', 'no', 'unknown'][index]}
          required={step === (['first_exposure','ready'].includes(key) ? 0 : 2)} />{choice}</label>)}
    </fieldset>
  }
  return <>
    <button type="button" className="lb-button lb-button-primary lb-button-full"
      aria-label={(result ? 'Lihat hasil ' : 'Periksa sajian ') + name}
      onClick={() => dialog.current.showModal()}>
      <ClipboardCheck size={16}/>{result ? 'Lihat hasil' : 'Periksa sajian'}<ArrowRight size={15}/>
    </button>
    {result && <p className={passed ? 'lb-success' : 'lb-caution'} role="status">
      {passed ? result.message : labels[result.recommendation_eligibility] || 'Belum dinilai'}
    </p>}
    <dialog className="lb-serving" ref={dialog} aria-label={'Pemeriksaan ' + name}
      onCancel={event => { if (pending) event.preventDefault() }}>
      <div className="lb-wizard-head">
        <div><span className="lb-eyebrow">{data.baby_name} · {name}</span>
          <h2>{titles[step]}</h2></div>
        <button aria-label="Tutup pemeriksaan" type="button" disabled={pending} onClick={() => dialog.current.close()}><X size={19}/></button>
      </div>
      <form onSubmit={check} onChange={() => setResult(null)} hidden={step === 3}>
        <p>Langkah {Math.min(step + 1,3)} dari 3 · Pilih “Belum tahu” jika ragu.</p>
        <progress aria-label="Langkah pemeriksaan" max="3" value={step+1}/>
        <fieldset className="lb-page-check" disabled={pending}>
        <div hidden={step !== 0}>
        {question('first_exposure')}
        {question('ready')}
        <label className="lb-form-group">Komposisi
          <select required={step === 0} value={mixture} onChange={event => setMixture(event.target.value)}>
            <option value="">Pilih komposisi</option><option value="unknown">Belum tahu</option>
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
        </div>
        <div hidden={step !== 1}>
        <p>Bila anak punya alergi, eksim atau riwayat alergi dalam keluarga, konsultasikan dahulu dengan dokter.</p>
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
        <fieldset className="lb-choice">
          <legend>Setelah memeriksa bahan dan kemungkinan kontak dengan pemicu, apakah masih ada kekhawatiran alergi yang belum ditinjau untuk {name}?</legend>
          <label><input type="radio" name="allergy_clear" value="no" required={step === 1}/>Ada</label>
          <label><input type="radio" name="allergy_clear" value="yes"/>Tidak ada</label>
          <label><input type="radio" name="allergy_clear" value="unknown"/>Belum tahu</label>
        </fieldset>
        </div>
        <div hidden={step !== 2}>
          {['texture','choking','prepared','hygiene','supervised'].map(question)}
        </div>
        </fieldset>
        <div className="lb-wizard-nav">
          {step > 0 && <button disabled={pending} type="button" className="lb-button lb-button-outline" onClick={() => go(step-1)}>Kembali</button>}
          <button disabled={pending} className="lb-button lb-button-primary">{pending ? 'Memeriksa…' : step < 2 ? 'Lanjut' : 'Lihat hasil'} <ArrowRight size={16}/></button>
        </div>
      </form>
    {step === 3 && result && <div className={`lb-notice ${passed ? '' : 'hold'}`} role="status">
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
      {step === 3 && <div className="lb-wizard-nav">
        <button className="lb-button lb-button-outline" onClick={() => { setResult(null); go(0) }}>Ubah jawaban</button>
        <button className="lb-button lb-button-primary" onClick={() => dialog.current.close()}>Selesai</button>
      </div>}
    </dialog>
  </>
}
