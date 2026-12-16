
import { useRef, useState, useEffect, useMemo, useCallback } from 'react'
import { AnimatePresence, motion } from 'framer-motion'
import {
  Apple, ArrowLeft, ArrowRight, ArrowUpRight, Baby,
  Bell, CalendarDays, CheckCircle2, ChevronDown,
  ChevronLeft, ChevronRight, CircleAlert, Clock3,
  Heart, Home, Leaf, LayoutDashboard, LoaderCircle,
  MessageCircle, MoreHorizontal, NotebookPen, Plus,
  Search, ShieldCheck, Sparkles, Utensils, UserRound,
  X, RefreshCw, BookOpen, ClipboardList, Info, LogOut, Users, Activity
} from 'lucide-react'

import '@fontsource/dm-sans/400.css'
import '@fontsource/dm-sans/500.css'
import '@fontsource/dm-sans/600.css'
import '@fontsource/dm-sans/700.css'
import '@fontsource/fraunces/500.css'
import '@fontsource/fraunces/600.css'

import './App.css'
import ChatBot from './components/ChatBot.jsx'


// =====================================================
// API CONFIGURATION
// =====================================================

const API_BASE =
  import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000'

const AUTH_TOKEN_KEY = 'littlebites_access_token'


async function apiRequest(path, options = {}) {
  const token = localStorage.getItem(AUTH_TOKEN_KEY)
  const headers = {
    ...(options.headers || {}),
  }

  if (token) {
    headers.Authorization = `Bearer ${token}`
  }

  const response = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
  })

  const data = await response.json().catch(() => ({}))

  if (!response.ok) {
    const error = new Error(
      data.detail || `Permintaan gagal. Status: ${response.status}`
    )
    error.status = response.status
    throw error
  }

  return data
}


// =====================================================
// DATA NORMALIZATION
// =====================================================

function readArray(data, keys = []) {
  if (Array.isArray(data)) return data

  for (const key of keys) {
    if (Array.isArray(data?.[key])) return data[key]

    if (Array.isArray(data?.data?.[key])) {
      return data.data[key]
    }

    if (Array.isArray(data?.user?.[key])) {
      return data.user[key]
    }
  }

  if (Array.isArray(data?.data)) return data.data

  return []
}


function extractBabyProfiles(data) {
  let profiles = readArray(data, [
    'babies',
    'profiles',
    'baby_profiles',
  ])

  // Mendukung respons API berupa satu objek profil.
  if (
    profiles.length === 0 &&
    data &&
    typeof data === 'object' &&
    (data.baby_id || data.id)
  ) {
    profiles = [data]
  }

  return profiles
    .map(profile => ({
      ...profile,
      baby_id: profile.baby_id ?? profile.id,
      nickname:
        profile.nickname ||
        profile.name ||
        profile.baby_name ||
        'Si Kecil',
      birth_date:
        profile.birth_date ||
        profile.date_of_birth ||
        null,
    }))
    .filter(profile => profile.baby_id != null)
}


// =====================================================
// HELPER
// =====================================================

function formatDate(value) {
  if (!value) return '-'

  const date = new Date(value)

  if (Number.isNaN(date.getTime())) return value

  return new Intl.DateTimeFormat('id-ID', {
    day: 'numeric',
    month: 'long',
    year: 'numeric',
  }).format(date)
}


function AgeGuide({ baby }) {
  if (!baby) return null
  const age = baby.mpasi_age
  const months = age?.months
  const allowed = age?.can_continue
  const Icon = allowed ? BookOpen : CircleAlert
  return (
    <div className={`lb-info-strip lb-age-guide${allowed ? '' : ' lb-age-alert'}`}
      role={allowed ? 'status' : 'alert'}>
      <Icon size={19} />
      <div>
        <strong>{allowed ? 'Panduan WHO' : 'Pencarian ditunda'} · {baby.nickname}
          {months != null && ` · ${months} bulan`}
        </strong>
        {allowed ? (
          <>
            <p>{months < 9 ? '2–3' : '3–4'} kali makan sehari.{' '}
              {months < 9 ? 'Mulai dengan makanan lumat atau lembut.'
                : months < 12 ? 'Tingkatkan tekstur bertahap, misalnya cincangan lembut.'
                : 'Sesuaikan makanan keluarga dengan kemampuan anak. Tawarkan 1–2 selingan bergizi bila diinginkan.'}
            </p>
            <p>Berikan pangan beragam, sesuaikan tekstur agar mudah ditelan dan awasi saat makan.
              Jika menyusui, lanjutkan hingga usia 2 tahun atau lebih.</p>
          </>
        ) : <p>{age?.message || 'Panduan usia belum tersedia. Muat ulang halaman atau periksa versi backend.'}</p>}
        <a href="https://www.who.int/health-topics/complementary-feeding" target="_blank" rel="noreferrer">
          Baca panduan WHO <ArrowUpRight size={14} />
        </a>
      </div>
    </div>
  )
}

function getAgeLabel(birthDate) {
  if (!birthDate) return 'Usia belum tersedia'

  const birth = new Date(`${birthDate}T00:00:00`)
  const today = new Date()

  let months =
    (today.getFullYear() - birth.getFullYear()) * 12 +
    today.getMonth() -
    birth.getMonth()

  const lastDay = new Date(today.getFullYear(), today.getMonth() + 1, 0).getDate()
  if (today.getDate() < Math.min(birth.getDate(), lastDay)) months--

  if (months < 0) return 'Tanggal lahir belum valid'

  if (months < 24) return `${months} bulan`

  const years = Math.floor(months / 12)
  const remainingMonths = months % 12

  return remainingMonths
    ? `${years} tahun ${remainingMonths} bulan`
    : `${years} tahun`
}


function getInitials(name = '') {
  return name
    .split(' ')
    .filter(Boolean)
    .slice(0, 2)
    .map(word => word[0].toUpperCase())
    .join('')
}


function getFoodEmoji(name = '') {
  const value = name.toLowerCase()

  if (value.includes('ikan')) return '🐟'
  if (value.includes('ayam')) return '🍗'
  if (value.includes('daging')) return '🥩'
  if (value.includes('telur')) return '🥚'
  if (value.includes('apel')) return '🍎'
  if (value.includes('pisang')) return '🍌'
  if (value.includes('pepaya')) return '🍈'
  if (value.includes('wortel')) return '🥕'
  if (value.includes('bayam')) return '🥬'
  if (value.includes('nasi')) return '🍚'
  if (value.includes('kentang')) return '🥔'
  if (value.includes('alpukat')) return '🥑'

  return '🥗'
}


function percentValue(value) {
  const number = Number(value || 0)
  const normalized = number > 1 ? number : number * 100

  return Math.max(0, Math.min(100, Math.round(normalized)))
}


function getResponseCount(introduction) {
  return Array.isArray(introduction.responses)
    ? introduction.responses.length
    : 0
}


function ObservationBadge({ status }) {
  const labels = {
    tercatat_tanpa_reaksi: 'Tercatat tanpa reaksi',
    perlu_ditinjau: 'Perlu diwaspadai',
    tanda_bahaya_darurat: 'Tanda bahaya',
    respons_belum_jelas: 'Respons belum jelas',
  }

  return (
    <span className="lb-review-status" data-status={status}>
      {labels[status] || 'Status belum tersedia'}
    </span>
  )
}


// =====================================================
// NAVIGATION
// =====================================================

const NAV_ITEMS = [
  {
    id: 'dashboard',
    label: 'Dashboard',
    icon: LayoutDashboard,
  },
  {
    id: 'profil',
    label: 'Profil Bayi',
    icon: Baby,
  },
  {
    id: 'pangan',
    label: 'Eksplorasi Pangan',
    icon: Apple,
  },
  {
    id: 'catatan',
    label: 'Catatan MPASI',
    icon: NotebookPen,
  },
  {
    id: 'pencarian',
    label: 'Pencarian Kandidat',
    icon: Search,
  },
  {
    id: 'chatbot',
    label: 'Chatbot MPASI',
    icon: MessageCircle,
  },
]


const PAGE_META = {
  dashboard: {
    title: 'Dashboard',
    description: 'Ruang perjalanan MPASI keluarga.',
  },
  profil: {
    title: 'Profil Bayi',
    description: 'Kenali profil dan perjalanan si kecil.',
  },
  pangan: {
    title: 'Eksplorasi Pangan',
    description: 'Kenali bahan pangan dan informasi gizinya.',
  },
  catatan: {
    title: 'Catatan MPASI',
    description: 'Simpan perjalanan pengenalan pangan.',
  },
  pencarian: {
    title: 'Pencarian Kandidat',
    description: 'Temukan kandidat berdasarkan informasi pangan.',
  },
  chatbot: {
    title: 'Chatbot MPASI',
    description: 'Teman bertanya seputar MPASI.',
  },
}


// =====================================================
// REUSABLE UI COMPONENTS
// =====================================================

function PageHeading({
  eyebrow,
  title,
  description,
  action,
}) {
  return (
    <div className="lb-page-heading">
      <div>
        <span className="lb-eyebrow">{eyebrow}</span>
        <h1>{title}</h1>
        <p>{description}</p>
      </div>

      {action && (
        <div className="lb-heading-action">
          {action}
        </div>
      )}
    </div>
  )
}


function EmptyState({
  icon: Icon = Baby,
  title,
  description,
  action,
}) {
  return (
    <div className="lb-empty-state">
      <div className="lb-empty-icon">
        <Icon size={30} strokeWidth={1.5} />
      </div>

      <h3>{title}</h3>
      <p>{description}</p>

      {action}
    </div>
  )
}


function StatCard({
  icon: Icon,
  label,
  value,
  description,
  color = 'green',
}) {
  return (
    <motion.div
      className={`lb-stat-card ${color}`}
      whileHover={{ y: -3 }}
      transition={{ duration: 0.2 }}
    >
      <div className="lb-stat-top">
        <div className="lb-stat-icon">
          <Icon size={20} />
        </div>

        <ArrowUpRight size={17} className="lb-stat-arrow" />
      </div>

      <div className="lb-stat-value">{value}</div>
      <div className="lb-stat-label">{label}</div>
      <div className="lb-stat-description">{description}</div>
    </motion.div>
  )
}


function CandidateCard({ item, kind }) {
  const isRecommended = kind === 'recommended'
  const personal = item.personalization_status === 'kemiripan_dengan_pangan_tanpa_reaksi'

  const score = percentValue(item.similarity_score)
  const composition = percentValue(item.composition_similarity)

  const message =
    item.safety_message ||
    item.history_safety_message ||
    item.similarity_note ||
    'Periksa kembali informasi kandidat sebelum mengambil keputusan.'

  return (
    <motion.article
      className={`lb-candidate-card ${kind}`}
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3 }}
    >
      <div className="lb-candidate-top">
        <div className="lb-candidate-food-icon">
          {isRecommended ? '🥗' : '⚠️'}
        </div>

        <div className="lb-candidate-title">
          <h3>{item.food_name}</h3>
          <span>{item.category || 'Kategori belum tersedia'}</span>
        </div>

        <span className={`lb-candidate-badge ${kind}`}>
          {isRecommended
            ? 'Dipertimbangkan'
            : 'Peringatan'}
        </span>
      </div>

      <div className="lb-score-block">
        <div className="lb-score-heading">
          <span>{personal ? 'Kemiripan gizi' : 'Relevansi pencarian'}</span>
          <strong>{score}%</strong>
        </div>

        <div className="lb-progress-track">
          <div
            className="lb-progress-fill"
            style={{ width: `${score}%` }}
          />
        </div>
      </div>

      {item.positive_similarity_details?.length > 0 && (
        <div className="lb-reference-note">
          <span>Kemiripan gizi tertinggi dengan {item.positive_similarity_details[0].food_name} (tercatat tanpa reaksi) · {composition}%</span>
        </div>
      )}

      <div className="lb-candidate-message">
        <Info size={16} />
        <p>{message}</p>
      </div>
    </motion.article>
  )
}


// =====================================================
// MAIN APP
// =====================================================

