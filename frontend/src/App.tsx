import { useEffect, useState } from 'react'
import { Search, Brain, Scale, Tag, Zap, TrendingUp, Shield, ChevronDown, Check, Home, Star, DollarSign, Users, BarChart2 } from 'lucide-react'
import './App.css'
import CarSearch from './CarSearch'
import CarRecommendations from './CarRecommendations'
import PricePrediction from './PricePrediction'
import SmartSellerAssistant from './SmartSellerAssistant'

const API_URL = import.meta.env.VITE_API_URL || 'https://carhub-api-den8.onrender.com'

const BRANDS = [
  'BMW','Mercedes','Toyota','Honda','Ford','Audi','Tesla','Porsche',
  'Chevrolet','Volkswagen','Hyundai','Lexus','Dodge','Jeep','Cadillac',
  'Nissan','Mazda','Subaru','Kia','Acura','Volvo','Jaguar','Land Rover',
]

const NAV_ITEMS = [
  { id: 'home',                  label: 'Home',            icon: Home },
  { id: 'car-search',            label: 'Find Cars',       icon: Search },
  { id: 'car-recommendations',   label: 'Recommendations', icon: Star },
  { id: 'price-prediction',      label: 'Price Prediction',icon: DollarSign },
  { id: 'smart-seller-assistant',label: 'Seller Assistant',icon: Users },
  { id: 'features',              label: 'Features',        icon: BarChart2 },
]

