import { useState, useEffect } from 'react'
import './App.css'
import ChatBot from "./components/ChatBot.jsx";
import { motion, AnimatePresence } from 'framer-motion'
import {
  LayoutDashboard,
  Apple,
  Bot,
  UserRound,
  Settings,
  BookOpen,
  Sparkles,
  ChevronRight,
  Heart,
  Search,
  Baby,
  NotebookPen,
  Leaf,
  ArrowRight,
  Utensils,
  CircleHelp,
} from 'lucide-react'

const menuIcons = {
  dashboard: LayoutDashboard,
  chatbot: Bot,
  foods: Apple,
  profile: UserRound,
  settings: Settings,
};

const menuItems = [
  { id: 'dashboard', icon: LayoutDashboard, label: 'Dashboard' },
  { id: 'profil', icon: Baby, label: 'Profil Bayi' },
  { id: 'pangan', icon: Apple, label: 'Eksplorasi Pangan' },
  { id: 'catatan', icon: NotebookPen, label: 'Catatan MPASI' },
  { id: 'pencarian', icon: Search, label: 'Pencarian Kandidat' },
  { id: 'chatbot', icon: Bot, label: 'Chatbot MPASI' },
]

const features = [
  {
    icon: Baby,
    title: 'Profil Bayi',
    description: 'Kelola informasi dan data profil si kecil.',
    color: 'pink',
    page: 'profil',
  },
  {
    icon: Apple,
    title: 'Eksplorasi Pangan',
    description: 'Jelajahi bahan pangan dan informasi komposisinya.',
    color: 'green',
    page: 'pangan',
  },
  {
    icon: NotebookPen,
    title: 'Catatan MPASI',
    description: 'Catat makanan yang sudah diperkenalkan.',
    color: 'orange',
    page: 'catatan',
  },
  {
    icon: Search,
    title: 'Pencarian Kandidat',
    description: 'Temukan kandidat pangan berdasarkan kemiripan.',
    color: 'purple',
    page: 'pencarian',
  },
  {
    icon: Bot,
    title: 'Chatbot MPASI',
    description: 'Tanyakan informasi seputar MPASI bersama asisten LITTLEBITES.',
    color: 'green',
    page: 'chatbot',
  },
]