function ParentDashboard({ user, onLogout }) {
  const [activePage, setActivePage] = useState('dashboard')
  const [mobileMoreOpen, setMobileMoreOpen] = useState(false)

  // Baby profiles
  const [babyProfiles, setBabyProfiles] = useState([])
  const [selectedBabyId, setSelectedBabyId] = useState('')
  const [babyLoading, setBabyLoading] = useState(false)
  const [babyError, setBabyError] = useState('')
  const [babyFormOpen, setBabyFormOpen] = useState(false)
  const [babyNickname, setBabyNickname] = useState('')
  const [babyBirthDate, setBabyBirthDate] = useState('')
  const [profileSaving, setProfileSaving] = useState(false)
  const [profileFormError, setProfileFormError] = useState('')

  // Food explorer
  const [foods, setFoods] = useState([])
  const [foodItems, setFoodItems] = useState([])
  const [foodSearch, setFoodSearch] = useState('')
  const [foodLoading, setFoodLoading] = useState(false)
  const [foodError, setFoodError] = useState('')
  const [selectedFood, setSelectedFood] = useState(null)
  const [foodComposition, setFoodComposition] = useState(null)
  const [compositionLoading, setCompositionLoading] = useState(false)
  const [compositionError, setCompositionError] = useState('')

  // Food introduction journal
  const [foodIntroductions, setFoodIntroductions] = useState([])
  const [loadingIntroductions, setLoadingIntroductions] = useState(false)
  const [introductionError, setIntroductionError] = useState('')
  const [selectedFoodId, setSelectedFoodId] = useState('')
  const [introductionDate, setIntroductionDate] = useState('')
  const [introductionNotes, setIntroductionNotes] = useState('')
  const [loadingIntroduction, setLoadingIntroduction] = useState(false)
  const [introductionMessage, setIntroductionMessage] = useState('')

  // Caregiver response
  const [selectedIntroductionId, setSelectedIntroductionId] = useState('')
  const [observedResponse, setObservedResponse] = useState('')
  const [caregiverNotes, setCaregiverNotes] = useState('')
  const [symptomCategory, setSymptomCategory] = useState('')
  const [onsetMinutes, setOnsetMinutes] = useState('')
  const [severity, setSeverity] = useState('')
  const [actionTaken, setActionTaken] = useState('')
  const [loadingResponse, setLoadingResponse] = useState(false)
  const [responseMessage, setResponseMessage] = useState('')
  const [responseError, setResponseError] = useState('')

  // Candidate search
  const [candidateSearch, setCandidateSearch] = useState('')
  const [searchResults, setSearchResults] = useState([])
  const [loadingSearch, setLoadingSearch] = useState(false)
  const [searchError, setSearchError] = useState('')
  const [hasSearched, setHasSearched] = useState(false)
  const [recommendationMessage, setRecommendationMessage] = useState('')
  const searchVersion = useRef(0)

  const historyVersion = useRef(0)
  const [history, setHistory] = useState(null)
  const [urgent, setUrgent] = useState(null)

  const alertRef = useRef(null)
  useEffect(() => {
    if (urgent) alertRef.current?.scrollIntoView({ block: 'nearest' })
  }, [urgent])

  function chooseProfile(id) {
    if (loadingIntroduction || loadingResponse || String(id) === String(selectedBabyId)) return
    historyVersion.current++
    setSelectedBabyId(id)
    setSelectedIntroductionId('')
    setFoodIntroductions([])
    setHistory(null)
    setUrgent(null)
    setIntroductionNotes('')
    setIntroductionDate('')
    setSelectedFoodId('')
    setIntroductionMessage('')
    setResponseMessage('')
    setResponseError('')
    clearSearch()
  }

  function clearSearch() {
    searchVersion.current++
    setSearchResults([])
    setSearchError('')
    setHasSearched(false)
    setLoadingSearch(false)
    setRecommendationMessage('')
  }


  // ===================================================
  // LOAD BABY PROFILES
  // ===================================================

  const loadBabyProfiles = useCallback(async () => {
    setBabyLoading(true)
    setBabyError('')

    try {
      const data = await apiRequest(
        `/baby-profiles/${user.user_id}`
      )

      const profiles = extractBabyProfiles(data)

      setBabyProfiles(profiles)

      setSelectedBabyId(previousId => {
        const exists = profiles.some(
          profile => String(profile.baby_id) === String(previousId)
        )

        if (exists) return previousId

        return profiles.length
          ? String(profiles[0].baby_id)
          : ''
      })



    } catch (error) {
      setBabyProfiles([])
      setBabyError(error.message)
    } finally {
      setBabyLoading(false)
    }
  }, [user.user_id])


  useEffect(() => {
    loadBabyProfiles()
  }, [loadBabyProfiles])


  // ===================================================
  // LOAD FOOD INTRODUCTIONS
  // ===================================================

  const loadFoodIntroductions = useCallback(async (babyId) => {
    const version = ++historyVersion.current
    if (!babyId) {
      setFoodIntroductions([])
      return
    }

    setLoadingIntroductions(true)
    setIntroductionError('')

    try {
      const [data, rows] = await Promise.all([
        apiRequest(`/food-introductions/${babyId}`),
        apiRequest(`/recommendations/history/${babyId}`),
      ])
      if (version !== historyVersion.current) return
      if (!Array.isArray(rows)) throw new Error('Riwayat belum dapat diperiksa.')
      setHistory(rows)
      const danger = rows.filter(row => row.status === 'tanda_bahaya_darurat')
      setUrgent(danger.length ? { affected_foods: danger } : null)
      setFoodIntroductions(
        readArray(data, ['introductions', 'records', 'items'])
      )
    } catch (error) {
      if (version !== historyVersion.current) return
      setHistory(null)
      setIntroductionError(error.message)
      setFoodIntroductions([])
    } finally {
      if (version === historyVersion.current) setLoadingIntroductions(false)
    }
  }, [])


  useEffect(() => {
    loadFoodIntroductions(selectedBabyId)
  }, [selectedBabyId, loadFoodIntroductions])


  // ===================================================
  // LOAD FOOD DATA
  // ===================================================

  const loadFoods = useCallback(async () => {
    setFoodLoading(true)
    setFoodError('')

    try {
      const data = await apiRequest('/foods')

      const list = readArray(data, ['foods', 'items'])

      setFoods(
        list
          .map(item =>
            typeof item === 'string'
              ? item
              : item.name || item.food_name
          )
          .filter(Boolean)
      )
    } catch (error) {
      setFoodError(error.message)
    } finally {
      setFoodLoading(false)
    }
  }, [])


  const loadFoodItems = useCallback(async () => {
    try {
      const data = await apiRequest('/food-items')

      const list = readArray(data, [
        'food_items',
        'foods',
        'items',
      ])

      setFoodItems(
        list
          .map(item => ({
            ...item,
            food_id: item.food_id ?? item.id,
            name: item.name || item.food_name,
          }))
          .filter(item => item.food_id != null && item.name)
      )
    } catch (error) {
      console.error('Gagal memuat daftar pangan:', error)
    }
  }, [])


  useEffect(() => {
    if (activePage === 'pangan' && foods.length === 0) {
      loadFoods()
    }
  }, [activePage, foods.length, loadFoods])


  useEffect(() => {
    if (activePage === 'catatan' && foodItems.length === 0) {
      loadFoodItems()
    }
  }, [activePage, foodItems.length, loadFoodItems])


  // ===================================================
  // FOOD COMPOSITION
  // ===================================================

  async function fetchFoodComposition(foodName) {
    setSelectedFood(foodName)
    setFoodComposition(null)
    setCompositionError('')
    setCompositionLoading(true)

    try {
      const data = await apiRequest(
        `/foods/${encodeURIComponent(foodName)}/composition`
      )

      setFoodComposition(data)
    } catch (error) {
      setCompositionError(error.message)
    } finally {
      setCompositionLoading(false)
    }
  }


  // ===================================================
  // SAVE BABY PROFILE
  // ===================================================

  async function handleSaveProfile(event) {
    event.preventDefault()

    setProfileSaving(true)
    setProfileFormError('')

    try {
      await apiRequest('/baby-profiles', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          nickname: babyNickname.trim(),
          birth_date: babyBirthDate,
        }),
      })

      await loadBabyProfiles()

      setBabyNickname('')
      setBabyBirthDate('')
      setBabyFormOpen(false)

    } catch (error) {
      setProfileFormError(error.message)
    } finally {
      setProfileSaving(false)
    }
  }


  // ===================================================
  // SAVE FOOD INTRODUCTION
  // ===================================================

  async function handleSaveIntroduction(event) {
    event.preventDefault()

    if (!selectedBabyId) return

    clearSearch()
    setLoadingIntroduction(true)
    setIntroductionMessage('')
    setIntroductionError('')

    try {
      await apiRequest('/food-introductions', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          baby_id: Number(selectedBabyId),
          food_id: Number(selectedFoodId),
          introduction_date: introductionDate,
          notes: introductionNotes,
        }),
      })

      setIntroductionMessage('Catatan berhasil disimpan.')
      setSelectedFoodId('')
      setIntroductionDate('')
      setIntroductionNotes('')

      await loadFoodIntroductions(selectedBabyId)

    } catch (error) {
      setIntroductionError(error.message)
    } finally {
      setLoadingIntroduction(false)
    }
  }


  // ===================================================
  // SAVE CAREGIVER RESPONSE
  // ===================================================

  async function handleSaveResponse(event) {
    event.preventDefault()

    if (!selectedIntroductionId) return

    clearSearch()
    setLoadingResponse(true)
    setResponseMessage('')
    setResponseError('')

    try {
      const saved = await apiRequest('/food-responses', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          introduction_id: Number(selectedIntroductionId),
          observed_response: observedResponse.trim(),
          caregiver_notes: caregiverNotes,
          symptom_category: symptomCategory || null,
          onset_minutes:
            onsetMinutes === '' ? null : Number(onsetMinutes),
          severity: severity || null,
          action_taken: actionTaken || null,
        }),
      })

      if (saved.emergency_alert) setUrgent({ affected_foods: [] })
      setResponseMessage('Respons pengamatan berhasil disimpan.')

      setObservedResponse('')
      setCaregiverNotes('')
      setSymptomCategory('')
      setOnsetMinutes('')
      setSeverity('')
      setActionTaken('')
      setSelectedIntroductionId('')

      await loadFoodIntroductions(selectedBabyId)

    } catch (error) {
      setResponseError(error.message)
    } finally {
      setLoadingResponse(false)
    }
  }


  // ===================================================
  // CANDIDATE SEARCH
  // ===================================================

  async function handleSearch(personal = false) {
    if ((!personal && !candidateSearch.trim()) || !canSearch || loadingSearch) return
    if (personal) setCandidateSearch('')
    const version = ++searchVersion.current

    setLoadingSearch(true)
    setSearchError('')
    setSearchResults([])
    setHasSearched(true)

    try {
      const params = new URLSearchParams({
        q: personal ? '' : candidateSearch.trim(),
        top_n: '22',
        baby_id: selectedBabyId,
      })

      const data = await apiRequest(
        `/recommendations/search?${params.toString()}`
      )

      if (version !== searchVersion.current) return
      setSearchResults(
        readArray(data, ['candidates', 'results', 'items'])
      )

      if (data.safety_assessment?.emergency_alert) setUrgent(data.safety_assessment)
      setRecommendationMessage(data.message || '')

    } catch (error) {
      if (version === searchVersion.current) setSearchError(error.message)
    } finally {
      if (version === searchVersion.current) setLoadingSearch(false)
    }
  }


  // ===================================================
  // DERIVED DATA
  // ===================================================

  const currentMenu = PAGE_META[activePage]

  const activeBaby = babyProfiles.find(
    profile => String(profile.baby_id) === String(selectedBabyId)
  )

  const filteredFoods = useMemo(() => {
    return foods.filter(food =>
      food.toLowerCase().includes(foodSearch.toLowerCase())
    )
  }, [foods, foodSearch])


  const inRange = activeBaby?.mpasi_age?.can_continue === true
  const saving = loadingIntroduction || loadingResponse
  const canSearch = inRange && !!history && !urgent && !saving && !loadingIntroductions
  const tolerated = history?.filter(row => row.status === 'tercatat_tanpa_reaksi') || []
  const recommendedCandidates = searchResults.filter(item => item.eligible_for_recommendation === true)

  const warningCandidates = searchResults.filter(
    item => item.eligible_for_recommendation !== true
  )


  const totalResponses = foodIntroductions.reduce(
    (total, item) => total + getResponseCount(item),
    0
  )


  const todayLabel = new Intl.DateTimeFormat('id-ID', {
    weekday: 'long',
    day: 'numeric',
    month: 'long',
  }).format(new Date())


  function navigate(page) {
    setActivePage(page)
    setMobileMoreOpen(false)
  }


  // ===================================================
  // RENDER
  // ===================================================

  return (
    <div className="lb-app">

      {/* DESKTOP SIDEBAR */}

      <aside className="lb-sidebar">

        <div className="lb-brand">
          <div className="lb-brand-mark">
            <Leaf size={24} />
          </div>

          <div className="lb-brand-text">
            <strong>LITTLEBITES</strong>
            <span>Little food, big stories.</span>
          </div>
        </div>


        <div className="lb-sidebar-label">
          RUANG KELUARGA
        </div>


        <nav className="lb-sidebar-nav">
          {NAV_ITEMS.map(item => {
            const Icon = item.icon
            const isActive = activePage === item.id

            return (
              <button
                key={item.id}
                className={`lb-nav-item ${isActive ? 'active' : ''}`}
                onClick={() => navigate(item.id)}
                aria-current={isActive ? 'page' : undefined}
              >
                <Icon size={19} strokeWidth={1.8} />

                <span>{item.label}</span>

                {isActive && (
                  <motion.div
                    layoutId="lb-nav-indicator"
                    className="lb-nav-indicator"
                    transition={{
                      type: 'spring',
                      stiffness: 350,
                      damping: 30,
                    }}
                  />
                )}
              </button>
            )
          })}
        </nav>


        <div className="lb-sidebar-bottom">

          <div className="lb-sidebar-help">
            <div className="lb-help-icon">
              <Heart size={20} />
            </div>

            <strong>Setiap langkah berarti.</strong>

            <p>
              Catat pengalaman kecil si kecil dan temani
              perjalanan MPASI dengan lebih teratur.
            </p>
          </div>

          <div className="lb-sidebar-footer">
            <span>Made with care</span>
            <Heart size={12} fill="currentColor" />
          </div>

        </div>

      </aside>


      {/* MAIN CONTENT */}

      <main className="lb-main">

        {/* TOPBAR */}

        <header className="lb-topbar">

          <div className="lb-breadcrumb">
            <span>RUANG KELUARGA</span>
            <ChevronRight size={14} />
            <strong>{currentMenu?.title}</strong>
          </div>


          <div className="lb-topbar-right">

            <div className="lb-topbar-message">
              <Heart size={16} fill="currentColor" />
              <span>
                Temani tumbuhnya, satu gigitan demi satu gigitan.
              </span>
            </div>

            <div className="lb-user-chip">
              <div className="lb-user-avatar">
                <UserRound size={20} />
              </div>

              <div>
                <strong>{user.name || 'Orang Tua'}</strong>
                <span>Ruang keluarga</span>
              </div>
            </div>

            <button
              type="button"
              className="lb-logout-button"
              onClick={onLogout}
              title="Keluar dari akun"
            >
              <LogOut size={17} />
              <span>Keluar</span>
            </button>

          </div>

        </header>


        {/* PAGE CONTENT */}

        <div className="lb-content">

          {urgent && (
            <div className="lb-info-strip lb-urgent" role="alert" ref={alertRef}>
              <CircleAlert size={22} />
              <div>
                <strong>Riwayat tanda bahaya · {activeBaby?.nickname}</strong>
                <p>{urgent.recommended_action || 'Jika anak sedang sulit bernapas, lidah atau tenggorokan membengkak, pingsan atau tidak merespons, segera hubungi layanan darurat atau pergi ke IGD. Jangan tunggu jawaban aplikasi.'}</p>
                <p>Rekomendasi ditahan. Jangan berikan kembali {urgent.affected_foods.map(row => row.food_name).join(', ') || 'pangan terkait'} sebelum berkonsultasi dengan dokter.</p>
              </div>
            </div>
          )}
          <AnimatePresence mode="wait" initial={false}>

            <motion.div
              key={activePage}
              className="lb-page"
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -8 }}
              transition={{ duration: 0.24, ease: 'easeOut' }}
            >


              {/* ======================================
                  DASHBOARD
              ====================================== */}

              {activePage === 'dashboard' && (

                <>

                  <div className="lb-dashboard-heading">

                    <div>
                      <span className="lb-eyebrow">
                        RUANG KELUARGA
                      </span>

                      <h1>
                        Halo, Bunda <span>♡</span>
                      </h1>

                      <p>
                        Setiap perjalanan makan si kecil punya cerita.
                        Yuk, catat dan temani perkembangannya.
                      </p>
                    </div>

                    <div className="lb-date-chip">
                      <CalendarDays size={17} />
                      {todayLabel}
                    </div>

                  </div>


                  {/* HERO */}

                  <section className="lb-hero">

                    <div className="lb-hero-copy">

                      <div className="lb-hero-kicker">
                        <Sparkles size={15} />
                        LITTLEBITES FAMILY JOURNAL
                      </div>

                      <h2>
                        Perjalanan MPASI
                        <em>dimulai dari hal kecil.</em>
                      </h2>

                      <p>
                        Kenalkan bahan pangan, simpan setiap pengalaman,
                        dan kenali respons si kecil secara teratur.
                      </p>

                      <div className="lb-hero-actions">

                        <button
                          className="lb-button lb-button-primary"
                          onClick={() => navigate('catatan')}
                        >
                          <Plus size={17} />
                          Catat makanan
                        </button>

                        <button
                          className="lb-button lb-button-light"
                          onClick={() => navigate('profil')}
                        >
                          Lihat profil
                          <ArrowRight size={16} />
                        </button>

                      </div>

                    </div>


                    <div className="lb-hero-art" aria-hidden="true">

                      <div className="lb-art-sun" />

                      <div className="lb-art-plate">
                        <span className="lb-art-food food-one">🥑</span>
                        <span className="lb-art-food food-two">🥕</span>
                        <span className="lb-art-food food-three">🍓</span>
                        <span className="lb-art-food food-four">🥦</span>
                      </div>

                      <div className="lb-art-note note-one">
                        <Heart size={14} fill="currentColor" />
                        Little moments
                      </div>

                      <div className="lb-art-note note-two">
                        ✦ Growing together
                      </div>

                    </div>

                  </section>


                  {/* SUMMARY */}

                  <div className="lb-section-title">
                    <div>
                      <span className="lb-eyebrow">
                        RINGKASAN KELUARGA
                      </span>
                      <h2>Perjalanan si kecil</h2>
                    </div>

                    {activeBaby && (
                      <span className="lb-active-baby-label">
                        <Baby size={15} />
                        {activeBaby.nickname}
                      </span>
                    )}
                  </div>


                  <div className="lb-stats-grid">

                    <StatCard
                      icon={Baby}
                      label="Profil bayi"
                      value={babyProfiles.length}
                      description="Profil yang tersimpan"
                      color="green"
                    />

                    <StatCard
                      icon={Utensils}
                      label="Pengenalan pangan"
                      value={foodIntroductions.length}
                      description="Pada profil yang dipilih"
                      color="peach"
                    />

                    <StatCard
                      icon={ClipboardList}
                      label="Respons tercatat"
                      value={totalResponses}
                      description="Catatan pengamatan"
                      color="lavender"
                    />

                  </div>


                  {/* DASHBOARD LOWER */}

                  <div className="lb-dashboard-grid">

                    <section className="lb-panel">

                      <div className="lb-panel-heading">
                        <div>
                          <span className="lb-eyebrow">
                            RIWAYAT TERBARU
                          </span>
                          <h2>Aktivitas pengenalan pangan</h2>
                        </div>

                        <button
                          className="lb-text-button"
                          onClick={() => navigate('catatan')}
                        >
                          Lihat semua
                          <ArrowRight size={15} />
                        </button>
                      </div>


                      {loadingIntroductions ? (

                        <div className="lb-loading">
                          <LoaderCircle className="lb-spin" size={21} />
                          Memuat aktivitas...
                        </div>

                      ) : foodIntroductions.length > 0 ? (

                        <div className="lb-activity-list">

                          {foodIntroductions.slice(0, 4).map(item => {

                            const foodName =
                              item.food_name ||
                              foodItems.find(
                                food =>
                                  String(food.food_id) === String(item.food_id)
                              )?.name ||
                              `Pangan #${item.food_id}`

                            return (
                              <div
                                className="lb-activity-item"
                                key={item.introduction_id}
                              >

                                <div className="lb-activity-icon">
                                  {getFoodEmoji(foodName)}
                                </div>

                                <div className="lb-activity-content">
                                  <strong>{foodName}</strong>
                                  <span>
                                    {formatDate(item.introduction_date)}
                                  </span>
                                </div>

                                <div className="lb-activity-count">
                                  {getResponseCount(item)} respons
                                </div>

                              </div>
                            )
                          })}

                        </div>

                      ) : (

                        <EmptyState
                          icon={NotebookPen}
                          title="Belum ada catatan"
                          description="Catat pangan pertama yang diperkenalkan kepada si kecil."
                          action={
                            <button
                              className="lb-button lb-button-outline"
                              onClick={() => navigate('catatan')}
                            >
                              Mulai mencatat
                              <ArrowRight size={15} />
                            </button>
                          }
                        />

                      )}

                    </section>


                    <section className="lb-panel lb-guidance-panel">

                      <div className="lb-guidance-icon">
                        <ShieldCheck size={25} />
                      </div>

                      <span className="lb-eyebrow">
                        CATATAN UNTUK ORANG TUA
                      </span>

                      <h2>
                        Kenali respons,
                        <em> bukan menebak.</em>
                      </h2>

                      <p>
                        Catatan LITTLEBITES membantu menyimpan pengamatan
                        pengasuh. Hasilnya bukan diagnosis medis.
                      </p>

                      <div className="lb-guidance-list">
                        <div>
                          <CheckCircle2 size={17} />
                          Kenalkan pangan secara terencana.
                        </div>

                        <div>
                          <CheckCircle2 size={17} />
                          Catat perubahan yang diamati.
                        </div>

                        <div>
                          <CheckCircle2 size={17} />
                          Konsultasikan gejala yang mengkhawatirkan.
                        </div>
                      </div>

                      <button
                        className="lb-text-button"
                        onClick={() => navigate('catatan')}
                      >
                        Buka catatan MPASI
                        <ArrowRight size={15} />
                      </button>

                    </section>

                  </div>

                </>

              )}


              {/* ======================================
                  PROFIL BAYI
              ====================================== */}

              {activePage === 'profil' && (

                <>

                  <PageHeading
                    eyebrow="RUANG KELUARGA"
                    title="Profil si kecil"
                    description="Kelola profil dan informasi dasar setiap anak dalam keluarga."
                    action={
                      <button
                        className="lb-button lb-button-primary"
                        onClick={() => {
                          setProfileFormError('')
                          setBabyFormOpen(true)
                        }}
                      >
                        <Plus size={17} />
                        Tambah profil
                      </button>
                    }
                  />


                  <div className="lb-profile-overview">

                    <div>
                      <span className="lb-eyebrow">
                        PROFIL TERSIMPAN
                      </span>

                      <h2>
                        {babyProfiles.length} profil keluarga
                      </h2>

                      <p>
                        Pilih profil untuk menggunakan data pada catatan
                        dan pencarian kandidat pangan.
                      </p>
                    </div>

                    {activeBaby && (
                      <div className="lb-selected-profile">
                        <span>Profil aktif</span>
                        <strong>{activeBaby.nickname}</strong>
                      </div>
                    )}

                  </div>


                  {babyLoading ? (

                    <div className="lb-panel lb-loading">
                      <LoaderCircle size={22} className="lb-spin" />
                      Memuat profil bayi...
                    </div>

                  ) : babyError ? (

                    <div className="lb-error-box">
                      <CircleAlert size={20} />
                      <div>
                        <strong>Profil belum dapat dimuat</strong>
                        <p>{babyError}</p>

                        <button
                          className="lb-button lb-button-outline"
                          onClick={loadBabyProfiles}
                        >
                          <RefreshCw size={15} />
                          Coba lagi
                        </button>
                      </div>
                    </div>

                  ) : babyProfiles.length === 0 ? (

                    <div className="lb-panel">
                      <EmptyState
                        icon={Baby}
                        title="Belum ada profil si kecil"
                        description="Tambahkan profil terlebih dahulu agar pencatatan MPASI dapat dimulai."
                        action={
                          <button
                            className="lb-button lb-button-primary"
                            onClick={() => setBabyFormOpen(true)}
                          >
                            <Plus size={16} />
                            Buat profil pertama
                          </button>
                        }
                      />
                    </div>

                  ) : (

                    <div className="lb-baby-grid">

                      {babyProfiles.map(profile => {

                        const isSelected =
                          String(profile.baby_id) === String(selectedBabyId)

                        return (

                          <motion.button
                            type="button"
                            className={`lb-baby-card ${isSelected ? 'selected' : ''}`}
                            key={profile.baby_id}
                            onClick={() =>
                              chooseProfile(String(profile.baby_id))
                            }
                            whileHover={{ y: -4 }}
                            whileTap={{ scale: 0.985 }}
                          >

                            <div className="lb-baby-card-top">

                              <div className="lb-baby-avatar">
                                {getInitials(profile.nickname)}
                              </div>

                              {isSelected && (
                                <span className="lb-active-tag">
                                  <CheckCircle2 size={13} />
                                  Profil aktif
                                </span>
                              )}

                            </div>

                            <div className="lb-baby-card-info">

                              <h3>{profile.nickname}</h3>

                              <p>
                                {getAgeLabel(profile.birth_date)}
                              </p>

                            </div>

                            <div className="lb-baby-card-detail">
                              <span>
                                <CalendarDays size={14} />
                                Lahir {formatDate(profile.birth_date)}
                              </span>

                              <ArrowUpRight size={18} />

                            </div>

                          </motion.button>

                        )
                      })}

                    </div>

                  )}


                  <div className="lb-info-strip">
                    <Info size={18} />
                    <p>
                      Pastikan informasi tanggal lahir sesuai dengan data
                      yang benar. Profil digunakan untuk menghubungkan
                      riwayat pengenalan pangan setiap anak.
                    </p>
                  </div>

                </>

              )}


              {/* ======================================
                  EKSPLORASI PANGAN
              ====================================== */}

              {activePage === 'pangan' && (

                <>

                  <PageHeading
                    eyebrow="FOOD LIBRARY"
                    title="Kenali bahan pangan"
                    description="Jelajahi data komoditas dan informasi komposisi pangan."
                  />


                  {selectedFood ? (

                    <>

                      <button
                        className="lb-back-button"
                        onClick={() => {
                          setSelectedFood(null)
                          setFoodComposition(null)
                          setCompositionError('')
                        }}
                      >
                        <ChevronLeft size={17} />
                        Kembali ke eksplorasi pangan
                      </button>


                      <div className="lb-food-detail-header">

                        <div className="lb-food-detail-icon">
                          {getFoodEmoji(selectedFood)}
                        </div>

                        <div>
                          <span className="lb-eyebrow">
                            DETAIL BAHAN PANGAN
                          </span>

                          <h2>{selectedFood}</h2>

                          <p>
                            Informasi komposisi berdasarkan data sumber pangan.
                          </p>
                        </div>

                      </div>


                      {compositionLoading ? (

                        <div className="lb-panel lb-loading">
                          <LoaderCircle size={22} className="lb-spin" />
                          Memuat komposisi pangan...
                        </div>

                      ) : compositionError ? (

                        <div className="lb-error-box">
                          <CircleAlert size={20} />
                          <div>
                            <strong>Komposisi belum dapat dimuat</strong>
                            <p>{compositionError}</p>

                            <button
                              className="lb-button lb-button-outline"
                              onClick={() => fetchFoodComposition(selectedFood)}
                            >
                              Coba lagi
                            </button>
                          </div>
                        </div>

                      ) : foodComposition ? (

                        <div className="lb-panel lb-composition-panel">

                          <div className="lb-panel-heading">
                            <div>
                              <span className="lb-eyebrow">
                                INFORMASI GIZI
                              </span>

                              <h2>Komposisi pangan</h2>
                            </div>

                            <span className="lb-data-count">
                              {foodComposition.total_parameters || 0} parameter
                            </span>
                          </div>


                          {[
                            'Proksimat',
                            'Mineral',
                            'Asam Amino*',
                            'Asam Lemak**',
                          ].map(section => {

                            const rows = Array.isArray(foodComposition.data)
                              ? foodComposition.data.filter(
                                  item => item.section === section
                                )
                              : []

                            if (!rows.length) return null

                            return (

                              <div
                                className="lb-composition-section"
                                key={section}
                              >

                                <h3>{section}</h3>

                                <div className="lb-composition-table">

                                  {rows.map((item, index) => (

                                    <div
                                      className="lb-composition-row"
                                      key={`${section}-${index}`}
                                    >

                                      <span>{item.parameter}</span>

                                      <strong>
                                        {item.value_numeric !== null &&
                                        item.value_numeric !== undefined
                                          ? `${item.value_raw} ${item.unit || ''}`
                                          : 'Tidak tersedia di sumber'}
                                      </strong>

                                    </div>

                                  ))}

                                </div>

                              </div>

                            )
                          })}


                          <div className="lb-info-strip">
                            <Info size={18} />

                            <p>
                              Data komposisi merupakan informasi pangan.
                              Nilai gizi tidak digunakan sebagai penentu
                              keamanan, alergi, atau kelayakan pangan untuk bayi.
                            </p>
                          </div>

                        </div>

                      ) : null}

                    </>

                  ) : (

                    <>

                      <section className="lb-food-search-panel">

                        <div>
                          <span className="lb-eyebrow">
                            FOOD DISCOVERY
                          </span>

                          <h2>
                            Cari bahan pangan favoritmu.
                          </h2>

                          <p>
                            Ketik nama bahan pangan untuk melihat informasi
                            komposisinya.
                          </p>
                        </div>


                        <div className="lb-search-field">
                          <Search size={20} />

                          <input
                            type="search"
                            value={foodSearch}
                            onChange={event =>
                              setFoodSearch(event.target.value)
                            }
                            placeholder="Contoh: apel, ikan, ayam..."
                            aria-label="Cari bahan pangan"
                          />

                          {foodSearch && (
                            <button
                              type="button"
                              onClick={() => setFoodSearch('')}
                              aria-label="Hapus pencarian"
                            >
                              <X size={17} />
                            </button>
                          )}

                        </div>

                      </section>


                      <div className="lb-food-list-heading">

                        <div>
                          <h2>Daftar bahan pangan</h2>

                          <p>
                            Menampilkan {filteredFoods.length} dari {foods.length} bahan.
                          </p>
                        </div>

                        <span className="lb-data-count">
                          {foods.length} komoditas
                        </span>

                      </div>


                      {foodLoading ? (

                        <div className="lb-panel lb-loading">
                          <LoaderCircle size={22} className="lb-spin" />
                          Memuat data pangan...
                        </div>

                      ) : foodError ? (

                        <div className="lb-error-box">
                          <CircleAlert size={20} />
                          <div>
                            <strong>Data pangan belum tersedia</strong>
                            <p>{foodError}</p>

                            <button
                              className="lb-button lb-button-outline"
                              onClick={loadFoods}
                            >
                              Coba lagi
                            </button>
                          </div>
                        </div>

                      ) : filteredFoods.length ? (

                        <div className="lb-food-grid">

                          {filteredFoods.map((food, index) => (

                            <motion.button
                              type="button"
                              className="lb-food-card"
                              key={`${food}-${index}`}
                              onClick={() => fetchFoodComposition(food)}
                              whileHover={{ y: -4 }}
                              whileTap={{ scale: 0.985 }}
                            >

                              <div className="lb-food-card-icon">
                                {getFoodEmoji(food)}
                              </div>

                              <div className="lb-food-card-info">
                                <h3>{food}</h3>
                                <span>Data komoditas pangan</span>
                              </div>

                              <ArrowUpRight
                                size={19}
                                className="lb-food-card-arrow"
                              />

                            </motion.button>

                          ))}

                        </div>

                      ) : (

                        <EmptyState
                          icon={Search}
                          title="Bahan pangan tidak ditemukan"
                          description="Coba gunakan kata kunci yang lebih sederhana."
                        />

                      )}

                    </>

                  )}

                </>

              )}


              {/* ======================================
                  CATATAN MPASI
              ====================================== */}

              {activePage === 'catatan' && (

                <>

                  <PageHeading
                    eyebrow="FOOD JOURNAL"
                    title="Catatan MPASI"
                    description="Simpan setiap pengenalan pangan dan respons yang diamati."
                  />


                  {babyProfiles.length === 0 ? (

                    <div className="lb-panel">
                      <EmptyState
                        icon={Baby}
                        title="Profil bayi diperlukan"
                        description="Tambahkan profil si kecil terlebih dahulu sebelum membuat catatan MPASI."
                        action={
                          <button
                            className="lb-button lb-button-primary"
                            onClick={() => navigate('profil')}
                          >
                            Buat profil bayi
                            <ArrowRight size={16} />
                          </button>
                        }
                      />
                    </div>

                  ) : (

                    <>

                      <div className="lb-journal-toolbar">

                        <div className="lb-journal-select">

                          <label htmlFor="journalBaby">
                            Catatan untuk
                          </label>

                          <div className="lb-select-wrap">
                            <Baby size={18} />

                            <select
                              disabled={saving}
                              id="journalBaby"
                              value={selectedBabyId}
                              onChange={event => {
                                chooseProfile(event.target.value)
                                setSelectedIntroductionId('')
                                setIntroductionMessage('')
                                setResponseMessage('')
                                setResponseError('')
                              }}
                            >
                              {babyProfiles.map(profile => (
                                <option
                                  key={profile.baby_id}
                                  value={profile.baby_id}
                                >
                                  {profile.nickname}
                                </option>
                              ))}
                            </select>

                            <ChevronDown size={16} />
                          </div>

                        </div>

                        {activeBaby && (
                          <div className="lb-journal-baby-info">
                            <span className="lb-baby-avatar small">
                              {getInitials(activeBaby.nickname)}
                            </span>

                            <div>
                              <strong>{activeBaby.nickname}</strong>
                              <span>{getAgeLabel(activeBaby.birth_date)}</span>
                            </div>
                          </div>
                        )}

                      </div>


                      <div className="lb-journal-layout">

                        {/* FORM PENGENALAN */}

                        <section className="lb-panel lb-journal-form-panel">

                          <div className="lb-panel-heading">
                            <div>
                              <span className="lb-eyebrow">
                                CATATAN BARU
                              </span>

                              <h2>Kenalkan pangan</h2>

                              <p>
                                Isi informasi pangan yang baru dicoba.
                              </p>
                            </div>

                            <div className="lb-panel-icon peach">
                              <NotebookPen size={21} />
                            </div>
                          </div>


                          <form
                            className="lb-form"
                            onSubmit={handleSaveIntroduction}
                          >

                            <div className="lb-form-group">
                              <label htmlFor="journalFood">
                                Bahan pangan
                              </label>

                              <select
                                id="journalFood"
                                value={selectedFoodId}
                                onChange={event =>
                                  setSelectedFoodId(event.target.value)
                                }
                                required
                              >
                                <option value="">
                                  Pilih bahan pangan
                                </option>

                                {foodItems.map(food => (
                                  <option
                                    key={food.food_id}
                                    value={food.food_id}
                                  >
                                    {food.name}
                                  </option>
                                ))}
                              </select>
                            </div>


                            <div className="lb-form-group">
                              <label htmlFor="introductionDate">
                                Tanggal pengenalan
                              </label>

                              <input
                                id="introductionDate"
                                type="date"
                                value={introductionDate}
                                onChange={event =>
                                  setIntroductionDate(event.target.value)
                                }
                                required
                              />
                            </div>


                            <div className="lb-form-group">
                              <label htmlFor="introductionNotes">
                                Catatan tambahan
                                <span>Opsional</span>
                              </label>

                              <textarea
                                id="introductionNotes"
                                value={introductionNotes}
                                onChange={event =>
                                  setIntroductionNotes(event.target.value)
                                }
                                placeholder="Contoh: Diberikan saat makan siang..."
                                rows={4}
                              />
                            </div>


                            <button
                              type="submit"
                              className="lb-button lb-button-primary lb-button-full"
                              disabled={
                                loadingIntroduction ||
                                !selectedBabyId ||
                                !selectedFoodId ||
                                !introductionDate
                              }
                            >
                              {loadingIntroduction ? (
                                <>
                                  <LoaderCircle className="lb-spin" size={17} />
                                  Menyimpan...
                                </>
                              ) : (
                                <>
                                  <Plus size={17} />
                                  Simpan pengenalan
                                </>
                              )}
                            </button>

                          </form>


                          {introductionMessage && (
                            <div className="lb-success-message">
                              <CheckCircle2 size={17} />
                              {introductionMessage}
                            </div>
                          )}

                          {introductionError && (
                            <div className="lb-inline-error">
                              {introductionError}
                            </div>
                          )}

                        </section>


                        {/* TIMELINE RIWAYAT */}

                        <section className="lb-panel lb-timeline-panel">

                          <div className="lb-panel-heading">
                            <div>
                              <span className="lb-eyebrow">
                                FOOD HISTORY
                              </span>

                              <h2>Perjalanan pangan</h2>

                              <p>
                                Riwayat pengenalan untuk {activeBaby?.nickname}. Label otomatis merangkum pengamatan orang tua dan tidak memastikan diagnosis alergi.
                              </p>
                            </div>

                            <span className="lb-data-count">
                              {foodIntroductions.length} catatan
                            </span>
                          </div>


                          {loadingIntroductions ? (

                            <div className="lb-loading">
                              <LoaderCircle className="lb-spin" size={20} />
                              Memuat riwayat...
                            </div>

                          ) : introductionError ? (

                            <div className="lb-inline-error">
                              {introductionError}
                            </div>

                          ) : foodIntroductions.length === 0 ? (

                            <EmptyState
                              icon={BookOpen}
                              title="Belum ada perjalanan pangan"
                              description="Catatan pertama akan muncul di sini setelah disimpan."
                            />

                          ) : (

                            <div className="lb-timeline">

                              {foodIntroductions.map(item => {

                                const responses = Array.isArray(item.responses)
                                  ? item.responses
                                  : []

                                const foodName =
                                  item.food_name ||
                                  foodItems.find(
                                    food =>
                                      String(food.food_id) === String(item.food_id)
                                  )?.name ||
                                  `Pangan #${item.food_id}`

                                const isResponseOpen =
                                  selectedIntroductionId ===
                                  String(item.introduction_id)

                                return (

                                  <article
                                    className="lb-timeline-entry"
                                    key={item.introduction_id}
                                  >

                                    <div className="lb-timeline-marker">
                                      <span>
                                        {getFoodEmoji(foodName)}
                                      </span>
                                    </div>


                                    <div className="lb-introduction-card">

                                      <div className="lb-introduction-header">

                                        <div>
                                          <span className="lb-introduction-date">
                                            {formatDate(item.introduction_date)}
                                          </span>

                                          <h3>{foodName}</h3>
                                        </div>

                                        <span className="lb-response-count">
                                          {responses.length ? `${responses.length} respons` : 'Menunggu respons'}
                                        </span>

                                      </div>


                                      {item.notes && (
                                        <p className="lb-introduction-note">
                                          {item.notes}
                                        </p>
                                      )}


                                      {responses.length > 0 && (

                                        <div className="lb-response-list">

                                          {responses.map(response => (

                                            <div
                                              className="lb-response-item"
                                              key={response.response_id}
                                            >

                                              <div className="lb-response-heading">
                                                <strong>
                                                  {response.observed_response}
                                                </strong>

                                                <ObservationBadge status={response.observation_status} />
                                              </div>

                                              <div className="lb-response-meta">

                                                {response.symptom_category && (
                                                  <span>
                                                    {response.symptom_category.replaceAll('_', ' ')}
                                                  </span>
                                                )}

                                                {response.severity && (
                                                  <span>
                                                    {response.severity}
                                                  </span>
                                                )}

                                                {response.onset_minutes != null && (
                                                  <span>
                                                    {response.onset_minutes} menit
                                                  </span>
                                                )}

                                              </div>

                                              {response.caregiver_notes && (
                                                <p>
                                                  {response.caregiver_notes}
                                                </p>
                                              )}

                                            </div>

                                          ))}

                                        </div>

                                      )}


                                      <button
                                        type="button"
                                        className="lb-add-response"
                                        onClick={() => {
                                          setSelectedIntroductionId(
                                            isResponseOpen
                                              ? ''
                                              : String(item.introduction_id)
                                          )

                                          setObservedResponse('')
                                          setCaregiverNotes('')
                                          setSymptomCategory('')
                                          setOnsetMinutes('')
                                          setSeverity('')
                                          setActionTaken('')
                                          setResponseMessage('')
                                          setResponseError('')
                                        }}
                                      >
                                        {isResponseOpen ? (
                                          <>
                                            <X size={15} />
                                            Tutup formulir
                                          </>
                                        ) : (
                                          <>
                                            <Plus size={15} />
                                            Tambah respons pengamatan
                                          </>
                                        )}
                                      </button>


                                      {isResponseOpen && (

                                        <form
                                          className="lb-response-form"
                                          onSubmit={handleSaveResponse}
                                        >

                                          <div className="lb-response-form-heading">
                                            <h4>Respons pengamatan</h4>

                                            <p>
                                              Jika anak sedang sesak napas, tersedak hingga sulit bernapas, atau tidak merespons, segera cari pertolongan darurat. Jangan menunggu pengisian formulir.
                                            </p>
                                          </div>


                                          <div className="lb-form-group">
                                            <label>Respons yang diamati</label>

                                            <input
                                              value={observedResponse}
                                              onChange={event =>
                                                setObservedResponse(event.target.value)
                                              }
                                              placeholder="Contoh: Muncul ruam atau Tidak ada reaksi"
                                              required
                                            />
                                          </div>


                                          <div className="lb-form-group">
                                            <label>Catatan pengasuh</label>

                                            <textarea
                                              rows={3}
                                              value={caregiverNotes}
                                              onChange={event =>
                                                setCaregiverNotes(event.target.value)
                                              }
                                              placeholder="Tuliskan pengamatan tambahan..."
                                            />
                                          </div>


                                          <div className="lb-form-two-columns">

                                            <div className="lb-form-group">
                                              <label>Kategori pengamatan</label>

                                              <select
                                                value={symptomCategory}
                                                onChange={event =>
                                                  setSymptomCategory(event.target.value)
                                                }
                                              >
                                                <option value="">
                                                  Tidak dipilih
                                                </option>

                                                <option value="perubahan_kulit">
                                                  Perubahan kulit
                                                </option>

                                                <option value="perubahan_pencernaan">
                                                  Perubahan pencernaan
                                                </option>

                                                <option value="perubahan_pernapasan">
                                                  Perubahan pernapasan
                                                </option>

                                                <option value="perubahan_perilaku">
                                                  Perubahan perilaku
                                                </option>

                                                <option value="lainnya">
                                                  Lainnya
                                                </option>
                                              </select>
                                            </div>


                                            <div className="lb-form-group">
                                              <label>Waktu kemunculan</label>

                                              <input
                                                type="number"
                                                min="0"
                                                value={onsetMinutes}
                                                onChange={event =>
                                                  setOnsetMinutes(event.target.value)
                                                }
                                                placeholder="Menit"
                                              />
                                            </div>

                                          </div>


                                          <div className="lb-form-group">
                                            <label>Tingkat keparahan yang diamati</label>

                                            <select
                                              value={severity}
                                              onChange={event =>
                                                setSeverity(event.target.value)
                                              }
                                            >
                                              <option value="">
                                                Tidak diketahui / belum dicatat
                                              </option>

                                              <option value="ringan">Ringan</option>
                                              <option value="sedang">Sedang</option>
                                              <option value="berat">Berat</option>
                                              <option value="tidak_diketahui">
                                                Tidak diketahui
                                              </option>
                                            </select>
                                          </div>


                                          <div className="lb-form-group">
                                            <label>Tindakan pengasuh</label>

                                            <textarea
                                              rows={2}
                                              value={actionTaken}
                                              onChange={event =>
                                                setActionTaken(event.target.value)
                                              }
                                              placeholder="Tindakan yang dilakukan..."
                                            />
                                          </div>


                                          <button
                                            type="submit"
                                            className="lb-button lb-button-primary"
                                            disabled={
                                              loadingResponse ||
                                              !observedResponse.trim()
                                            }
                                          >
                                            {loadingResponse
                                              ? 'Menyimpan...'
                                              : 'Simpan respons'}
                                          </button>


                                          {responseMessage && (
                                            <div className="lb-success-message">
                                              {responseMessage}
                                            </div>
                                          )}

                                          {responseError && (
                                            <div className="lb-inline-error">
                                              {responseError}
                                            </div>
                                          )}

                                        </form>

                                      )}

                                    </div>

                                  </article>

                                )
                              })}

                            </div>

                          )}

                        </section>

                      </div>


                      <div className="lb-info-strip">
                        <ShieldCheck size={18} />

                        <p>
                          Respons yang dicatat merupakan pengamatan pengasuh.
                          Data ini tidak dapat digunakan sebagai diagnosis
                          alergi atau kondisi medis.
                        </p>
                      </div>

                    </>

                  )}

                </>

              )}


              {/* ======================================
                  PENCARIAN KANDIDAT
              ====================================== */}

              {activePage === 'pencarian' && (

                <>

                  <PageHeading
                    eyebrow="FOOD DISCOVERY"
                    title="Cari kandidat pangan"
                    description="Temukan kandidat berdasarkan kemiripan informasi dan riwayat pangan."
                  />


                  {babyProfiles.length === 0 ? (

                    <div className="lb-panel">
                      <EmptyState
                        icon={Baby}
                        title="Profil bayi belum tersedia"
                        description="Pilih atau buat profil bayi sebelum melakukan pencarian."
                        action={
                          <button
                            className="lb-button lb-button-primary"
                            onClick={() => navigate('profil')}
                          >
                            Buka profil bayi
                          </button>
                        }
                      />
                    </div>

                  ) : (

                    <>

                      <section className="lb-candidate-search-panel">

                        <div className="lb-search-panel-copy">
                          <span className="lb-eyebrow">
                            PERSONALIZED FOOD SEARCH
                          </span>

                          <h2>
                            Apa yang ingin Bunda cari?
                          </h2>

                          <p>
                            Masukkan nama atau kelompok pangan untuk
                            melihat kandidat yang tersedia.
                          </p>
                        </div>


                        <div className="lb-form-group">
                          <label htmlFor="candidateBaby">
                            Profil bayi
                          </label>

                          <select
                            disabled={saving}
                            id="candidateBaby"
                            value={selectedBabyId}
                            onChange={event => {
                              chooseProfile(event.target.value)
                            }}
                          >
                            {babyProfiles.map(profile => (
                              <option
                                key={profile.baby_id}
                                value={profile.baby_id}
                              >
                                {profile.nickname}
                              </option>
                            ))}
                          </select>
                        </div>


                        <AgeGuide baby={activeBaby} />
                        {inRange && !urgent && !canSearch && (
                          <p role="status">{saving || loadingIntroductions ? 'Memeriksa riwayat…' : 'Riwayat belum tersedia. Muat ulang halaman untuk mencoba lagi.'}</p>
                        )}
                        {inRange && history?.length > 0 && (
                          <div className="lb-history-status">
                            <strong>Catatan {activeBaby.nickname}</strong>
                            {history.map(row => (
                              <p key={row.food_id}>{row.food_name} · {{
                                tercatat_tanpa_reaksi: 'Tercatat tanpa reaksi',
                                tanda_bahaya_darurat: 'Tanda bahaya',
                                perlu_ditinjau: 'Ada catatan gejala atau kekhawatiran. Tinjau bersama dokter sebelum mencoba lagi.',
                                belum_ada_respons: 'Belum ada respons. Lengkapi Catatan MPASI.',
                              }[row.status] || 'Respons belum jelas. Periksa Catatan MPASI.'}</p>
                            ))}
                          </div>
                        )}
                        {canSearch && tolerated.length > 0 && (
                          <button className="lb-button lb-button-primary" disabled={loadingSearch} onClick={() => handleSearch(true)}>
                            <Sparkles size={16} /> Rekomendasi untuk {activeBaby.nickname}
                          </button>
                        )}

                        {canSearch && (
                          <div className="lb-candidate-input-row">

                            <div className="lb-search-field">
                              <Search size={20} />

                              <input
                                value={candidateSearch}
                                onChange={event => { clearSearch(); setCandidateSearch(event.target.value) }}
                                onKeyDown={event => {
                                  if (event.key === 'Enter') handleSearch()
                                }}
                                placeholder="Contoh: ikan, sayuran, sumber protein..."
                                aria-label="Cari kandidat pangan"
                              />

                              {candidateSearch && (
                                <button
                                  onClick={() => { clearSearch(); setCandidateSearch('') }}
                                  aria-label="Hapus pencarian"
                                >
                                  <X size={16} />
                                </button>
                              )}

                            </div>


                            <button
                              className="lb-button lb-button-primary"
                              onClick={() => handleSearch()}
                              disabled={
                                loadingSearch ||
                                !candidateSearch.trim() ||
                                !selectedBabyId
                              }
                            >
                              {loadingSearch ? (
                                <LoaderCircle className="lb-spin" size={17} />
                              ) : (
                                <Search size={17} />
                              )}

                              Cari kandidat
                            </button>

                          </div>
                        )}

                      </section>


                      {searchError && (
                        <div className="lb-error-box">
                          <CircleAlert size={20} />
                          <p>{searchError}</p>
                        </div>
                      )}


                      {loadingSearch && (
                        <div className="lb-panel lb-loading">
                          <LoaderCircle className="lb-spin" size={22} />
                          Sedang mencari kandidat pangan...
                        </div>
                      )}


                      {canSearch && hasSearched && !loadingSearch && !searchError && (

                        <div className="lb-results-area">

                          <div className="lb-results-heading">
                            <div>
                              <span className="lb-eyebrow">
                                HASIL PENCARIAN
                              </span>

                              <h2>
                                {searchResults.length} kandidat ditemukan
                              </h2>

                              <p>
                                Untuk profil {activeBaby?.nickname || 'bayi'}. Kemiripan gizi tidak menunjukkan risiko alergi.
                              </p>
                            </div>

                            <button
                              className="lb-text-button"
                              onClick={() => handleSearch(!candidateSearch.trim())}
                            >
                              <RefreshCw size={15} />
                              Cari ulang
                            </button>
                          </div>


                          <div className="lb-result-summary">

                            <div>
                              <strong>{recommendedCandidates.length}</strong>
                              <span>Dapat dipertimbangkan</span>
                            </div>

                            <div>
                              <strong>{tolerated.length}</strong>
                              <span>Tercatat tanpa reaksi</span>
                            </div>

                            <div>
                              <strong>{warningCandidates.length}</strong>
                              <span>Peringatan</span>
                            </div>

                          </div>


                          {recommendedCandidates.length > 0 && (

                            <section className="lb-candidate-section">

                              <div className="lb-candidate-section-heading">
                                <div>
                                  <span className="lb-section-mark green">
                                    <CheckCircle2 size={17} />
                                  </span>

                                  <div>
                                    <h3>Kandidat untuk dipertimbangkan</h3>
                                    <p>
                                      Kandidat yang memenuhi kriteria sistem.
                                    </p>
                                  </div>
                                </div>
                              </div>


                              <div className="lb-candidate-grid">
                                {recommendedCandidates.map(item => (
                                  <CandidateCard
                                    key={item.food_id}
                                    item={item}
                                    kind="recommended"
                                  />
                                ))}
                              </div>

                            </section>

                          )}


                          {warningCandidates.length > 0 && (

                            <section className="lb-candidate-section">

                              <div className="lb-candidate-section-heading">
                                <div>
                                  <span className="lb-section-mark red">
                                    <CircleAlert size={17} />
                                  </span>

                                  <div>
                                    <h3>Kandidat dengan peringatan</h3>
                                    <p>
                                      Kandidat tidak direkomendasikan oleh
                                      pemeriksaan sistem.
                                    </p>
                                  </div>
                                </div>
                              </div>


                              <div className="lb-candidate-grid">
                                {warningCandidates.map(item => (
                                  <CandidateCard
                                    key={item.food_id}
                                    item={item}
                                    kind="warning"
                                  />
                                ))}
                              </div>

                            </section>

                          )}


                          {searchResults.length === 0 && (

                            <EmptyState
                              icon={Search}
                              title="Belum ada kandidat"
                              description={recommendationMessage || "Coba kata kunci lain atau periksa kembali riwayat pangan bayi."}
                            />

                          )}


                          <div className="lb-info-strip">
                            <ShieldCheck size={18} />

                            <p>
                              Skor kemiripan komposisi bukan probabilitas
                              keamanan. Kemiripan gizi juga bukan bukti
                              alergi silang. Seluruh catatan merupakan
                              informasi pendukung, bukan diagnosis medis.
                            </p>
                          </div>

                        </div>

                      )}

                    </>

                  )}

                </>

              )}


              {/* ======================================
                  CHATBOT
              ====================================== */}

              {activePage === 'chatbot' && (

                <>

                  <PageHeading
                    eyebrow="LITTLEBITES ASSISTANT"
                    title="Teman bertanya, Bunda."
                    description="Dapatkan informasi seputar MPASI melalui asisten LITTLEBITES."
                  />


                  <div className="lb-chat-layout">

                    <aside className="lb-chat-intro">

                      <div className="lb-chat-avatar">
                        <MessageCircle size={26} />
                      </div>

                      <span className="lb-eyebrow">
                        YOUR MPASI COMPANION
                      </span>

                      <h2>
                        Ada yang ingin Bunda ketahui?
                      </h2>

                      <p>
                        Sampaikan pertanyaan seputar pengenalan pangan,
                        informasi MPASI, dan pencatatan makanan si kecil.
                      </p>


                      <div className="lb-chat-guidelines">

                        <div>
                          <CheckCircle2 size={17} />
                          Gunakan pertanyaan yang jelas.
                        </div>

                        <div>
                          <CheckCircle2 size={17} />
                          Periksa kembali informasi penting.
                        </div>

                        <div>
                          <ShieldCheck size={17} />
                          Bukan pengganti konsultasi tenaga kesehatan.
                        </div>

                      </div>

                    </aside>


                    <section className="lb-chat-content">
                      <ChatBot />
                    </section>

                  </div>

                </>

              )}

            </motion.div>

          </AnimatePresence>

        </div>


        {/* FOOTER */}

        <footer className="lb-footer">
          <span>LITTLEBITES © 2026</span>
          <span>Small bites, meaningful growth.</span>
        </footer>

      </main>


      {/* MOBILE BOTTOM NAVIGATION */}

      <nav className="lb-mobile-nav">

        {[
          { id: 'dashboard', label: 'Beranda', icon: Home },
          { id: 'profil', label: 'Profil', icon: Baby },
          { id: 'catatan', label: 'Catatan', icon: NotebookPen },
          { id: 'pangan', label: 'Pangan', icon: Apple },
        ].map(item => {

          const Icon = item.icon
          const isActive = activePage === item.id

          return (
            <button
              key={item.id}
              className={isActive ? 'active' : ''}
              onClick={() => navigate(item.id)}
            >
              <Icon size={20} />
              <span>{item.label}</span>
            </button>
          )
        })}


        <button
          className={
            mobileMoreOpen ||
            ['pencarian', 'chatbot'].includes(activePage)
              ? 'active'
              : ''
          }
          onClick={() => setMobileMoreOpen(value => !value)}
        >
          <MoreHorizontal size={21} />
          <span>Lainnya</span>
        </button>

      </nav>


      {/* MOBILE MORE MENU */}

      <AnimatePresence>

        {mobileMoreOpen && (

          <motion.div
            className="lb-mobile-more"
            initial={{ opacity: 0, y: 12 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: 12 }}
          >

            <button onClick={() => navigate('pencarian')}>
              <Search size={19} />
              Pencarian Kandidat
            </button>

            <button onClick={() => navigate('chatbot')}>
              <MessageCircle size={19} />
              Chatbot MPASI
            </button>

          </motion.div>

        )}

      </AnimatePresence>


      {/* ADD BABY PROFILE MODAL */}

      <AnimatePresence>

        {babyFormOpen && (

          <motion.div
            className="lb-modal-backdrop"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onMouseDown={event => {
              if (event.target === event.currentTarget) {
                setBabyFormOpen(false)
              }
            }}
          >

            <motion.div
              className="lb-modal"
              role="dialog"
              aria-modal="true"
              aria-labelledby="babyModalTitle"
              initial={{ opacity: 0, y: 18, scale: 0.98 }}
              animate={{ opacity: 1, y: 0, scale: 1 }}
              exit={{ opacity: 0, y: 10, scale: 0.98 }}
              transition={{ duration: 0.2 }}
            >

              <div className="lb-modal-header">

                <div>
                  <span className="lb-eyebrow">
                    PROFIL KELUARGA
                  </span>

                  <h2 id="babyModalTitle">
                    Tambahkan si kecil
                  </h2>

                  <p>
                    Lengkapi informasi dasar untuk memulai.
                  </p>
                </div>

                <button
                  type="button"
                  className="lb-icon-button"
                  onClick={() => setBabyFormOpen(false)}
                  aria-label="Tutup formulir"
                >
                  <X size={19} />
                </button>

              </div>


              <form
                className="lb-form"
                onSubmit={handleSaveProfile}
              >

                <div className="lb-form-group">
                  <label htmlFor="babyNickname">
                    Nama panggilan bayi
                  </label>

                  <input
                    id="babyNickname"
                    type="text"
                    value={babyNickname}
                    onChange={event =>
                      setBabyNickname(event.target.value)
                    }
                    placeholder="Contoh: Adik"
                    maxLength={80}
                    required
                  />
                </div>


                <div className="lb-form-group">
                  <label htmlFor="babyBirthDate">
                    Tanggal lahir
                  </label>

                  <input
                    id="babyBirthDate"
                    type="date"
                    value={babyBirthDate}
                    onChange={event =>
                      setBabyBirthDate(event.target.value)
                    }
                    required
                  />
                </div>


                {profileFormError && (
                  <div className="lb-inline-error">
                    {profileFormError}
                  </div>
                )}


                <div className="lb-modal-actions">

                  <button
                    type="button"
                    className="lb-button lb-button-ghost"
                    onClick={() => setBabyFormOpen(false)}
                  >
                    Batal
                  </button>

                  <button
                    type="submit"
                    className="lb-button lb-button-primary"
                    disabled={
                      profileSaving ||
                      !babyNickname.trim() ||
                      !babyBirthDate
                    }
                  >
                    {profileSaving ? (
                      <>
                        <LoaderCircle className="lb-spin" size={17} />
                        Menyimpan...
                      </>
                    ) : (
                      <>
                        <CheckCircle2 size={17} />
                        Simpan profil
                      </>
                    )}
                  </button>

                </div>

              </form>

            </motion.div>

          </motion.div>

        )}

      </AnimatePresence>

    </div>
  )
}
// =====================================================
// AUTHENTICATION SCREEN
// =====================================================

