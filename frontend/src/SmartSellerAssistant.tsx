
import { useState, type FormEvent } from 'react'
import { BarChart2 } from 'lucide-react'
import './SmartSellerAssistant.css'
import {
  manufacturers,
  modelsByManufacturer,
  YEARS,
  EXACT_MILEAGE_OPTIONS,
  ASKING_PRICE_OPTIONS,
  ENGINE_SIZES,
  CYLINDERS,
  GEARS,
} from './carData'

const API_URL = import.meta.env.VITE_API_URL || 'https://carhub-api-den8.onrender.com'

interface SellerForm {
  manufacturer: string
  model: string
  year: string
  mileage: string
  price: string
  engine_size: string
  cylinders: string
  gears: string
  transmission_type: string
  fuel_type_clean: string
  drivetrain_clean: string
  accident_status: string
  turbo: boolean
  is_supercharged: boolean
  is_hybrid: boolean
  is_electric: boolean
}

interface SellerResponse {
  seller_price: number
  total_competitors: number
  competitive_price_range: {
    lower_price: number
    median_price: number
    upper_price: number
  }
  price_position: {
    cheaper_cars: number
    equal_cars: number
    expensive_cars: number
    cheaper_percentage: number
    rank: number
  }
  listing_completeness: {
    score: number
    missing_fields: string[]
  }
  price_anomaly: string
  price_simulation: {
    price: number
    cheaper_percentage: number
    rank: number
  }[]
}

const initialForm: SellerForm = {
  manufacturer: '',
  model: '',
  year: '',
  mileage: '',
  price: '',
  engine_size: '',
  cylinders: '',
  gears: '',
  transmission_type: '',
  fuel_type_clean: '',
  drivetrain_clean: '',
  accident_status: '',
  turbo: false,
  is_supercharged: false,
  is_hybrid: false,
  is_electric: false,
}

const money = (value: number) =>
  new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
    maximumFractionDigits: 0,
  }).format(value)