function App() {
  const [activePage, setActivePage] = useState('dashboard')
  const [foodSearch, setFoodSearch] = useState('')
  const [candidateSearch, setCandidateSearch] = useState('')

  const [foods, setFoods] = useState([])
  const [loadingFoods, setLoadingFoods] = useState(false)
  const [foodError, setFoodError] = useState('')
  const [selectedFood, setSelectedFood] = useState(null)
  const [foodComposition, setFoodComposition] = useState(null)
  const [loadingComposition, setLoadingComposition] = useState(false)
  const [compositionError, setCompositionError] = useState('')
  const [searchResults, setSearchResults] = useState([])
  const [recommendationMessage, setRecommendationMessage] = useState('')
  const [recommendationStatus, setRecommendationStatus] = useState('')
  const [loadingSearch, setLoadingSearch] = useState(false)
  const [searchError, setSearchError] = useState('')
  const [hasSearched, setHasSearched] = useState(false)
  const [babyNickname, setBabyNickname] = useState('')
  const [babyBirthDate, setBabyBirthDate] = useState('')
  const [babyProfiles, setBabyProfiles] = useState([])
  const [loadingProfile, setLoadingProfile] = useState(false)
  const [profileMessage, setProfileMessage] = useState('')
  const [profileError, setProfileError] = useState('')
  // State Catatan MPASI
  const [selectedBabyId, setSelectedBabyId] = useState('')
  const [selectedFoodId, setSelectedFoodId] = useState('')
  const [introductionDate, setIntroductionDate] = useState('')
  const [introductionNotes, setIntroductionNotes] = useState('')
  const [foodIntroductions, setFoodIntroductions] = useState([])
  const [loadingIntroductions, setLoadingIntroductions] = useState(false)
  const [introductionMessage, setIntroductionMessage] = useState('')
  const [introductionError, setIntroductionError] = useState('')
  const [loadingIntroduction, setLoadingIntroduction] = useState(false)

  // State respons pengasuh
  const [selectedIntroductionId, setSelectedIntroductionId] = useState('')
  const [observedResponse, setObservedResponse] = useState('')
  const [caregiverNotes, setCaregiverNotes] = useState('')
  const [symptomCategory, setSymptomCategory] = useState('')
  const [onsetMinutes, setOnsetMinutes] = useState('')
  const [severity, setSeverity] = useState('')
  const [actionTaken, setActionTaken] = useState('')
  const [responseMessage, setResponseMessage] = useState('')
  const [responseError, setResponseError] = useState('')
  const [loadingResponse, setLoadingResponse] = useState(false)

  const [foodItems, setFoodItems] = useState([])

  async function fetchFoods() {
    setLoadingFoods(true)
    setFoodError('')

    try {
      const response = await fetch('http://127.0.0.1:8000/foods')

      if (!response.ok) {
        throw new Error('Gagal mengambil data pangan.')
      }

      const data = await response.json()
      setFoods(data.foods || [])
    } catch (error) {
      setFoodError(
        'Tidak dapat terhubung ke server. Pastikan backend LITTLEBITES aktif.'
      )
    } finally {
      setLoadingFoods(false)
    }
  }

  async function fetchFoodItems() {
    try {
      const response = await fetch('http://127.0.0.1:8000/food-items')

      if (!response.ok) {
        throw new Error('Gagal mengambil daftar pangan.')
      }

      const data = await response.json()
      setFoodItems(data)
    } catch (error) {
      console.error('Gagal memuat daftar pangan:', error)
    }
  }

  async function fetchFoodComposition(foodName) {
    setSelectedFood(foodName)
    setLoadingComposition(true)
    setCompositionError('')
    setFoodComposition(null)

    try {
      const response = await fetch(
        `http://127.0.0.1:8000/foods/${encodeURIComponent(foodName)}/composition`
      )

      if (!response.ok) {
        throw new Error('Gagal mengambil komposisi pangan.')
      }

      const data = await response.json()
      setFoodComposition(data)
    } catch (error) {
      setCompositionError(
        'Komposisi pangan tidak dapat dimuat. Silakan coba lagi.'
      )
    } finally {
      setLoadingComposition(false)
    }
  }


  async function handleSearch() {
    if (!candidateSearch.trim()) return

    if (!selectedBabyId) {
      setSearchError('Pilih profil bayi terlebih dahulu.')
      return
    }

    setLoadingSearch(true)
    setSearchError('')
    setSearchResults([])
    setRecommendationMessage('')
    setRecommendationStatus('')
    setHasSearched(true)

    try {
      const params = new URLSearchParams({
        q: candidateSearch.trim(),
        top_n: '22',
        baby_id: selectedBabyId,
      })

      const response = await fetch(
        `http://127.0.0.1:8000/recommendations/search?${params.toString()}`
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Pencarian gagal.')
      }

      setSearchResults(
        Array.isArray(data.candidates) ? data.candidates : []
      )
      setRecommendationMessage(data.message || '')
      setRecommendationStatus(data.recommendation_status || '')
    } catch (error) {
      setSearchError(error.message || 'Tidak dapat mengambil hasil pencarian.')
    } finally {
      setLoadingSearch(false)
    }
  }

  async function handleSaveProfile() {
    setLoadingProfile(true)
    setProfileMessage('')
    setProfileError('')

    try {
      const response = await fetch('http://127.0.0.1:8000/baby-profiles', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          user_id: 1,
          nickname: babyNickname,
          birth_date: babyBirthDate,
        }),
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Gagal menyimpan profil.')
      }

      setBabyProfiles(previousProfiles => [...previousProfiles, data])

      if (data.baby_id) {
        setSelectedBabyId(String(data.baby_id))
      }

      setProfileMessage('Profil bayi berhasil disimpan!')
      setBabyNickname('')
      setBabyBirthDate('')
    } catch (error) {
      setProfileError(error.message)
    } finally {
      setLoadingProfile(false)
    }
  }

  async function fetchBabyProfile() {
    try {
      const response = await fetch(
        'http://127.0.0.1:8000/baby-profiles/1'
      )

      if (!response.ok) {
        throw new Error('Gagal mengambil profil bayi.')
      }

      const data = await response.json()
      const profiles = Array.isArray(data) ? data : []

      setBabyProfiles(profiles)

      // Pilih profil pertama secara otomatis jika belum ada pilihan
      if (profiles.length > 0) {
        setSelectedBabyId(previousId => {
          const stillExists = profiles.some(
            profile => String(profile.baby_id) === String(previousId)
          )

          return stillExists
            ? String(previousId)
            : String(profiles[0].baby_id)
        })
      } else {
        setSelectedBabyId('')
      }
    } catch (error) {
      console.error('Gagal memuat profil:', error)
    }
  }

  async function fetchFoodIntroductions(babyId) {
    if (!babyId) {
      setFoodIntroductions([])
      return
    }

    setLoadingIntroductions(true)
    setIntroductionError('')

    try {
      const response = await fetch(
        `http://127.0.0.1:8000/food-introductions/${babyId}`
      )

      if (!response.ok) {
        throw new Error('Gagal mengambil riwayat pengenalan pangan.')
      }

      const data = await response.json()
      setFoodIntroductions(Array.isArray(data) ? data : [])
    } catch (error) {
      setIntroductionError(error.message)
    } finally {
      setLoadingIntroductions(false)
    }
  }

  async function handleSaveIntroduction(event) {
    event.preventDefault()

    if (loadingIntroduction) return

    setLoadingIntroduction(true)
    setIntroductionMessage('')
    setIntroductionError('')

    try {
      const response = await fetch(
        'http://127.0.0.1:8000/food-introductions',
        {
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
        }
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Gagal menyimpan catatan.')
      }

      setIntroductionMessage('Catatan berhasil disimpan!')
      setIntroductionNotes('')
      setSelectedFoodId('')
      setIntroductionDate('')

      await fetchFoodIntroductions(selectedBabyId)
    } catch (error) {
      setIntroductionError(error.message)
    } finally {
      setLoadingIntroduction(false)
    }
  }


  async function handleSaveResponse(event) {
    event.preventDefault()

    if (loadingResponse) return

    setResponseMessage('')
    setResponseError('')
    setLoadingResponse(true)

    try {
      const response = await fetch(
        'http://127.0.0.1:8000/food-responses',
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({
            introduction_id: Number(selectedIntroductionId),
            observed_response: observedResponse,
            caregiver_notes: caregiverNotes,
            symptom_category: symptomCategory || null,
            onset_minutes:
              onsetMinutes === '' ? null : Number(onsetMinutes),
            severity: severity || null,
            action_taken: actionTaken || null,
          }),
        }
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Gagal menyimpan respons.')
      }

      setResponseMessage('Respons pengamatan berhasil disimpan!')
      setObservedResponse('')
      setCaregiverNotes('')
      setSymptomCategory('')
      setOnsetMinutes('')
      setSeverity('')
      setActionTaken('')

      await fetchFoodIntroductions(selectedBabyId)

    } catch (error) {
      setResponseError(error.message)
    } finally {
      setLoadingResponse(false)
    }
  }

  useEffect(() => {
    if (
      activePage === 'profil' ||
      activePage === 'pencarian'
    ) {
      fetchBabyProfile()
    }
  }, [activePage])

  const filteredFoods = foods.filter(food =>
    food.toLowerCase().includes(foodSearch.toLowerCase())
  )

  const currentMenu = menuItems.find(
    item => item.id === activePage
  )

  useEffect(() => {
    if (activePage === 'pangan' && foods.length === 0) {
      fetchFoods()
    }
  }, [activePage])

  useEffect(() => {
    if (activePage === 'catatan') {
      fetchBabyProfile()
      fetchFoodItems()
    }
  }, [activePage])

  useEffect(() => {
    if (activePage === 'catatan' && selectedBabyId) {
      fetchFoodIntroductions(selectedBabyId)
    }
  }, [activePage, selectedBabyId])


  const recommendedCandidates = searchResults.filter(
    item =>
      item.eligible_for_recommendation === true &&
      item.similarity_warning !== true
  )

  const similarityInfoCandidates = searchResults.filter(
    item =>
      item.eligible_for_recommendation === true &&
      item.similarity_warning === true
  )

  const warningCandidates = searchResults.filter(
    item => item.eligible_for_recommendation !== true
  )

  return (
    <div className="app-layout">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">L</div>
          <div>
            <h2>LITTLEBITES</h2>
            <span>MPASI companion</span>
          </div>
        </div>

        <div className="sidebar-label">MENU UTAMA</div>

        <nav className="navigation">
          {menuItems.map(item => {
            const Icon = item.icon

            return (
              <motion.button
                key={item.id}
                className={`nav-item ${activePage === item.id ? 'active' : ''}`}
                onClick={() => setActivePage(item.id)}
                whileHover={{ x: 4 }}
                whileTap={{ scale: 0.98 }}
              >
                <span className="nav-icon">
                  <Icon size={19} strokeWidth={1.8} />
                </span>

                {item.label}
              </motion.button>
            )
          })}
        </nav>

        <div className="sidebar-bottom">
          <div className="help-card">
            <div className="help-icon">✿</div>
            <strong>Temani tumbuhnya</strong>
            <p>Kenali pangan, catat pengalaman, dan pelajari MPASI bersama.</p>
          </div>
          <div className="sidebar-footer">
            <span>♥</span> Dibuat untuk keluarga Indonesia
          </div>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div>
            <span className="breadcrumb">LITTLEBITES /</span>
            <span className="breadcrumb-current">
              {currentMenu?.label}
            </span>
          </div>
          <div className="profile-chip">
            <div className="profile-avatar">♡</div>
            <div>
              <strong>Orang Tua</strong>
              <span>Caregiver</span>
            </div>
          </div>
        </header>

        {activePage === 'dashboard' && (
          <section className="page">
            <div className="welcome-banner">
              <div className="welcome-copy">
                <span className="eyebrow">SELAMAT DATANG DI LITTLEBITES</span>
                <h1>Setiap gigitan,<br />adalah awal cerita. <span>♡</span></h1>
                <p>
                  Temani perjalanan MPASI si kecil dengan informasi pangan
                  dan catatan yang terorganisir.
                </p>
                <button
                  className="primary-button"
                  onClick={() => setActivePage('profil')}
                >
                  Mulai kelola profil <span>→</span>
                </button>
              </div>
              <div className="welcome-art">
                <div className="art-circle">🥑</div>
                <span className="art-sparkle sparkle-one">✦</span>
                <span className="art-sparkle sparkle-two">✿</span>
                <span className="art-sparkle sparkle-three">♡</span>
                <div className="art-caption">Little steps, big growth!</div>
              </div>
            </div>

            <div className="section-heading">
              <div>
                <span className="eyebrow">RUANG KELUARGA</span>
                <h2>Jelajahi fitur LITTLEBITES</h2>
                <p>Semua kebutuhan pencatatan MPASI dalam satu tempat.</p>
              </div>
            </div>

            <div className="feature-grid">
              {features.map((feature, index) => {
                const FeatureIcon = feature.icon

                return (
                  <motion.button
                    className="feature-card"
                    key={feature.page}
                    onClick={() => setActivePage(feature.page)}
                    initial={{ opacity: 0, y: 18 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ duration: 0.35, delay: index * 0.06 }}
                    whileHover={{ y: -5 }}
                    whileTap={{ scale: 0.98 }}
                  >
                    <div className={`feature-icon ${feature.color}`}>
                      <FeatureIcon size={23} strokeWidth={1.8} />
                    </div>

                    <span className="feature-number">
                      0{index + 1}
                    </span>

                    <h3>{feature.title}</h3>
                    <p>{feature.description}</p>

                    <span className="feature-link">
                      Buka fitur <ArrowRight size={16} />
                    </span>
                  </motion.button>
                )
              })}
            </div>

            <div className="bottom-grid">
              <div className="info-panel">
                <div className="panel-icon">☘</div>
                <div>
                  <span className="eyebrow">PENGINGAT</span>
                  <h3>Catatan kecil untuk orang tua</h3>
                  <p>
                    Catat respons si kecil setelah mencoba pangan baru.
                    Informasi ini merupakan catatan pengamatan, bukan diagnosis
                    kondisi kesehatan.
                  </p>
                </div>
              </div>

              <div className="status-panel">
                <span className="eyebrow">STATUS SISTEM</span>
                <h3>LITTLEBITES siap digunakan</h3>
                <div className="status-line">
                  <span className="status-dot"></span>
                  Antarmuka aktif
                </div>
              </div>
            </div>
          </section>
        )}

        {activePage !== 'dashboard' && (
          <AnimatePresence mode="wait">
            <motion.section
              key={activePage}
              className="page"
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -8 }}
              transition={{ duration: 0.25 }}
            >
            <span className="eyebrow">RUANG LITTLEBITES</span>
            <h1 className="page-title">{currentMenu?.label}</h1>
            <p className="page-description">
              {activePage === 'profil' && 'Kelola informasi profil bayi untuk memulai pencatatan MPASI.'}
              {activePage === 'pangan' && 'Jelajahi bahan pangan dan lihat informasi komposisinya.'}
              {activePage === 'catatan' && 'Simpan riwayat pengenalan pangan dan respons yang diamati.'}
              {activePage === 'pencarian' && 'Cari kandidat bahan pangan berdasarkan kemiripan informasi.'}
              {activePage === 'chatbot' && 'Tanyakan informasi seputar MPASI bersama asisten LITTLEBITES.'}
            </p>
            {activePage === 'chatbot' && (
              <div className="content-panel">
                <ChatBot />
              </div>
            )}

            {activePage === 'profil' && (
              <div className="content-panel profile-panel">
                <div className="profile-form-heading">
                  <div>
                    <h2>Profil si kecil</h2>
                    <p className="muted">
                      Lengkapi informasi dasar bayi untuk memulai pencatatan MPASI.
                    </p>
                  </div>
                  <div className="profile-form-icon">♡</div>
                </div>

                <form
                  className="profile-form"
                  onSubmit={event => {
                    event.preventDefault()
                    handleSaveProfile()
                  }}
                >
                  <div className="form-group">
                    <label htmlFor="babyNickname">Nama panggilan bayi</label>
                    <input
                      id="babyNickname"
                      type="text"
                      value={babyNickname}
                      onChange={event => setBabyNickname(event.target.value)}
                      placeholder="Contoh: Adik"
                      required
                    />
                  </div>

                  <div className="form-group">
                    <label htmlFor="babyBirthDate">Tanggal lahir</label>
                    <input
                      id="babyBirthDate"
                      type="date"
                      value={babyBirthDate}
                      onChange={event => setBabyBirthDate(event.target.value)}
                      required
                    />
                  </div>

                  <button
                    type="submit"
                    className="primary-button"
                    disabled={loadingProfile || !babyNickname.trim() || !babyBirthDate}
                  >
                    {loadingProfile ? 'Menyimpan...' : 'Simpan profil'}
                  </button>
                </form>

                {profileMessage && (
                  <div className="profile-success">{profileMessage}</div>
                )}

                {profileError && (
                  <div className="food-error">{profileError}</div>
                )}

                {babyProfiles.length > 0 && (
                  <div className="saved-profile-list">
                    <h3>Daftar Profil Bayi</h3>

                    {babyProfiles.map(profile => (
                      <div className="saved-profile" key={profile.baby_id}>
                        <h3>{profile.nickname}</h3>

                        <div className="saved-profile-row">
                          <span>Tanggal lahir</span>
                          <strong>{profile.birth_date}</strong>
                        </div>

                        <div className="saved-profile-row">
                          <span>ID profil</span>
                          <strong>{profile.baby_id}</strong>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            )}


            {activePage === 'pangan' && (
              <div className="content-panel food-explorer">
                {selectedFood ? (
                  <div className="food-detail">
                    <button
                      className="back-button"
                      onClick={() => {
                        setSelectedFood(null)
                        setFoodComposition(null)
                        setCompositionError('')
                      }}
                    >
                      ← Kembali ke daftar pangan
                    </button>

                    <h2>{selectedFood}</h2>
                    <p className="muted">
                      Informasi komposisi berdasarkan dataset Bapanas.
                    </p>

                    {loadingComposition && (
                      <p className="food-message">
                        Memuat komposisi pangan...
                      </p>
                    )}

                    {compositionError && (
                      <div className="food-error">
                        <p>{compositionError}</p>
                        <button onClick={() => fetchFoodComposition(selectedFood)}>
                          Coba lagi
                        </button>
                      </div>
                    )}

                    {foodComposition && (
                      <>
                        <p className="food-result-count">
                          {foodComposition.total_parameters} parameter komposisi
                        </p>

                        {['Proksimat', 'Mineral', 'Asam Amino*', 'Asam Lemak**'].map(section => {
                          const compositionData = Array.isArray(foodComposition?.data)
                            ? foodComposition.data
                            : []

                          const items = compositionData.filter(
                            item => item.section === section
                          )

                          if (items.length === 0) return null

                          return (
                            <div className="composition-section" key={section}>
                              <h3>{section}</h3>

                              <div className="composition-list">
                                {items.map((item, index) => (
                                  <div className="composition-row" key={index}>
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

                        <div className="notice">
                          <strong>Keterangan data</strong>
                          <p>
                            Informasi komposisi ditampilkan berdasarkan data sumber Bapanas.
                            Parameter yang tidak memiliki nilai ditandai sebagai
                            "Tidak tersedia di sumber".
                          </p>
                          <p>
                            Data komposisi ini merupakan informasi pangan dan tidak
                            digunakan sebagai penentu keamanan atau kelayakan MPASI.
                          </p>
                        </div>
                      </>
                    )}
                  </div>
                ) : (
                  <>
                    <div className="food-heading">
                      <div>
                        <h2>Temukan bahan pangan</h2>
                        <p className="muted">
                          Jelajahi komoditas pangan yang tersedia di LITTLEBITES.
                        </p>
                      </div>

                      <span className="food-count">
                        {foods.length} komoditas
                      </span>
                    </div>

                    <div className="search-bar">
                      <span>⌕</span>
                      <input
                        value={foodSearch}
                        onChange={event => setFoodSearch(event.target.value)}
                        placeholder="Cari nama bahan pangan..."
                      />

                      {foodSearch && (
                        <button
                          className="clear-search"
                          onClick={() => setFoodSearch('')}
                        >
                          ×
                        </button>
                      )}
                    </div>

                    {loadingFoods && (
                      <p className="food-message">Memuat data pangan...</p>
                    )}

                    {foodError && (
                      <div className="food-error">
                        <p>{foodError}</p>
                        <button onClick={fetchFoods}>Coba lagi</button>
                      </div>
                    )}

                    {!loadingFoods && !foodError && (
                      <>
                        <p className="food-result-count">
                          Menampilkan {filteredFoods.length} dari {foods.length} komoditas
                        </p>

                        {filteredFoods.length > 0 ? (
                          <div className="food-grid">
                            {filteredFoods.map((food, index) => (
                              <button
                                className="food-item-card"
                                key={food}
                                onClick={() => fetchFoodComposition(food)}
                              >
                                <div className="food-item-icon">
                                  {['🥑', '🥬', '🍚', '🍗', '🥩', '🐟'][index % 6]}
                                </div>

                                <div className="food-item-info">
                                  <h3>{food}</h3>
                                  <span>Data komoditas Bapanas</span>
                                </div>

                                <span className="food-arrow">→</span>
                              </button>
                            ))}
                          </div>
                        ) : (
                          <div className="food-empty">
                            <div className="empty-state">⌕</div>
                            <p className="empty-text">
                              Pangan yang kamu cari belum ditemukan.
                            </p>
                          </div>
                        )}
                      </>
                    )}
                  </>
                )}
              </div>
            )}

            {activePage === 'catatan' && (
              <div className="content-panel">
                <div className="food-heading">
                  <div>
                    <h2>Catatan Pengenalan Pangan</h2>
                    <p className="muted">
                      Catat pangan yang diperkenalkan dan respons yang diamati.
                    </p>
                  </div>
                </div>

                <form className="profile-form" onSubmit={handleSaveIntroduction}>
                  <div className="form-group">
                    <label>Pilih profil bayi</label>
                    <select
                      value={selectedBabyId}
                      onChange={event => {
                        setSelectedBabyId(event.target.value)
                        setSelectedIntroductionId('')
                        setResponseMessage('')
                        setResponseError('')
                      }}
                      required
                    >
                      <option value="">Pilih bayi</option>
                      {babyProfiles.map(profile => (
                        <option key={profile.baby_id} value={profile.baby_id}>
                          {profile.nickname}
                        </option>
                      ))}
                    </select>
                  </div>

                  <div className="form-group">
                    <label>Pilih pangan</label>
                    <select
                      value={selectedFoodId}
                      onChange={event => setSelectedFoodId(event.target.value)}
                      required
                    >
                      <option value="">Pilih bahan pangan</option>
                      {foodItems.map(food => (
                        <option key={food.food_id} value={food.food_id}>
                          {food.name}
                        </option>
                      ))}
                    </select>
                  </div>

                  <div className="form-group">
                    <label>Tanggal pengenalan</label>
                    <input
                      type="date"
                      value={introductionDate}
                      onChange={event => setIntroductionDate(event.target.value)}
                      required
                    />
                  </div>

                  <div className="form-group">
                    <label>Catatan pengenalan</label>
                    <textarea
                      value={introductionNotes}
                      onChange={event => setIntroductionNotes(event.target.value)}
                      placeholder="Tuliskan catatan pengenalan pangan..."
                    />
                  </div>

                  <button
                    type="submit"
                    className="primary-button"
                    disabled={
                      loadingIntroduction ||
                      !selectedBabyId ||
                      !selectedFoodId ||
                      !introductionDate
                    }
                  >
                    {loadingIntroduction ? 'Menyimpan...' : 'Simpan catatan'}
                  </button>
                </form>

                {introductionMessage && (
                  <div className="profile-success">{introductionMessage}</div>
                )}

                {introductionError && (
                  <div className="food-error">{introductionError}</div>
                )}

                <div className="saved-profile-list">
                  <h3>Riwayat pengenalan pangan</h3>

                  {loadingIntroductions && (
                    <p className="food-message">Memuat riwayat...</p>
                  )}

                  {!loadingIntroductions && foodIntroductions.length === 0 && (
                    <p className="empty-text">
                      Belum ada catatan untuk profil bayi ini.
                    </p>
                  )}


                  {foodIntroductions.map(item => (
                    <div className="saved-profile" key={item.introduction_id}>
                      <h3>Catatan #{item.introduction_id}</h3>

                      <div className="saved-profile-row">
                        <span>ID pangan</span>
                        <strong>
                          {foodItems.find(
                            food => food.food_id === item.food_id
                          )?.name || `ID ${item.food_id}`}
                        </strong>
                      </div>

                      <div className="saved-profile-row">
                        <span>Tanggal</span>
                        <strong>{item.introduction_date}</strong>
                      </div>

                      <p>{item.notes || 'Tidak ada catatan tambahan.'}</p>

                      <div className="saved-profile-list">
                        <h3>Respons pengamatan</h3>

                        {item.responses && item.responses.length > 0 ? (
                          item.responses.map(response => (
                            <div
                              className="saved-profile"
                              key={response.response_id}
                            >
                              <div className="saved-profile-row">
                                <span>Respons</span>
                                <strong>{response.observed_response}</strong>
                              </div>

                              <div className="saved-profile-row">
                                <span>Kategori pengamatan</span>
                                <strong>
                                  {response.symptom_category || 'Tidak dicatat'}
                                </strong>
                              </div>

                              <div className="saved-profile-row">
                                <span>Waktu kemunculan</span>
                                <strong>
                                  {response.onset_minutes !== null &&
                                  response.onset_minutes !== undefined
                                    ? `${response.onset_minutes} menit`
                                    : 'Tidak dicatat'}
                                </strong>
                              </div>

                              <div className="saved-profile-row">
                                <span>Tingkat keparahan</span>
                                <strong>{response.severity || 'Tidak dicatat'}</strong>
                              </div>

                              <div className="saved-profile-row">
                                <span>Tindakan pengasuh</span>
                                <strong>{response.action_taken || 'Tidak dicatat'}</strong>
                              </div>

                              <div className="saved-profile-row">
                                <span>Status peninjauan</span>
                                <strong>{response.review_status || 'Belum tersedia'}</strong>
                              </div>

                              <div className="saved-profile-row">
                                <span>Waktu pencatatan</span>
                                <strong>
                                  {new Date(response.recorded_at).toLocaleString('id-ID')}
                                </strong>
                              </div>

                              <p>
                                {response.caregiver_notes ||
                                  'Tidak ada catatan tambahan dari pengasuh.'}
                              </p>
                            </div>
                          ))
                        ) : (
                          <p className="empty-text">
                            Belum ada respons pengamatan untuk pangan ini.
                          </p>
                        )}
                      </div>

                      <button
                        type="button"
                        className="primary-button"
                        onClick={() => {
                          setSelectedIntroductionId(String(item.introduction_id))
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
                        + Tambah respons pengamatan
                      </button>
                    </div>
                  ))}
                </div>


                {selectedIntroductionId && (
                  <form className="profile-form" onSubmit={handleSaveResponse}>
                    <div className="profile-form-heading">
                      <div>
                        <h2>Respons pengamatan</h2>
                        <p className="muted">
                          Catatan #{selectedIntroductionId}
                        </p>
                      </div>
                      <div className="profile-form-icon">♡</div>
                    </div>

                    <p className="muted">
                      Satu catatan pengenalan pangan dapat memiliki beberapa
                      respons pengamatan pada waktu yang berbeda. Isian ini
                      merupakan catatan pengasuh, bukan diagnosis medis.
                    </p>

                    <div className="form-group">
                      <label>Respons yang diamati</label>
                      <input
                        type="text"
                        value={observedResponse}
                        onChange={event => setObservedResponse(event.target.value)}
                        placeholder="Contoh: Tidak ada perubahan yang diamati"
                        maxLength={150}
                        required
                      />
                    </div>

                    <div className="form-group">
                      <label>Catatan pengasuh</label>
                      <textarea
                        value={caregiverNotes}
                        onChange={event => setCaregiverNotes(event.target.value)}
                        placeholder="Tuliskan pengamatan tambahan..."
                      />
                    </div>

                    <div className="form-group">
                      <label>Kategori pengamatan</label>
                      <select
                        value={symptomCategory}
                        onChange={event => setSymptomCategory(event.target.value)}
                      >
                        <option value="">Pilih kategori (opsional)</option>
                        <option value="perubahan_kulit">Perubahan pada kulit</option>
                        <option value="perubahan_pencernaan">Perubahan pencernaan</option>
                        <option value="perubahan_pernapasan">Perubahan pernapasan</option>
                        <option value="perubahan_perilaku">Perubahan perilaku</option>
                        <option value="lainnya">Lainnya</option>
                      </select>
                    </div>

                    <div className="form-group">
                      <label>Waktu kemunculan pengamatan (menit)</label>
                      <input
                        type="number"
                        min="0"
                        value={onsetMinutes}
                        onChange={event => setOnsetMinutes(event.target.value)}
                        placeholder="Contoh: 30"
                      />
                    </div>

                    <div className="form-group">
                      <label>Tingkat keparahan yang diamati</label>
                      <select
                        value={severity}
                        onChange={event => setSeverity(event.target.value)}
                      >
                        <option value="">Pilih tingkat (opsional)</option>
                        <option value="ringan">Ringan</option>
                        <option value="sedang">Sedang</option>
                        <option value="berat">Berat</option>
                        <option value="tidak_diketahui">Tidak diketahui</option>
                      </select>
                    </div>

                    <div className="form-group">
                      <label>Tindakan yang dilakukan pengasuh</label>
                      <textarea
                        value={actionTaken}
                        onChange={event => setActionTaken(event.target.value)}
                        placeholder="Tuliskan tindakan yang dilakukan..."
                      />
                    </div>

                    <div className="form-actions">
                      <button
                        type="submit"
                        className="primary-button"
                        disabled={loadingResponse || !observedResponse.trim()}
                      >
                        {loadingResponse ? 'Menyimpan...' : 'Simpan respons'}
                      </button>

                      <button
                        type="button"
                        className="back-button"
                        onClick={() => {
                          setSelectedIntroductionId('')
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
                        Batal
                      </button>
                    </div>

                    {responseMessage && (
                      <div className="profile-success">{responseMessage}</div>
                    )}

                    {responseError && (
                      <div className="food-error">{responseError}</div>
                    )}
                  </form>
                )}
              </div>
            )}

            {activePage === 'pencarian' && (
              <div className="content-panel">
                <h2>Cari kandidat pangan</h2>

                <div className="form-group">
                  <label htmlFor="searchBaby">Pilih profil bayi</label>

                  <select
                    id="searchBaby"
                    value={selectedBabyId}
                    onChange={event => {
                      setSelectedBabyId(event.target.value)
                      setSearchResults([])
                      setHasSearched(false)
                      setSearchError('')
                      setRecommendationMessage('')
                      setRecommendationStatus('')
                    }}
                  >
                    <option value="">Pilih bayi terlebih dahulu</option>

                    {babyProfiles.map(profile => (
                      <option key={profile.baby_id} value={profile.baby_id}>
                        {profile.nickname}
                      </option>
                    ))}
                  </select>
                </div>

                <p className="muted">
                  Temukan kandidat pangan berdasarkan kemiripan informasi.
                </p>

                <div className="search-bar">
                  <span>⌕</span>

                  <input
                    value={candidateSearch}
                    onChange={event => setCandidateSearch(event.target.value)}
                    onKeyDown={event => {
                      if (event.key === 'Enter') handleSearch()
                    }}
                    placeholder="Contoh: ikan, sayuran, sumber protein..."
                  />

                  <button
                    className="search-button"
                    onClick={handleSearch}
                    disabled={
                      loadingSearch ||
                      !candidateSearch.trim() ||
                      !selectedBabyId
                    }
                  >
                    {loadingSearch ? 'Mencari...' : 'Cari'}
                  </button>
                </div>

                {searchError && (
                  <div className="food-error">
                    {searchError}
                  </div>
                )}



                {hasSearched && !loadingSearch && !searchError && (
                  <div className="candidate-results">

                    <h3>Hasil pencarian kandidat</h3>

                    <p className="muted">
                      Ditemukan {searchResults.length} kandidat.
                      Terdapat {recommendedCandidates.length} kandidat untuk dipertimbangkan,
                      {similarityInfoCandidates.length} kandidat dengan kemiripan komposisi tinggi,
                      dan {warningCandidates.length} kandidat dengan riwayat yang perlu ditinjau.
                    </p>

                    {/* KANDIDAT YANG DIREKOMENDASIKAN */}

                    {recommendedCandidates.length > 0 && (
                      <div className="candidate-group">

                        <h3>✓ Kandidat yang Direkomendasikan</h3>

                        <p className="muted">
                          Kandidat diurutkan berdasarkan kemiripan komposisi
                          gizi dan informasi riwayat pangan bayi. Status ini
                          bukan jaminan bahwa pangan aman dikonsumsi.
                        </p>

                        <div className="food-grid">

                          {recommendedCandidates.map(item => (

                            <div
                              className="food-item-card"
                              key={item.food_id}
                            >

                              <div className="food-item-icon">
                                🥗
                              </div>

                              <div className="food-item-info">

                                <h3>{item.food_name}</h3>

                                <span>
                                  {item.category || 'Kategori tidak tersedia'}
                                </span>

                                <span>
                                  Skor rekomendasi:{' '}
                                  {(Number(item.similarity_score || 0) * 100).toFixed(2)}%
                                </span>

                                <span>
                                  Kemiripan komposisi:{' '}
                                  {(Number(item.composition_similarity || 0) * 100).toFixed(2)}%
                                </span>

                                <span>
                                  Status: Belum ada riwayat langsung
                                </span>

                                {item.history_reference?.length > 0 && (
                                  <p>
                                    Referensi makanan tanpa reaksi:{' '}
                                    {item.history_reference.join(', ')}
                                  </p>
                                )}

                                <p>{item.safety_message}</p>

                                <strong style={{ color: '#16a34a' }}>
                                  Dapat dipertimbangkan
                                </strong>

                              </div>

                            </div>

                          ))}

                        </div>

                      </div>
                    )}


                    {/* KANDIDAT DENGAN KEMIRIPAN KOMPOSISI */}

                    {similarityInfoCandidates.length > 0 && (
                      <div className="candidate-group">

                        <h3>ⓘ Kandidat dengan Kemiripan Komposisi Tinggi</h3>

                        <p className="muted">
                          Kandidat mempunyai kemiripan komposisi gizi
                          dengan pangan yang responsnya perlu ditinjau.
                          Informasi ini bukan bukti alergi silang.
                        </p>

                        <div className="food-grid">

                          {similarityInfoCandidates.map(item => (

                            <div
                              className="food-item-card"
                              key={item.food_id}
                              style={{
                                border: '1px solid #f59e0b'
                              }}
                            >

                              <div className="food-item-icon">
                                ⚠️
                              </div>

                              <div className="food-item-info">

                                <h3>{item.food_name}</h3>

                                <span>
                                  {item.category || 'Kategori belum tersedia'}
                                </span>

                                <span>
                                  Skor pemeringkatan:{' '}
                                  {(Number(item.similarity_score || 0) * 100).toFixed(2)}%
                                </span>

                                <span>
                                  Kemiripan dengan referensi yang perlu ditinjau:{' '}
                                  {(Number(item.reaction_similarity || 0) * 100).toFixed(2)}%
                                </span>

                                {item.similarity_warning_references?.length > 0 && (
                                  <p>
                                    Referensi kemiripan:{' '}
                                    <strong>
                                      {item.similarity_warning_references.join(', ')}
                                    </strong>
                                  </p>
                                )}

                                <p>
                                  {item.similarity_note}
                                </p>

                                <strong style={{ color: '#d97706' }}>
                                  Perlu peninjauan informasi
                                </strong>

                              </div>

                            </div>

                          ))}

                        </div>

                      </div>
                    )}

                    {/* KANDIDAT DENGAN PERINGATAN */}

                    {warningCandidates.length > 0 && (
                      <div className="candidate-group">

                        <h3>⚠ Kandidat dengan Peringatan</h3>

                        <p className="muted">
                          Kandidat tetap ditampilkan untuk informasi,
                          tetapi tidak direkomendasikan oleh sistem.
                        </p>

                        <div className="food-grid">

                          {warningCandidates.map(item => (

                            <div
                              className="food-item-card"
                              key={item.food_id}
                              style={{
                                border: '1px solid #f59e0b'
                              }}
                            >

                              <div className="food-item-icon">
                                ⚠️
                              </div>

                              <div className="food-item-info">

                                <h3>{item.food_name}</h3>

                                <span>
                                  {item.category || 'Kategori tidak tersedia'}
                                </span>

                                <span>
                                  Skor kemiripan:{' '}
                                  {(Number(item.similarity_score || 0) * 100).toFixed(2)}%
                                </span>

                                <span>
                                  Kemiripan dengan referensi yang perlu ditinjau:{' '}
                                  {(Number(item.reaction_similarity || 0) * 100).toFixed(2)}%
                                </span>

                                {item.similarity_warning_references?.length > 0 && (
                                  <p>
                                    Memiliki kemiripan dengan:{' '}
                                    <strong>
                                      {item.similarity_warning_references.join(', ')}
                                    </strong>
                                  </p>
                                )}

                                <p>
                                  {item.safety_message ||
                                    item.history_safety_message ||
                                    'Kandidat tidak direkomendasikan berdasarkan pemeriksaan riwayat.'}
                                </p>

                                <strong style={{ color: '#d97706' }}>
                                  Tidak direkomendasikan
                                </strong>

                              </div>

                            </div>

                          ))}

                        </div>

                      </div>
                    )}

                    {/* JIKA HASIL KOSONG */}

                    {searchResults.length === 0 && (
                      <p className="empty-text">
                        Belum ditemukan kandidat yang sesuai dengan pencarian.
                        Coba kata kunci lain atau catat riwayat pangan bayi.
                      </p>
                    )}

                    <div className="notice">

                      <strong>Status rekomendasi</strong>

                      <p>
                        {recommendationStatus === 'kandidat_berhasil_dipersonalisasi'
                          ? 'Sistem berhasil mempersonalisasi kandidat berdasarkan riwayat pangan.'
                          : recommendationStatus === 'kandidat_ditemukan_dengan_peringatan'
                            ? 'Kandidat ditemukan, tetapi seluruh kandidat memiliki peringatan.'
                            : recommendationStatus === 'belum_ada_kandidat'
                              ? 'Belum ada kandidat yang ditemukan.'
                              : recommendationStatus}
                      </p>

                      <p>{recommendationMessage}</p>

                      <p>
                        Skor kemiripan komposisi gizi bukan probabilitas keamanan
                        dan tidak dapat digunakan untuk mendiagnosis alergi.
                      </p>

                    </div>

                  </div>
                )}

                <div className="notice">
                  <strong>Informasi penting</strong>
                  <p>
                    Pencarian kata kunci menggunakan TF-IDF dan Cosine Similarity. Rekomendasi personal membandingkan komposisi gizi makanan menggunakan Cosine Similarity serta mempertimbangkan riwayat pangan bayi.
                  </p>
                  <p>
                    Status riwayat berasal dari catatan pengasuh.
                    Kandidat tetap perlu diperiksa berdasarkan usia,
                    tekstur, cara pengolahan, dan aturan MPASI yang berlaku.
                  </p>
                </div>
              </div>
            )}
            </motion.section>
          </AnimatePresence>
          )}

        <footer className="main-footer">
          <span>LITTLEBITES © 2026</span>
          <span>Small bites, meaningful growth. ♡</span>
        </footer>
      </main>
    </div>
  )
}

function getSafetyStatusLabel(status) {
  const labels = {
    belum_ada_riwayat: 'Belum ada riwayat',
    tercatat_tanpa_reaksi: 'Pernah tercatat tanpa reaksi',
    perlu_ditinjau: 'Perlu ditinjau',
    respons_belum_jelas: 'Respons belum jelas',
    belum_ada_respons: 'Belum ada respons',
    profil_tidak_ditemukan: 'Profil tidak ditemukan',
    pangan_tidak_ditemukan: 'Pangan tidak ditemukan',
  }

  return labels[status] || 'Status belum tersedia'
}
export default App