function AuthScreen({ onAuthenticated, initialMessage = '' }) {
  const [mode, setMode] = useState('login')
  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [confirmPassword, setConfirmPassword] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState(initialMessage)

  async function handleSubmit(event) {
    event.preventDefault()
    setError('')
    setNotice('')

    if (mode === 'register' && password !== confirmPassword) {
      setError('Konfirmasi password belum sama.')
      return
    }

    if (password.length < 8) {
      setError('Password harus terdiri dari minimal 8 karakter.')
      return
    }

    setLoading(true)

    try {
      if (mode === 'register') {
        await apiRequest('/users', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            name: name.trim(),
            email: email.trim().toLowerCase(),
            password,
          }),
        })
      }

      const session = await apiRequest('/auth/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          email: email.trim().toLowerCase(),
          password,
        }),
      })

      localStorage.setItem(AUTH_TOKEN_KEY, session.access_token)

      const currentUser = await apiRequest('/auth/me')
      onAuthenticated(currentUser)
    } catch (requestError) {
      setError(requestError.message || 'Autentikasi belum berhasil.')
    } finally {
      setLoading(false)
    }
  }

  function changeMode(nextMode) {
    setMode(nextMode)
    setError('')
    setNotice('')
    setPassword('')
    setConfirmPassword('')
  }

  return (
    <main className="lb-auth-page">
      <section className="lb-auth-story">
        <div className="lb-auth-brand">
          <span className="lb-brand-mark"><Leaf size={25} /></span>
          <span>
            <strong>LITTLEBITES</strong>
            <small>Little food, big stories.</small>
          </span>
        </div>

        <div className="lb-auth-story-copy">
          <span className="lb-eyebrow">A GENTLER MPASI JOURNEY</span>
          <h1>Setiap gigitan punya <em>cerita.</em></h1>
          <p>
            Catat perjalanan pengenalan pangan, kenali respons si kecil,
            dan simpan setiap perkembangannya dalam satu ruang keluarga.
          </p>

          <div className="lb-auth-benefits">
            <div><CheckCircle2 size={18} /> Profil dan riwayat MPASI terorganisasi</div>
            <div><CheckCircle2 size={18} /> Informasi pangan dan komposisi gizi</div>
            <div><CheckCircle2 size={18} /> Catatan respons untuk pemantauan keluarga</div>
          </div>
        </div>

        <div className="lb-auth-story-footer">
          <Heart size={15} fill="currentColor" />
          <span>Temani tumbuhnya, satu gigitan demi satu gigitan.</span>
        </div>
      </section>

      <section className="lb-auth-panel">
        <div className="lb-auth-card">
          <div className="lb-auth-card-heading">
            <span className="lb-eyebrow">
              {mode === 'login' ? 'WELCOME BACK' : 'JOIN THE FAMILY'}
            </span>
            <h2>{mode === 'login' ? 'Selamat datang kembali' : 'Buat akun keluarga'}</h2>
            <p>
              {mode === 'login'
                ? 'Masuk untuk melanjutkan perjalanan MPASI si kecil.'
                : 'Daftarkan akun untuk mulai mencatat perjalanan MPASI.'}
            </p>
          </div>

          {notice && <div className="lb-auth-notice">{notice}</div>}
          {error && <div className="lb-auth-error"><CircleAlert size={17} /> {error}</div>}

          <form className="lb-auth-form" onSubmit={handleSubmit}>
            {mode === 'register' && (
              <label className="lb-auth-field">
                <span>Nama lengkap</span>
                <input
                  type="text"
                  value={name}
                  onChange={event => setName(event.target.value)}
                  placeholder="Nama orang tua"
                  autoComplete="name"
                  maxLength={100}
                  required
                />
              </label>
            )}

            <label className="lb-auth-field">
              <span>Email</span>
              <input
                type="email"
                value={email}
                onChange={event => setEmail(event.target.value)}
                placeholder="nama@email.com"
                autoComplete="email"
                required
              />
            </label>

            <label className="lb-auth-field">
              <span>Password</span>
              <input
                type="password"
                value={password}
                onChange={event => setPassword(event.target.value)}
                placeholder="Minimal 8 karakter"
                autoComplete={mode === 'login' ? 'current-password' : 'new-password'}
                minLength={8}
                required
              />
            </label>

            {mode === 'register' && (
              <label className="lb-auth-field">
                <span>Konfirmasi password</span>
                <input
                  type="password"
                  value={confirmPassword}
                  onChange={event => setConfirmPassword(event.target.value)}
                  placeholder="Ulangi password"
                  autoComplete="new-password"
                  minLength={8}
                  required
                />
              </label>
            )}

            <button
              type="submit"
              className="lb-button lb-button-primary lb-auth-submit"
              disabled={loading}
            >
              {loading ? (
                <><LoaderCircle className="lb-spin" size={18} /> Memproses...</>
              ) : (
                <>{mode === 'login' ? 'Masuk ke LITTLEBITES' : 'Buat akun dan masuk'} <ArrowRight size={17} /></>
              )}
            </button>
          </form>

          <div className="lb-auth-switch">
            {mode === 'login' ? 'Belum memiliki akun?' : 'Sudah memiliki akun?'}
            <button
              type="button"
              onClick={() => changeMode(mode === 'login' ? 'register' : 'login')}
            >
              {mode === 'login' ? 'Daftar sekarang' : 'Masuk'}
            </button>
          </div>

          <p className="lb-auth-disclaimer">
            Catatan respons merupakan pengamatan pengasuh dan bukan diagnosis medis.
          </p>
        </div>
      </section>
    </main>
  )
}


