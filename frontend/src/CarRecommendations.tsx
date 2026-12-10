import { useState, type FormEvent } from 'react'
import './CarRecommendations.css'
import { manufacturers, YEARS, PRICE_OPTIONS, MILEAGE_OPTIONS, TOLERANCE_OPTIONS } from './carData'

const API_URL = import.meta.env.VITE_API_URL || 'https://carhub-api-den8.onrender.com'

interface Recommendation {
  manufacturer: string
  model: string
  year: number
  price: number
  mileage: number
  fuel_type?: string | null
  transmission?: string | null
  drivetrain?: string | null
  engine?: string | null
  accident_status?: string | null
  seller_name?: string | null
  seller_rating?: number | null
  driver_rating?: number | null
  recommendation_score: number
  price_score?: number
  mileage_score?: number
  year_score?: number
  accident_score?: number
}

interface RecommendationResponse {
  count: number
  results: Recommendation[]
}

interface RecommendationFilters {
  budget: string
  tolerance: string
  min_year: string
  max_mileage: string
  manufacturer: string
  fuel_type: string
  accident_free: boolean
  top_n: string
}

const initialFilters: RecommendationFilters = {
  budget: '20000',
  tolerance: '5000',
  min_year: '2015',
  max_mileage: '100000',
  manufacturer: '',
  fuel_type: '',
  accident_free: true,
  top_n: '5'
}

function formatNumber(value: number | null | undefined): string {
  if (value == null || !Number.isFinite(value)) return 'N/A'
  return value.toLocaleString('en-US', { maximumFractionDigits: 0 })
}

function formatPrice(value: number | null | undefined): string {
  if (value == null || !Number.isFinite(value)) return 'N/A'
  return new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD', maximumFractionDigits: 0 }).format(value)
}

