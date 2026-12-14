import { useState } from 'react'
import { CircleAlert, Search, BookOpen } from 'lucide-react'
import ServingCheck, { Precautions } from './ServingCheck'
import './Discovery.css'

const historyLabels = {
  perlu_ditinjau: 'Perlu ditinjau',
  tercatat_tanpa_reaksi: 'Tercatat tanpa reaksi',
  belum_ada_respons: 'Respons belum dicatat',
  respons_belum_jelas: 'Respons belum jelas',
}

export function ProfileNotice({ baby, result, onRetry }) {
  if (!result) return <p role="status">Memeriksa usia dan riwayat {baby.nickname}…</p>
  if (result.error) return (
    <div role="alert" className="lb-notice hold">
      {result.error}
      <button className="lb-text-button" onClick={onRetry}>Coba lagi</button>
    </div>
  )
  const { age_assessment: age, safety_assessment: safety, message } = result.data
  const urgent = safety?.emergency_alert
  const held = urgent || !age.can_continue
  return (
    <section className={`lb-notice ${urgent ? 'urgent' : held ? 'hold' : ''}`}
      role={held ? 'alert' : 'status'}>
      {held ? <CircleAlert size={22} /> : <BookOpen size={21} />}
      <div>
        <strong>{baby.nickname} · {age.age_days == null ? 'Usia belum diketahui' : `${age.age_days} hari`}</strong>
        {urgent && <>
          <h2>Riwayat tanda bahaya · Rekomendasi dihentikan</h2>
          <p>{safety.recommended_action}</p>
          <p>Pangan terkait dalam catatan pengasuh — {safety.affected_foods.map(row => row.food_name).join(', ')}.</p>
        </>}
        {!urgent && <p>{held ? message : 'Pemeriksaan usia awal terpenuhi. Kesiapan makan dan cara penyajian masih perlu dinilai.'}</p>}
        {!urgent && <a href={age.source.url} target="_blank" rel="noreferrer">{age.source.title}</a>}
      </div>
    </section>
  )
}

export default function Discovery({ profiles, selected, onSelect, result, search, query, onSearch, onDetails, foods, request, onChanged }) {
  const [draft, setDraft] = useState(query)
  const data = result?.data
  const canExplore = data?.age_assessment.can_continue && !data.safety_assessment
  const guidance = data?.age_assessment.guidance
  const recorded = data?.recorded_foods || []
  const items = data?.candidates || []
  return (
    <section className="lb-discovery lb-panel">
      <div className="lb-form-group">
        <label htmlFor="candidateBaby">Profil bayi</label>
        <select id="candidateBaby" value={selected} onChange={e => onSelect(e.target.value)}>
          {profiles.map(baby => <option key={baby.baby_id} value={baby.baby_id}>{baby.nickname}</option>)}
        </select>
      </div>
      {search && canExplore && (
        <form className="lb-candidate-input-row" onSubmit={event => {
          event.preventDefault()
          onSearch(draft.trim())
        }}>
          <div className="lb-search-field">
            <Search size={18} />
            <input aria-label="Cari kandidat pangan" type="search" placeholder="Contoh: ikan, bayam, buah"
              value={draft} onChange={event => setDraft(event.target.value)} />
          </div>
          <button type="submit" className="lb-button lb-button-primary">Cari</button>
          {query && <button type="button" className="lb-text-button" onClick={() => {
            setDraft('')
            onSearch('')
          }}>Contoh bulan ini</button>}
        </form>
      )}
      {canExplore && <>
        {guidance && (
          <section className="lb-stage">
            <span className="lb-eyebrow">PANDUAN UMUM WHO</span>
            <h2>Tekstur dan frekuensi makan</h2>
            <p>{guidance.texture} {guidance.frequency}</p>
            <p>{guidance.precaution}</p>
            <a href={guidance.source} target="_blank" rel="noreferrer">WHO · Complementary feeding</a>
          </section>
        )}
        {data.precautions && <Precautions data={data} foods={foods} request={request} onChanged={onChanged} />}
        {recorded.length > 0 && (
          <section>
            <h2>Sudah tercatat</h2>
            <p>Respons yang diamati pengasuh tidak menetapkan diagnosis alergi.</p>
            <div className="lb-candidate-grid">
              {recorded.map(row => (
                <article className={`lb-candidate-card ${row.requires_review ? 'warning' : ''}`} key={row.food_id}>
                  <span>{historyLabels[row.status] || 'Perlu ditinjau'}</span>
                  <h3>{row.food_name}</h3>
                  <ObservationSummary counts={row.observations} />
                  <p>{row.message}</p>
                  {row.status === 'perlu_ditinjau' && <p>Gejala setelah makan perlu diwaspadai. Penyebab dan protein pemicunya belum diketahui.</p>}
                  <ProteinReference food={row.food_name} reference={row.protein_reference} />
                  {row.requires_review && <p>{row.recommended_action}</p>}
                </article>
              ))}
            </div>
          </section>
        )}
        <section>
          <h2>{query ? `Hasil untuk “${query}”` : 'Contoh bulan ini'}</h2>
          <p role="status">{data.message}</p>
          {items.length > 0 && <>
            <div className="lb-notice hold">
              <CircleAlert size={21} />
              <div>
                <strong>{items.length} bahan baru · Periksa setiap sajian sebelum mempertimbangkannya</strong>
                <p>{items[0].safety_message}</p>
                <p>Skor gizi tidak memprediksi alergi. Hubungan antarprotein dalam katalog belum diverifikasi ahli.</p>
                <div className="lb-sources">{Object.entries(data.sources || {}).map(([label, url]) =>
                  <a href={url} key={label} rel="noreferrer" target="_blank">{label}</a>)}</div>
              </div>
            </div>
            <CandidateList key={result.key} data={data} foods={foods} request={request}
              onChanged={onChanged} onDetails={onDetails} />
          </>}
        </section>
      </>}
    </section>
  )
}