// =====================================================
// ADMIN DASHBOARD
// =====================================================

function AdminDashboard({ user, onLogout }) {
  const [activePage, setActivePage] = useState('dashboard')
  const [dashboardData, setDashboardData] = useState(null)
  const [users, setUsers] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [search, setSearch] = useState('')
  const [selectedUserId, setSelectedUserId] = useState('')
  const [userDetail, setUserDetail] = useState(null)
  const [detailLoading, setDetailLoading] = useState(false)
  const [detailError, setDetailError] = useState('')

  const loadAdminData = useCallback(async () => {
    setLoading(true)
    setError('')

    try {
      const [overview, userList] = await Promise.all([
        apiRequest('/admin/dashboard'),
        apiRequest('/admin/users'),
      ])

      setDashboardData(overview)
      setUsers(readArray(userList, ['users', 'items']))
    } catch (requestError) {
      setError(requestError.message || 'Data administrator gagal dimuat.')
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    loadAdminData()
  }, [loadAdminData])

  async function openUserDetail(userId) {
    setSelectedUserId(String(userId))
    setActivePage('users')
    setDetailLoading(true)
    setDetailError('')
    setUserDetail(null)

    try {
      const detail = await apiRequest(`/admin/users/${userId}/detail`)
      setUserDetail(detail)
    } catch (requestError) {
      setDetailError(requestError.message || 'Detail pengguna gagal dimuat.')
    } finally {
      setDetailLoading(false)
    }
  }

  const summary = dashboardData?.dashboard || {}
  const filteredUsers = users.filter(item => {
    const term = search.trim().toLowerCase()
    return !term ||
      String(item.name || '').toLowerCase().includes(term) ||
      String(item.email || '').toLowerCase().includes(term)
  })

  const reviewLabels = {
    belum_ditinjau: 'Belum ditinjau',
    sudah_ditinjau: 'Sudah ditinjau',
    perlu_ditinjau: 'Perlu ditinjau',
    respons_belum_jelas: 'Respons belum jelas',
    belum_dikategorikan: 'Belum dikategorikan',
  }

  function statusLabel(status) {
    return reviewLabels[status] || status || 'Tidak tersedia'
  }

  function statusClass(status) {
    if (status === 'sudah_ditinjau') return 'is-reviewed'
    if (status === 'perlu_ditinjau') return 'is-warning'
    if (status === 'respons_belum_jelas') return 'is-unclear'
    return 'is-pending'
  }

  const statCards = [
    { label: 'Akun orang tua', value: summary.total_parent_accounts, icon: Users, note: 'Pengguna terdaftar' },
    { label: 'Profil bayi', value: summary.total_babies, icon: Baby, note: 'Profil keluarga' },
    { label: 'Catatan MPASI', value: summary.total_introductions, icon: ClipboardList, note: 'Pengenalan pangan' },
    { label: 'Respons tercatat', value: summary.total_responses, icon: Activity, note: 'Pengamatan pengasuh' },
  ]

  return (
    <div className="lb-admin-app">
      <aside className="lb-admin-sidebar">
        <div className="lb-brand lb-admin-brand">
          <div className="lb-brand-mark"><Leaf size={24} /></div>
          <div className="lb-brand-text">
            <strong>LITTLEBITES</strong>
            <span>Administrator space</span>
          </div>
        </div>

        <div className="lb-sidebar-label">ADMINISTRATOR</div>
        <nav className="lb-sidebar-nav">
          <button
            className={`lb-nav-item ${activePage === 'dashboard' ? 'active' : ''}`}
            onClick={() => setActivePage('dashboard')}
          >
            <LayoutDashboard size={19} /> <span>Dashboard</span>
          </button>
          <button
            className={`lb-nav-item ${activePage === 'users' ? 'active' : ''}`}
            onClick={() => setActivePage('users')}
          >
            <Users size={19} /> <span>Data pengguna</span>
          </button>
        </nav>

        <div className="lb-admin-sidebar-note">
          <div className="lb-help-icon"><ShieldCheck size={20} /></div>
          <strong>Pusat pemantauan</strong>
          <p>Kelola data pengguna dan tinjau ringkasan respons yang tercatat.</p>
        </div>
        <div className="lb-sidebar-footer">
          <span>Made with care</span><Heart size={12} fill="currentColor" />
        </div>
      </aside>

      <main className="lb-admin-main">
        <header className="lb-topbar lb-admin-topbar">
          <div className="lb-breadcrumb">
            <span>ADMINISTRATOR</span><ChevronRight size={14} />
            <strong>{activePage === 'dashboard' ? 'Dashboard' : 'Data pengguna'}</strong>
          </div>
          <div className="lb-topbar-right">
            <div className="lb-user-chip">
              <div className="lb-user-avatar"><ShieldCheck size={19} /></div>
              <div><strong>{user.name || 'Administrator'}</strong><span>Administrator</span></div>
            </div>
            <button type="button" className="lb-logout-button" onClick={onLogout}>
              <LogOut size={17} /><span>Keluar</span>
            </button>
          </div>
        </header>

        <nav className="lb-admin-mobile-nav">
          <button
            type="button"
            className={activePage === 'dashboard' ? 'active' : ''}
            onClick={() => setActivePage('dashboard')}
          >
            <LayoutDashboard size={17} /> Dashboard
          </button>
          <button
            type="button"
            className={activePage === 'users' ? 'active' : ''}
            onClick={() => setActivePage('users')}
          >
            <Users size={17} /> Data pengguna
          </button>
        </nav>

        <div className="lb-admin-content">
          {error && (
            <div className="lb-admin-error">
              <CircleAlert size={18} />
              <span>{error}</span>
              <button type="button" onClick={loadAdminData}>Coba lagi</button>
            </div>
          )}

          {activePage === 'dashboard' && (
            <>
              <div className="lb-page-heading lb-admin-heading">
                <div>
                  <span className="lb-eyebrow">OVERVIEW LITTLEBITES</span>
                  <h1>Dashboard <em>Administrator.</em></h1>
                  <p>Pantau aktivitas akun, profil bayi, dan catatan respons keluarga.</p>
                </div>
                <button type="button" className="lb-button lb-button-ghost" onClick={loadAdminData} disabled={loading}>
                  <RefreshCw size={16} className={loading ? 'lb-spin' : ''} /> Perbarui data
                </button>
              </div>

              {loading && !dashboardData ? (
                <div className="lb-admin-loading"><LoaderCircle className="lb-spin" size={25} /> Memuat ringkasan administrator...</div>
              ) : (
                <>
                  <div className="lb-admin-stat-grid">
                    {statCards.map(card => {
                      const Icon = card.icon
                      return (
                        <article className="lb-admin-stat-card" key={card.label}>
                          <div className="lb-admin-stat-icon"><Icon size={20} /></div>
                          <span>{card.label}</span>
                          <strong>{Number(card.value || 0).toLocaleString('id-ID')}</strong>
                          <small>{card.note}</small>
                        </article>
                      )
                    })}
                  </div>

                  <div className="lb-admin-highlight-row">
                    <div className="lb-admin-pending-card">
                      <div className="lb-admin-pending-icon"><CircleAlert size={21} /></div>
                      <div><span>Respons menunggu peninjauan</span><strong>{Number(summary.pending_reviews || 0).toLocaleString('id-ID')}</strong></div>
                      <small>Perlu diperiksa sesuai prosedur peninjauan.</small>
                    </div>
                    <div className="lb-admin-mini-card">
                      <span>Total bahan pangan</span>
                      <strong>{Number(summary.total_foods || 0).toLocaleString('id-ID')}</strong>
                      <small>Data pangan dalam sistem</small>
                    </div>
                    <div className="lb-admin-mini-card">
                      <span>Total akun</span>
                      <strong>{Number(summary.total_users || 0).toLocaleString('id-ID')}</strong>
                      <small>Termasuk administrator</small>
                    </div>
                  </div>

                  <div className="lb-admin-two-columns">
                    <section className="lb-admin-panel">
                      <div className="lb-admin-panel-heading">
                        <div><span className="lb-eyebrow">REVIEW STATUS</span><h2>Status peninjauan</h2></div>
                      </div>
                      {dashboardData?.review_summary?.length ? (
                        <div className="lb-admin-status-list">
                          {dashboardData.review_summary.map(item => (
                            <div className="lb-admin-status-row" key={item.status}>
                              <span className={`lb-status-pill ${statusClass(item.status)}`}>{statusLabel(item.status)}</span>
                              <strong>{item.total}</strong>
                            </div>
                          ))}
                        </div>
                      ) : <p className="lb-admin-empty-text">Belum ada data peninjauan.</p>}
                    </section>

                    <section className="lb-admin-panel">
                      <div className="lb-admin-panel-heading">
                        <div><span className="lb-eyebrow">RECENT ACCOUNTS</span><h2>Pengguna terbaru</h2></div>
                        <button type="button" className="lb-admin-text-button" onClick={() => setActivePage('users')}>Lihat semua <ArrowRight size={15} /></button>
                      </div>
                      {dashboardData?.latest_users?.length ? (
                        <div className="lb-admin-latest-users">
                          {dashboardData.latest_users.map(item => (
                            <button type="button" key={item.user_id} onClick={() => item.role === 'user' && openUserDetail(item.user_id)}>
                              <span className="lb-admin-user-avatar">{getInitials(item.name)}</span>
                              <span className="lb-admin-user-info"><strong>{item.name}</strong><small>{item.email}</small></span>
                              <span className={`lb-admin-role ${item.role === 'admin' ? 'is-admin' : ''}`}>{item.role === 'admin' ? 'Admin' : 'Orang tua'}</span>
                            </button>
                          ))}
                        </div>
                      ) : <p className="lb-admin-empty-text">Belum ada akun terdaftar.</p>}
                    </section>
                  </div>

                  <section className="lb-admin-panel lb-admin-recent-panel">
                    <div className="lb-admin-panel-heading">
                      <div><span className="lb-eyebrow">LATEST OBSERVATIONS</span><h2>Respons terbaru</h2></div>
                      <span className="lb-admin-panel-note">Maksimal 10 catatan terbaru</span>
                    </div>
                    {dashboardData?.recent_responses?.length ? (
                      <div className="lb-admin-table-wrap">
                        <table className="lb-admin-table">
                          <thead><tr><th>Orang tua</th><th>Bayi</th><th>Pangan</th><th>Respons</th><th>Status</th></tr></thead>
                          <tbody>
                            {dashboardData.recent_responses.map(item => (
                              <tr key={item.response_id}>
                                <td><strong>{item.parent_name}</strong><small>{item.parent_email}</small></td>
                                <td>{item.baby_name}</td>
                                <td>{item.food_name}</td>
                                <td className="lb-admin-response-cell">{item.observed_response}</td>
                                <td><span className={`lb-status-pill ${statusClass(item.review_status)}`}>{statusLabel(item.review_status)}</span></td>
                              </tr>
                            ))}
                          </tbody>
                        </table>
                      </div>
                    ) : <p className="lb-admin-empty-text">Belum ada respons pengamatan yang tercatat.</p>}
                  </section>

                  <p className="lb-admin-medical-note"><ShieldCheck size={16} /> {dashboardData?.note || 'Data respons merupakan catatan pengamatan pengasuh dan bukan diagnosis medis.'}</p>
                </>
              )}
            </>
          )}

          {activePage === 'users' && (
            <>
              <div className="lb-page-heading lb-admin-heading">
                <div>
                  <span className="lb-eyebrow">FAMILY ACCOUNTS</span>
                  <h1>Data <em>pengguna.</em></h1>
                  <p>Lihat akun orang tua, profil bayi, dan riwayat pengenalan pangan.</p>
                </div>
                <button type="button" className="lb-button lb-button-ghost" onClick={loadAdminData} disabled={loading}>
                  <RefreshCw size={16} className={loading ? 'lb-spin' : ''} /> Perbarui
                </button>
              </div>

              <div className="lb-admin-user-layout">
                <section className="lb-admin-panel lb-admin-user-list-panel">
                  <div className="lb-admin-panel-heading">
                    <div><span className="lb-eyebrow">REGISTERED PARENTS</span><h2>Daftar akun</h2></div>
                    <span className="lb-admin-count">{users.length}</span>
                  </div>
                  <label className="lb-admin-search">
                    <Search size={17} />
                    <input value={search} onChange={event => setSearch(event.target.value)} placeholder="Cari nama atau email..." />
                  </label>
                  <div className="lb-admin-user-list">
                    {loading && users.length === 0 ? (
                      <div className="lb-admin-list-empty"><LoaderCircle className="lb-spin" size={20} /> Memuat pengguna...</div>
                    ) : filteredUsers.length ? filteredUsers.map(item => (
                      <button
                        type="button"
                        key={item.user_id}
                        className={String(selectedUserId) === String(item.user_id) ? 'active' : ''}
                        onClick={() => openUserDetail(item.user_id)}
                      >
                        <span className="lb-admin-user-avatar">{getInitials(item.name)}</span>
                        <span className="lb-admin-user-info"><strong>{item.name}</strong><small>{item.email}</small></span>
                        <ChevronRight size={17} />
                      </button>
                    )) : <p className="lb-admin-list-empty">Pengguna tidak ditemukan.</p>}
                  </div>
                </section>

                <section className="lb-admin-panel lb-admin-user-detail-panel">
                  {!selectedUserId ? (
                    <div className="lb-admin-detail-placeholder">
                      <div className="lb-admin-detail-placeholder-icon"><Users size={27} /></div>
                      <h2>Pilih akun pengguna</h2>
                      <p>Pilih salah satu akun untuk melihat profil bayi dan riwayat MPASI.</p>
                    </div>
                  ) : detailLoading ? (
                    <div className="lb-admin-detail-placeholder"><LoaderCircle className="lb-spin" size={25} /><p>Memuat detail pengguna...</p></div>
                  ) : detailError ? (
                    <div className="lb-admin-detail-placeholder"><CircleAlert size={25} /><p>{detailError}</p></div>
                  ) : userDetail ? (
                    <>
                      <div className="lb-admin-detail-heading">
                        <div className="lb-admin-user-avatar large">{getInitials(userDetail.user?.name)}</div>
                        <div><span className="lb-eyebrow">USER DETAIL</span><h2>{userDetail.user?.name}</h2><p>{userDetail.user?.email}</p></div>
                      </div>

                      <div className="lb-admin-detail-stats">
                        <div><strong>{userDetail.summary?.total_babies || 0}</strong><span>Profil bayi</span></div>
                        <div><strong>{userDetail.summary?.total_introductions || 0}</strong><span>Catatan pangan</span></div>
                        <div><strong>{userDetail.summary?.total_responses || 0}</strong><span>Respons</span></div>
                        <div><strong>{userDetail.summary?.pending_reviews || 0}</strong><span>Belum ditinjau</span></div>
                      </div>

                      <div className="lb-admin-babies">
                        {userDetail.babies?.length ? userDetail.babies.map(baby => (
                          <article className="lb-admin-baby-card" key={baby.baby_id}>
                            <div className="lb-admin-baby-heading">
                              <div className="lb-admin-baby-icon"><Baby size={19} /></div>
                              <div><h3>{baby.nickname}</h3><p>Lahir {formatDate(baby.birth_date)} · {getAgeLabel(baby.birth_date)}</p></div>
                              <span>{baby.total_introductions || 0} catatan</span>
                            </div>

                            {baby.introductions?.length ? (
                              <div className="lb-admin-introduction-list">
                                {baby.introductions.map(introduction => (
                                  <div className="lb-admin-introduction" key={introduction.introduction_id}>
                                    <div className="lb-admin-introduction-heading">
                                      <span className="lb-food-emoji">{getFoodEmoji(introduction.food_name)}</span>
                                      <div><strong>{introduction.food_name}</strong><small>{formatDate(introduction.introduction_date)}</small></div>
                                    </div>
                                    {introduction.notes && <p className="lb-admin-caregiver-note">Catatan: {introduction.notes}</p>}
                                    {introduction.responses?.length ? introduction.responses.map(response => (
                                      <div className="lb-admin-response-detail" key={response.response_id}>
                                        <div><strong>{response.observed_response}</strong><span className={`lb-status-pill ${statusClass(response.review_status)}`}>{statusLabel(response.review_status)}</span></div>
                                        {response.symptom_category && <small>Gejala: {response.symptom_category}</small>}
                                        {response.onset_minutes != null && <small>Waktu muncul: {response.onset_minutes} menit</small>}
                                        {response.severity && <small>Keparahan: {response.severity}</small>}
                                        {response.caregiver_notes && <p>{response.caregiver_notes}</p>}
                                        {response.action_taken && <small>Tindakan: {response.action_taken}</small>}
                                        <small>Dicatat: {formatDate(response.recorded_at)}</small>
                                      </div>
                                    )) : <p className="lb-admin-no-response">Belum ada respons yang dicatat.</p>}
                                  </div>
                                ))}
                              </div>
                            ) : <p className="lb-admin-no-response">Belum ada catatan pengenalan pangan.</p>}
                          </article>
                        )) : <div className="lb-admin-no-babies"><Baby size={25} /><strong>Belum ada profil bayi</strong><span>Pengguna ini belum menambahkan profil bayi.</span></div>}
                      </div>
                      <p className="lb-admin-medical-note"><ShieldCheck size={16} /> {userDetail.note || 'Data respons merupakan catatan pengamatan pengasuh dan bukan diagnosis medis.'}</p>
                    </>
                  ) : null}
                </section>
              </div>
            </>
          )}
        </div>

        <footer className="lb-footer"><span>LITTLEBITES © 2026</span><span>Administrator workspace</span></footer>
      </main>
    </div>
  )
}


// =====================================================
// APPLICATION ENTRY AND SESSION ROUTING
// =====================================================

function App() {
  const [user, setUser] = useState(null)
  const [checkingSession, setCheckingSession] = useState(true)
  const [authMessage, setAuthMessage] = useState('')

  useEffect(() => {
    const token = localStorage.getItem(AUTH_TOKEN_KEY)

    if (!token) {
      setCheckingSession(false)
      return
    }

    apiRequest('/auth/me')
      .then(currentUser => {
        setUser(currentUser)
      })
      .catch(requestError => {
        if (requestError.status === 401) {
          localStorage.removeItem(AUTH_TOKEN_KEY)
          setAuthMessage('Sesi berakhir. Silakan masuk kembali.')
        } else {
          setAuthMessage('Tidak dapat memeriksa sesi. Pastikan backend LITTLEBITES berjalan, lalu masuk kembali.')
        }
      })
      .finally(() => setCheckingSession(false))
  }, [])

  function handleAuthenticated(currentUser) {
    setAuthMessage('')
    setUser(currentUser)
  }

  function handleLogout() {
    localStorage.removeItem(AUTH_TOKEN_KEY)
    setUser(null)
    setAuthMessage('Kamu sudah keluar dari akun LITTLEBITES.')
  }

  if (checkingSession) {
    return (
      <div className="lb-auth-loading">
        <div className="lb-brand-mark"><Leaf size={24} /></div>
        <LoaderCircle className="lb-spin" size={23} />
        <span>Menyiapkan LITTLEBITES...</span>
      </div>
    )
  }

  if (!user) {
    return <AuthScreen onAuthenticated={handleAuthenticated} initialMessage={authMessage} />
  }

  if (user.role === 'admin') {
    return <AdminDashboard user={user} onLogout={handleLogout} />
  }

  return <ParentDashboard user={user} onLogout={handleLogout} />
}

export default App