function CarRecommendations() {
  const [filters, setFilters] = useState(initialFilters)
  const [results, setResults] = useState<Recommendation[]>([])
  const [loading, setLoading] = useState(false)
  const [searched, setSearched] = useState(false)
  const [error, setError] = useState('')

  const updateFilter = (
    key: keyof RecommendationFilters,
    value: string | boolean
  ) => {
    setFilters(previous => ({ ...previous, [key]: value }))
  }

  const findRecommendations = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    setLoading(true)
    setError('')
    setSearched(false)

    const body = JSON.stringify({
      budget: Number(filters.budget),
      tolerance: Number(filters.tolerance),
      min_year: Number(filters.min_year),
      max_mileage: Number(filters.max_mileage),
      manufacturer: filters.manufacturer || null,
      fuel_type: filters.fuel_type || null,
      accident_free: filters.accident_free,
      top_n: Number(filters.top_n)
    })

    try {
      let response: Response | null = null
      for (let attempt = 0; attempt < 4; attempt++) {
        try {
          response = await fetch(`${API_URL}/recommend-cars`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body,
          })
          break
        } catch {
          if (attempt < 3) {
            setError('Server is starting up, retrying...')
            await new Promise(r => setTimeout(r, 15000))
          }
        }
      }
      if (!response) throw new Error('Server unavailable — please try again in a moment.')

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Could not get car recommendations.')
      }

      const payload = data as RecommendationResponse
      setResults(payload.results || [])
      setSearched(true)
    } catch (err) {
      setError(
        err instanceof Error ? err.message : 'Something went wrong.'
      )
      setResults([])
    } finally {
      setLoading(false)
    }
  }

  return (
    <section className="recommendations-section" id="car-recommendations">
      <div className="recommendations-header">
        <span className="recommendations-tag">AI POWERED</span>
        <h2>Find Your <span>Best Match</span></h2>
        <p>
          Tell us what you need. Our recommendation system will rank
          cars according to your budget and preferences.
        </p>
      </div>

      <form className="recommendations-form" onSubmit={findRecommendations}>
        <div className="recommendations-fields">
          <div className="recommendation-field">
            <label htmlFor="rec-budget">Your Budget</label>
            <select
              id="rec-budget"
              required
              value={filters.budget}
              onChange={e => updateFilter('budget', e.target.value)}
            >
              {PRICE_OPTIONS.map(p => <option key={p.value} value={p.value}>{p.label}</option>)}
            </select>
          </div>

          <div className="recommendation-field">
            <label htmlFor="rec-tolerance">Price Tolerance</label>
            <select
              id="rec-tolerance"
              required
              value={filters.tolerance}
              onChange={e => updateFilter('tolerance', e.target.value)}
            >
              {TOLERANCE_OPTIONS.map(t => <option key={t.value} value={t.value}>{t.label}</option>)}
            </select>
          </div>

          <div className="recommendation-field">
            <label htmlFor="rec-year">Minimum Year</label>
            <select
              id="rec-year"
              required
              value={filters.min_year}
              onChange={e => updateFilter('min_year', e.target.value)}
            >
              {YEARS.map(y => <option key={y} value={y}>{y}</option>)}
            </select>
          </div>

          <div className="recommendation-field">
            <label htmlFor="rec-mileage">Maximum Mileage</label>
            <select
              id="rec-mileage"
              required
              value={filters.max_mileage}
              onChange={e => updateFilter('max_mileage', e.target.value)}
            >
              {MILEAGE_OPTIONS.map(m => <option key={m.value} value={m.value}>{m.label}</option>)}
            </select>
          </div>

          <div className="recommendation-field">
            <label htmlFor="rec-manufacturer">Manufacturer</label>
            <select
              id="rec-manufacturer"
              value={filters.manufacturer}
              onChange={e => updateFilter('manufacturer', e.target.value)}
            >
              <option value="">Any Manufacturer</option>
              {manufacturers.map(item => (
                <option key={item} value={item}>{item}</option>
              ))}
            </select>
          </div>

          <div className="recommendation-field">
            <label htmlFor="rec-fuel">Fuel Type</label>
            <select
              id="rec-fuel"
              value={filters.fuel_type}
              onChange={e => updateFilter('fuel_type', e.target.value)}
            >
              <option value="">Any Fuel Type</option>
              <option value="Gasoline">Gasoline</option>
              <option value="Diesel">Diesel</option>
              <option value="Hybrid">Hybrid</option>
              <option value="Electric">Electric</option>
              <option value="E85 Flex Fuel">E85 Flex Fuel</option>
            </select>
          </div>

          <div className="recommendation-field">
            <label htmlFor="rec-count">Number of Results</label>
            <select
              id="rec-count"
              value={filters.top_n}
              onChange={e => updateFilter('top_n', e.target.value)}
            >
              <option value="5">5 Cars</option>
              <option value="10">10 Cars</option>
              <option value="15">15 Cars</option>
              <option value="20">20 Cars</option>
            </select>
          </div>
        </div>

        <label className="recommendation-checkbox">
          <input
            type="checkbox"
            checked={filters.accident_free}
            onChange={e => updateFilter('accident_free', e.target.checked)}
          />
          <span>Only show cars with no reported accidents</span>
        </label>

        <button
          type="submit"
          className="recommendations-submit"
          disabled={loading}
        >
          {loading ? 'Finding Your Best Matches...' : 'Find Recommended Cars'}
        </button>
      </form>

      {error && <div className="recommendations-error">{error}</div>}

      {searched && !error && (
        <div className="recommendations-results">
          <div className="recommendations-results-heading">
            <h3>Recommended Cars</h3>
            <span>{results.length} cars found</span>
          </div>

          {results.length === 0 ? (
            <div className="recommendations-empty">
              No cars matched your preferences. Try increasing your
              budget tolerance or changing your filters.
            </div>
          ) : (
            <div className="recommendations-grid">
              {results.map((car, index) => (
                <article
                  className="recommendation-card"
                  key={`${car.manufacturer}-${car.model}-${car.year}-${index}`}
                >
                  <div className="recommendation-card-top">
                    <span className="recommendation-rank">
                      #{index + 1} Recommended
                    </span>
                    <span className="recommendation-score">
                      {(Number(car.recommendation_score) * 100).toFixed(1)}% Match
                    </span>
                  </div>

                  <div className="recommendation-car-title">
                    <h4>{car.manufacturer} {car.model}</h4>
                    <span>{car.year}</span>
                  </div>

                  <p className="recommendation-price">
                    {formatPrice(car.price)}
                  </p>

                  <div className="recommendation-specs">
                    <span>Mileage: {formatNumber(car.mileage)} mi</span>
                    <span>Fuel: {car.fuel_type || 'N/A'}</span>
                    <span>Transmission: {car.transmission || 'N/A'}</span>
                    <span>Drive: {car.drivetrain || 'N/A'}</span>
                  </div>

                  <div className="recommendation-accident">
                    <span>Accident History</span>
                    <strong>{car.accident_status || 'Unknown'}</strong>
                  </div>

                  <div className="recommendation-score-details">
                    <span>Price: {car.price_score != null ? (car.price_score * 100).toFixed(0) + '%' : 'N/A'}</span>
                    <span>Mileage: {car.mileage_score != null ? (car.mileage_score * 100).toFixed(0) + '%' : 'N/A'}</span>
                    <span>Year: {car.year_score != null ? (car.year_score * 100).toFixed(0) + '%' : 'N/A'}</span>
                  </div>

                  {car.seller_name && (
                    <p className="recommendation-seller">
                      Seller: {car.seller_name}
                    </p>
                  )}
                </article>
              ))}
            </div>
          )}
        </div>
      )}
    </section>
  )
}

export default CarRecommendations