function CandidateList({ data, foods, request, onChanged, onDetails }) {
  const [results, setResults] = useState({})
  const items = data.candidates
  const score = row => row.nutrition_references?.[0]?.similarity ?? 0
  const passed = items.map(item => results[item.food_id])
    .filter(row => row?.recommendation_eligibility === 'PASS' && row.eligible_for_consideration)
    .sort((a, b) => score(b) - score(a))

  return <>
    {passed.length > 0 && (
      <section className="lb-stage lb-shortlist" aria-live="polite">
        <h2>Layak dipertimbangkan untuk dicoba</h2>
        <p>Hanya untuk sajian yang baru diperiksa pada halaman ini. Hasil tidak menjamin bebas reaksi.</p>
        {passed.some(row => score(row) > 0) &&
          <p>Urutan mengikuti kemiripan komposisi gizi dengan bahan yang tercatat tanpa reaksi. Urutan ini tidak menunjukkan tingkat risiko alergi.</p>}
        <ol>
          {passed.map(row => <li key={row.food_id}>
            <a href={`#food-${row.food_id}`}>{row.food_name}</a>
            {row.nutrition_references?.length > 0 && <> · Pembanding gizi terdekat {row.nutrition_references[0].food_name}</>}
          </li>)}
        </ol>
      </section>
    )}
    <div className="lb-candidate-grid">
      {items.map(item => (
        <article id={`food-${item.food_id}`} className="lb-candidate-card" key={item.food_id}>
          <span>{item.category}</span>
          <h3>{item.food_name}</h3>
          <p>{item.reason}</p>
          {item.education && (
            <p>
              {item.education.message}{' '}
              <a href={item.education.source} rel="noreferrer" target="_blank">
                {item.education.section ? `WHO 2023 · bagian ${item.education.section}` : 'WHO · Complementary feeding'}
              </a>
            </p>
          )}
          {item.serving_note && <div className="lb-notice hold"><div>
            <p>{item.serving_note.message}</p>
            <a href={item.serving_note.source} target="_blank" rel="noreferrer">Baca rujukan</a>
          </div></div>}
          <button className="lb-text-button" onClick={() => onDetails(item.food_name)}>
            Lihat komposisi Bapanas
          </button>
          <ProteinReference food={item.food_name} reference={item.protein_reference} />
          <ServingCheck data={data} item={item} request={request} foods={foods} onChanged={onChanged}
            result={results[item.food_id]}
            setResult={value => setResults(current => ({ ...current, [item.food_id]: value }))} />
        </article>
      ))}
    </div>
  </>
}