function SmartSellerAssistant() {
  const [form, setForm] = useState<SellerForm>(initialForm)
  const [result, setResult] = useState<SellerResponse | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const updateField = (
    field: keyof SellerForm,
    value: string | boolean,
  ) => {
    setForm((previous) => ({ ...previous, [field]: value }))
  }

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    setError('')
    setResult(null)
    setLoading(true)

    const optionalNumber = (value: string) =>
      value.trim() === '' ? null : Number(value)

    const payload = {
      manufacturer: form.manufacturer.trim(),
      model: form.model.trim(),
      year: Number(form.year),
      mileage: Number(form.mileage),
      price: Number(form.price),
      simulation_prices: [-0.10, -0.05, 0, 0.05, 0.10].map(
        (change) => Math.round(Number(form.price) * (1 + change))
      ),
      engine_size: optionalNumber(form.engine_size),
      cylinders: optionalNumber(form.cylinders),
      gears: optionalNumber(form.gears),
      transmission_type: form.transmission_type || null,
      fuel_type_clean: form.fuel_type_clean || null,
      drivetrain_clean: form.drivetrain_clean || null,
      accident_status: form.accident_status || null,
      turbo: Number(form.turbo),
      is_supercharged: Number(form.is_supercharged),
      is_hybrid: Number(form.is_hybrid),
      is_electric: Number(form.is_electric),
    }

    try {
      let response: Response | null = null
      for (let attempt = 0; attempt < 3; attempt++) {
        try {
          response = await fetch(`${API_URL}/smart-seller-assistant`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload),
          })
          break
        } catch {
          if (attempt < 2) {
            setError('Server is starting up, retrying...')
            await new Promise(r => setTimeout(r, 15000))
          }
        }
      }
      if (!response) throw new Error('Server unavailable — please try again in a moment.')

      const data = await response.json()

      if (!response.ok) {
        throw new Error(
          typeof data.detail === 'string'
            ? data.detail
            : 'Unable to analyze this vehicle.',
        )
      }

      if (data.errors?.length) {
        throw new Error(data.errors.join(', '))
      }

      if (data.message) {
        throw new Error(data.message)
      }

      setResult(data as SellerResponse)
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : 'Something went wrong. Please try again.',
      )
    } finally {
      setLoading(false)
    }
  }

  const handleReset = () => {
    setForm(initialForm)
    setResult(null)
    setError('')
  }

  return (
    <section className="seller-section" id="smart-seller-assistant">
      <div className="seller-header">
        <span className="seller-tag">AI-POWERED SELLER TOOLS</span>
        <h2>
          Smart Seller <span>Assistant</span>
        </h2>
        <p>
          Analyze your car listing, compare it with similar vehicles,
          and understand where your asking price stands in the market.
        </p>
      </div>

      <div className="seller-layout">
        <form className="seller-form" onSubmit={handleSubmit}>
          <div className="seller-form-heading">
            <h3>Vehicle Information</h3>
            <p>Enter your vehicle details to get a market analysis.</p>
          </div>

          <div className="seller-fields">
            <label>
              Manufacturer *
              <select
                required
                value={form.manufacturer}
                onChange={(e) => setForm(prev => ({ ...prev, manufacturer: e.target.value, model: '' }))}
              >
                <option value="">Select Manufacturer</option>
                {manufacturers.map(m => <option key={m} value={m}>{m}</option>)}
              </select>
            </label>

            <label>
              Model *
              <select
                required
                value={form.model}
                onChange={(e) => updateField('model', e.target.value)}
                disabled={!form.manufacturer}
              >
                <option value="">{form.manufacturer ? 'Select Model' : 'Select manufacturer first'}</option>
                {(modelsByManufacturer[form.manufacturer] || []).map(m => <option key={m} value={m}>{m}</option>)}
              </select>
            </label>

            <label>
              Year *
              <select
                required
                value={form.year}
                onChange={(e) => updateField('year', e.target.value)}
              >
                <option value="">Select Year</option>
                {YEARS.map(y => <option key={y} value={y}>{y}</option>)}
              </select>
            </label>

            <label>
              Mileage *
              <select
                required
                value={form.mileage}
                onChange={(e) => updateField('mileage', e.target.value)}
              >
                <option value="">Select Mileage</option>
                {EXACT_MILEAGE_OPTIONS.map(m => <option key={m.value} value={m.value}>{m.label}</option>)}
              </select>
            </label>

            <label className="seller-full">
              Asking Price (USD) *
              <select
                required
                value={form.price}
                onChange={(e) => updateField('price', e.target.value)}
              >
                <option value="">Select Asking Price</option>
                {ASKING_PRICE_OPTIONS.map(p => <option key={p.value} value={p.value}>{p.label}</option>)}
              </select>
            </label>
          </div>

          <div className="seller-divider" />

          <h3>Engine Details</h3>
          <div className="seller-fields">
            <label>
              Engine Size (L)
              <select value={form.engine_size} onChange={(e) => updateField('engine_size', e.target.value)}>
                <option value="">Select Size</option>
                {ENGINE_SIZES.map(s => <option key={s} value={s}>{s}L</option>)}
              </select>
            </label>

            <label>
              Cylinders
              <select value={form.cylinders} onChange={(e) => updateField('cylinders', e.target.value)}>
                <option value="">Select Cylinders</option>
                {CYLINDERS.map(c => <option key={c} value={c}>{c} Cylinders</option>)}
              </select>
            </label>

            <label>
              Gears
              <select value={form.gears} onChange={(e) => updateField('gears', e.target.value)}>
                <option value="">Select Gears</option>
                {GEARS.map(g => <option key={g} value={g}>{g}-Speed</option>)}
              </select>
            </label>
          </div>

          <div className="seller-divider" />

          <h3>Vehicle Specifications</h3>
          <div className="seller-fields">
            <label>
              Transmission
              <select
                value={form.transmission_type}
                onChange={(e) => updateField('transmission_type', e.target.value)}
              >
                <option value="">Select transmission</option>
                <option value="Automatic">Automatic</option>
                <option value="Manual">Manual</option>
                <option value="CVT">CVT</option>
              </select>
            </label>

            <label>
              Fuel Type
              <select
                value={form.fuel_type_clean}
                onChange={(e) => updateField('fuel_type_clean', e.target.value)}
              >
                <option value="">Select fuel type</option>
                <option value="Gasoline">Gasoline</option>
                <option value="Diesel">Diesel</option>
                <option value="Hybrid">Hybrid</option>
                <option value="Electric">Electric</option>
              </select>
            </label>

            <label>
              Drivetrain
              <select
                value={form.drivetrain_clean}
                onChange={(e) => updateField('drivetrain_clean', e.target.value)}
              >
                <option value="">Select drivetrain</option>
                <option value="FWD">FWD</option>
                <option value="RWD">RWD</option>
                <option value="AWD">AWD</option>
                <option value="4WD">4WD</option>
              </select>
            </label>

            <label>
              Accident Status
              <select
                value={form.accident_status}
                onChange={(e) => updateField('accident_status', e.target.value)}
              >
                <option value="">Select status</option>
                <option value="None reported">No accidents reported</option>
                <option value="At least 1 accident or damage reported">
                  Accident or damage reported
                </option>
              </select>
            </label>
          </div>

          <div className="seller-divider" />

          <h3>Additional Features</h3>
          <div className="seller-checkboxes">
            {([
              ['turbo', 'Turbo'],
              ['is_supercharged', 'Supercharged'],
              ['is_hybrid', 'Hybrid'],
              ['is_electric', 'Electric'],
            ] as const).map(([field, label]) => (
              <label className="seller-check" key={field}>
                <input
                  type="checkbox"
                  checked={form[field]}
                  onChange={(e) => updateField(field, e.target.checked)}
                />
                <span>{label}</span>
              </label>
            ))}
          </div>

          {error && <div className="seller-error">{error}</div>}

          <div className="seller-actions">
            <button type="submit" disabled={loading}>
              {loading ? 'Analyzing...' : 'Analyze My Listing'}
            </button>
            <button type="button" className="seller-reset" onClick={handleReset}>
              Reset
            </button>
          </div>
        </form>

        <div className="seller-results">
          {!result ? (
            <div className="seller-empty">
              <div className="seller-empty-icon">
              <BarChart2 size={36} strokeWidth={1.5} />
            </div>
              <h3>Your Market Analysis</h3>
              <p>
                Submit your vehicle information to see competitor prices,
                your market position, and listing completeness.
              </p>
            </div>
          ) : (
            <>
              <div className="seller-result-heading">
                <span className="seller-tag">ANALYSIS COMPLETE</span>
                <h3>Market Overview</h3>
                <p>
                  Based on {result.total_competitors} similar vehicles.
                </p>
              </div>

              <div className="seller-price-card">
                <span>Your Asking Price</span>
                <strong>{money(result.seller_price)}</strong>
                <small>Market median: {money(result.competitive_price_range.median_price)}</small>
              </div>

              <div className="seller-range-card">
                <h4>Competitive Price Range</h4>
                <div className="seller-range-values">
                  <div>
                    <small>Lower Range</small>
                    <strong>{money(result.competitive_price_range.lower_price)}</strong>
                  </div>
                  <div>
                    <small>Market Median</small>
                    <strong>{money(result.competitive_price_range.median_price)}</strong>
                  </div>
                  <div>
                    <small>Upper Range</small>
                    <strong>{money(result.competitive_price_range.upper_price)}</strong>
                  </div>
                </div>
              </div>

              <div className="seller-metrics">
                <div className="seller-metric">
                  <span>Your Price Rank</span>
                  <strong>
                    {result.price_position.rank} / {result.total_competitors}
                  </strong>
                </div>
                <div className="seller-metric">
                  <span>Cheaper Listings</span>
                  <strong>{result.price_position.cheaper_percentage}%</strong>
                </div>
                <div className="seller-metric">
                  <span>Listing Completeness</span>
                  <strong>{result.listing_completeness.score}%</strong>
                </div>
              </div>

              <div className="seller-completeness">
                <div className="seller-progress-track">
                  <div
                    className="seller-progress-fill"
                    style={{ width: `${result.listing_completeness.score}%` }}
                  />
                </div>
                <h4>Missing Information</h4>
                {result.listing_completeness.missing_fields.length === 0 ? (
                  <p className="seller-success">Your listing has all evaluated details.</p>
                ) : (
                  <ul>
                    {result.listing_completeness.missing_fields.map((field) => (
                      <li key={field}>{field.replaceAll('_', ' ')}</li>
                    ))}
                  </ul>
                )}
              </div>

              <div className="seller-anomaly">
                <span>Price Anomaly Detection</span>
                <strong>{result.price_anomaly}</strong>
              </div>

              <div className="seller-simulation">
                <h4>Price Simulation</h4>
                <p>Compare how different asking prices rank against similar vehicles.</p>
                <div className="seller-simulation-list">
                  {result.price_simulation?.map((scenario) => (
                    <div className="seller-simulation-item" key={scenario.price}>
                      <strong>{money(scenario.price)}</strong>
                      <span>Rank: {scenario.rank} / {result.total_competitors}</span>
                      <span>{scenario.cheaper_percentage}% cheaper listings</span>
                    </div>
                  ))}
                </div>
              </div>
            </>
          )}
        </div>
      </div>
    </section>
  )
}

export default SmartSellerAssistant