function App() {
  const [active, setActive] = useState('home')

  useEffect(() => {
    fetch(`${API_URL}/`).catch(() => {})
  }, [])

  useEffect(() => {
    const observer = new IntersectionObserver(
      entries => {
        entries.forEach(e => { if (e.isIntersecting) setActive(e.target.id) })
      },
      { threshold: 0.3 }
    )
    NAV_ITEMS.forEach(({ id }) => {
      const el = document.getElementById(id)
      if (el) observer.observe(el)
    })
    return () => observer.disconnect()
  }, [])

  const scrollTo = (id: string) => {
    document.getElementById(id)?.scrollIntoView({ behavior: 'smooth' })
  }

  return (
    <div className="app">

      {/* ── Sidebar ── */}
      <aside className="sidebar">
        <div className="sidebar-logo">C<span>AI</span></div>
        <nav className="sidebar-nav">
          {NAV_ITEMS.map(({ id, label, icon: Icon }) => (
            <button
              key={id}
              className={`sidebar-item${active === id ? ' sidebar-item--active' : ''}`}
              onClick={() => scrollTo(id)}
              title={label}
            >
              <Icon size={18} />
              <span>{label}</span>
            </button>
          ))}
        </nav>
      </aside>

      {/* ── Navbar ── */}
      <nav className="navbar">
        <h2 className="logo">CarHub<span> AI</span></h2>

        <div className="nav-links">
          <a href="#home">Home</a>
          <a href="#car-search">Find Cars</a>
          <a href="#car-recommendations">Recommendations</a>
          <a href="#price-prediction">Price Prediction</a>
          <a href="#smart-seller-assistant">Seller Assistant</a>
          <a href="#features">Features</a>
        </div>

        <a href="#car-search" className="nav-button">Find Your Car →</a>
      </nav>

      {/* ── Hero ── */}
      <section className="hero-section" id="home">

        <div className="hero-content">
          <span className="hero-tag">AI-POWERED CAR MARKETPLACE</span>

          <h1>
            Find Your Perfect
            <span>Car With AI</span>
          </h1>

          {/* Visual list instead of paragraph */}
          <ul className="hero-list">
            <li><Check size={13} strokeWidth={3} /> 750,000+ verified US listings</li>
            <li><Check size={13} strokeWidth={3} /> AI-powered price prediction</li>
            <li><Check size={13} strokeWidth={3} /> Side-by-side vehicle comparison</li>
            <li><Check size={13} strokeWidth={3} /> Real-time market value estimates</li>
          </ul>

          <div className="hero-buttons">
            <a href="#car-search" className="primary-button">Explore Cars →</a>
            <a href="#price-prediction" className="secondary-button">Predict Price</a>
          </div>

          {/* Mini feature chips */}
          <div className="hero-features">
            <div className="hero-feature-chip">
              <Search size={12} strokeWidth={2.5} /> Smart Search
            </div>
            <div className="hero-feature-chip">
              <Brain size={12} strokeWidth={2.5} /> AI Price Prediction
            </div>
            <div className="hero-feature-chip">
              <Scale size={12} strokeWidth={2.5} /> Car Comparison
            </div>
          </div>

          {/* Trust bar */}
          <div className="hero-trust">
            <div className="hero-trust-item">
              <strong>750K+</strong><span>Listings</span>
            </div>
            <div className="hero-trust-sep" />
            <div className="hero-trust-item">
              <strong>30+</strong><span>Brands</span>
            </div>
            <div className="hero-trust-sep" />
            <div className="hero-trust-item">
              <strong>5</strong><span>AI Models</span>
            </div>
            <div className="hero-trust-sep" />
            <div className="hero-trust-item">
              <strong>24/7</strong><span>Available</span>
            </div>
          </div>

          {/* Scroll indicator */}
          <a href="#stats" className="hero-scroll" aria-label="Scroll down">
            <span>Explore</span>
            <ChevronDown size={16} strokeWidth={2} />
          </a>
        </div>

        <div className="hero-visual">
          <img src="/cars/CarHub_Hero_BMW_M4.jpg" alt="CarHub AI featured car" />
          <div className="hero-car-badge">
            <div className="hero-car-badge-icon">🏎</div>
            <div className="hero-car-badge-info">
              <strong>BMW M4 Competition</strong>
              <span><span className="hero-car-badge-dot" />Featured Vehicle · 2021</span>
            </div>
          </div>
        </div>
      </section>

      {/* ── Stats ── */}
      <section className="stats-section" id="stats">
        <div className="stat-item">
          <div className="stat-icon"><Zap size={18} strokeWidth={2} /></div>
          <h2>750K+</h2>
          <p>Car Listings</p>
        </div>
        <div className="stat-item">
          <div className="stat-icon"><Brain size={18} strokeWidth={2} /></div>
          <h2>6</h2>
          <p>AI-Powered Tools</p>
        </div>
        <div className="stat-item">
          <div className="stat-icon"><TrendingUp size={18} strokeWidth={2} /></div>
          <h2>5</h2>
          <p>ML Models</p>
        </div>
        <div className="stat-item">
          <div className="stat-icon"><Shield size={18} strokeWidth={2} /></div>
          <h2>24/7</h2>
          <p>Smart Search</p>
        </div>
      </section>

      {/* ── How It Works ── */}
      <section className="how-section">
        <div className="how-header">
          <span className="how-tag">HOW IT WORKS</span>
          <h2>Three Steps to Your <span>Perfect Car</span></h2>
        </div>

        <div className="how-steps">
          <div className="how-step">
            <div className="how-step-num">01</div>
            <div className="how-step-icon"><Search size={24} strokeWidth={1.75} /></div>
            <h3>Search Smarter</h3>
            <ul className="how-step-list">
              <li>Brand, model, year & price range</li>
              <li>Mileage, fuel type, accident history</li>
              <li>Clean title & condition filters</li>
              <li>AI-ranked results — best first</li>
            </ul>
          </div>

          <div className="how-arrow">→</div>

          <div className="how-step">
            <div className="how-step-num">02</div>
            <div className="how-step-icon"><Scale size={24} strokeWidth={1.75} /></div>
            <h3>Compare & Analyze</h3>
            <ul className="how-step-list">
              <li>Side-by-side specs & pricing</li>
              <li>AI-powered similarity score</li>
              <li>Condition & accident history</li>
              <li>Market value comparison</li>
            </ul>
          </div>

          <div className="how-arrow">→</div>

          <div className="how-step">
            <div className="how-step-num">03</div>
            <div className="how-step-icon"><TrendingUp size={24} strokeWidth={1.75} /></div>
            <h3>Buy or Sell Confidently</h3>
            <ul className="how-step-list">
              <li>5 ML models predict market price</li>
              <li>Low / fair / high price range</li>
              <li>Price anomaly detection</li>
              <li>Smart seller pricing tools</li>
            </ul>
          </div>
        </div>
      </section>

      {/* ── Brand Strip ── */}
      <section className="brand-strip">
        <div className="brand-strip-inner">
          <div className="brand-strip-label">
            <Tag size={13} strokeWidth={2} />
            <span>30+ Brands</span>
          </div>
          <div className="brand-strip-list">
            {BRANDS.map(b => (
              <span key={b} className="brand-pill">{b}</span>
            ))}
          </div>
        </div>
      </section>

      {/* ── Car Search ── */}
      <div id="car-search"><CarSearch /></div>

      {/* ── AI Car Recommendations ── */}
      <CarRecommendations />

      {/* ── AI Price Prediction ── */}
      <div id="price-prediction"><PricePrediction /></div>

      {/* ── Smart Seller Assistant ── */}
      <SmartSellerAssistant />

      {/* ── Features ── */}
      <section className="features" id="features">
        <div className="features-header">
          <span className="features-tag">WHY CARHUB AI</span>
          <h2>Everything You Need<span> In One Place</span></h2>
          <div className="features-header-pills">
            <span><Search size={12}/> Smart Search</span>
            <span><Brain size={12}/> AI Pricing</span>
            <span><Scale size={12}/> Compare</span>
            <span><Tag size={12}/> Seller Tools</span>
          </div>
        </div>

        <div className="feature-grid">
          <div className="feature-card feature-card--wide">
            <div className="feature-card-num">01</div>
            <div className="feature-icon"><Search size={24} strokeWidth={1.75} /></div>
            <h3>Smart Car Search</h3>
            <ul className="feature-list">
              <li>Filter by brand, model, year & price</li>
              <li>Mileage, fuel type, accident history</li>
              <li>Clean title & condition filters</li>
              <li>AI-ranked — best matches first</li>
              <li>750,000+ listings in real-time</li>
            </ul>
            <div className="feature-card-tag">Most Used</div>
          </div>

          <div className="feature-card feature-card--wide">
            <div className="feature-card-num">02</div>
            <div className="feature-icon"><Brain size={24} strokeWidth={1.75} /></div>
            <h3>AI Price Prediction</h3>
            <ul className="feature-list">
              <li>5 ML models: RF, XGBoost, GBM, SVR, Ridge</li>
              <li>Trained on real transaction data</li>
              <li>Low / fair / high price range</li>
              <li>Price anomaly detection</li>
              <li>Listing price simulation</li>
            </ul>
            <div className="feature-card-tag">AI-Powered</div>
          </div>

          <div className="feature-card">
            <div className="feature-card-num">03</div>
            <div className="feature-icon"><Scale size={24} strokeWidth={1.75} /></div>
            <h3>Vehicle Comparison</h3>
            <ul className="feature-list">
              <li>Side-by-side specs & pricing</li>
              <li>AI similarity score</li>
              <li>Condition & history</li>
              <li>Market value delta</li>
            </ul>
          </div>

          <div className="feature-card">
            <div className="feature-card-num">04</div>
            <div className="feature-icon"><Tag size={24} strokeWidth={1.75} /></div>
            <h3>Smart Seller Tools</h3>
            <ul className="feature-list">
              <li>AI-estimated market price</li>
              <li>Listing completeness score</li>
              <li>Price simulation tool</li>
              <li>Market comparison data</li>
            </ul>
          </div>
        </div>
      </section>

      {/* ── Footer ── */}
      <footer className="footer">
        <div className="footer-content">
          <div className="footer-brand">
            <h2>CarHub<span> AI</span></h2>
            <ul className="footer-brand-list">
              <li><Check size={12} strokeWidth={3} /> 750,000+ verified US car listings</li>
              <li><Check size={12} strokeWidth={3} /> 5 ML models for price prediction</li>
              <li><Check size={12} strokeWidth={3} /> Free & always available 24/7</li>
            </ul>
            <div className="footer-brand-badge">
              <span>750,000+</span> verified US car listings
            </div>
          </div>

          <div className="footer-links">
            <h3>Explore</h3>
            <a href="#home">Home</a>
            <a href="#car-search">Find Cars</a>
            <a href="#car-recommendations">Recommendations</a>
            <a href="#price-prediction">Price Prediction</a>
            <a href="#smart-seller-assistant">Seller Assistant</a>
            <a href="#features">Features</a>
          </div>

          <div className="footer-contact">
            <h3>AI Tools</h3>
            <a href="#car-search">Smart Car Search</a>
            <a href="#price-prediction">AI Price Prediction</a>
            <a href="#car-search">Vehicle Comparison</a>
            <a href="#car-recommendations">Car Recommendations</a>
            <a href="#car-search">Similar Cars Finder</a>
            <a href="#smart-seller-assistant">Smart Seller Assistant</a>
          </div>
        </div>

        <div className="footer-bottom">
          <p>&copy; {new Date().getFullYear()} CarHub AI. All rights reserved.</p>
          <span className="footer-bottom-accent">POWERED BY AI</span>
        </div>
      </footer>
    </div>
  )
}

export default App