function ProteinReference({ food, reference: record }) {
  const reference = record?.catalog_reference ?? record
  if (!reference?.proteins?.length) {
    return <details className="lb-proteins">
      <summary>Kenali protein alergen</summary>
      <p>{record ? 'Data protein alergen belum dipetakan. Risiko alergi tetap mungkin ada.'
        : 'Data referensi tidak diterima. Periksa versi backend dan muat ulang halaman.'}</p>
    </details>
  }
  return <details className="lb-proteins">
    <summary>Kenali protein alergen</summary>
    {record.catalog_reference && <p><strong>Komposisi sajian belum terverifikasi.</strong> Referensi ini hanya untuk bahan katalog {food}. Kandungan produk atau campuran belum dapat ditentukan.</p>}
    {reference.example && <p><strong>Contoh khusus {reference.example}.</strong> Jenis bahan di katalog belum cukup spesifik untuk memastikan kecocokan.</p>}
    <p>Pilih kode protein untuk melihat entri WHO/IUIS.</p>
    <div className="lb-map-root"><strong>{food}</strong>
      <em>{reference.species}</em>
    </div>
    <ul className="lb-map">
      {reference.proteins.map(protein => <li key={protein.code}>
        <a href={protein.url} target="_blank" rel="noreferrer">{protein.code}</a> · {protein.name}
      </li>)}
    </ul>
    <small>WHO/IUIS · Diperiksa {reference.checked}</small>
    <p>Garis menunjukkan sumber protein. Reaktivitas silang pada anak belum dapat ditentukan.</p>
    <p>Daftar ini sebagian dan belum ditinjau ahli untuk aplikasi ini. Kandungan sajian dan kemungkinan reaksi anak tidak dapat dipastikan dari daftar ini.</p>
  </details>
}

function ObservationSummary({ counts }) {
  if (!counts) return null
  const { introductions, missing, no_reaction, review, unclear } = counts
  return <div className="lb-proteins">
    <strong>{introductions} kali pemberian</strong>
    <ul>
      {no_reaction > 0 && <li>{no_reaction} catatan tanpa reaksi</li>}
      {review > 0 && <li>{review} catatan perlu ditinjau</li>}
      {unclear > 0 && <li>{unclear} catatan belum jelas</li>}
      {missing > 0 && <li>{missing} pemberian belum memiliki catatan respons</li>}
    </ul>
    {no_reaction > 0 && review > 0 && <p>Walaupun pernah tercatat tanpa reaksi, ada catatan lain yang perlu dinilai dokter. Bahan ini ditahan dari rekomendasi.</p>}
  </div>
}

export function ProgressPanel({ data, entries, onJournal }) {
  const rows = data.recorded_foods
  const groups = new Set(rows.map(row => row.category).filter(Boolean))
  const counts = rows.reduce((sum, row) => {
    for (const key of Object.keys(sum)) sum[key] += row.observations[key]
    return sum
  }, { introductions: 0, missing: 0, no_reaction: 0, review: 0, unclear: 0 })
  const months = {}
  for (const entry of entries) {
    const month = entry.introduction_date.slice(0, 7)
    months[month] ??= { total: 0, responses: 0 }
    months[month].total++
    if (entry.responses?.length) months[month].responses++
  }
  const periods = Object.keys(months).sort().slice(-4)
  return <section className="lb-panel lb-progress-panel">
    <span className="lb-eyebrow">JURNAL · {data.baby_name}</span>
    <h2>Perkembangan MPASI</h2>
    {rows.length ? <>
      <p>{rows.length} bahan berbeda · {groups.size} kelompok katalog · {counts.introductions} kali pemberian</p>
      <div className="lb-counts">
        <div><strong>{counts.no_reaction}</strong>Catatan tanpa reaksi</div>
        <div><strong>{counts.review}</strong>Catatan perlu ditinjau</div>
        <div><strong>{counts.unclear}</strong>Respons belum jelas</div>
        <div><strong>{counts.missing}</strong>Pemberian tanpa respons tercatat</div>
      </div>
      <h3>Pemberian dengan catatan respons</h3>
      {periods.map(period => {
        const { total, responses } = months[period]
        const label = new Date(period + '-01T00:00:00').toLocaleDateString('id-ID', {month:'short', year:'numeric'})
        return <div className="lb-month" key={period}>
          {label}<progress aria-label={label} value={responses} max={total} />{responses} dari {total}
        </div>
      })}
      <p>Maksimal empat bulan terakhir yang tercatat. Satu pemberian bisa memiliki beberapa respons. Grafik menunjukkan kelengkapan jurnal, tanpa menilai kecukupan gizi atau risiko alergi.</p>
    </> : <p>Catat pemberian pertama untuk melihat variasi bahan dan perkembangan jurnal.</p>}
    <button className="lb-text-button" onClick={onJournal}>Buka jurnal MPASI</button>
  </section>
}
