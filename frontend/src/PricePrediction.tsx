
import { useState, type FormEvent } from 'react'
import './PricePrediction.css'
import {
  manufacturers,
  modelsByManufacturer,
  YEARS,
  EXACT_MILEAGE_OPTIONS,
  PREDICT_ENGINE_OPTIONS,
  DRIVER_RATINGS,
  REVIEW_COUNTS,
} from './carData'

const API_URL = import.meta.env.VITE_API_URL || 'https://carhub-api-den8.onrender.com'

interface PredictionForm {
  manufacturer: string
  model: string
  year: string
  mileage: string
  engine: string
  transmission: string
  drivetrain: string
  fuel_type: string
  accidents_or_damage: string
  one_owner: string
  personal_use_only: string
  driver_rating: string
  driver_reviews_num: string
}

interface PredictionResponse {
  predicted_price: number
  currency?: string
}

const initialForm: PredictionForm = {
  manufacturer: '',
  model: '',
  year: '',
  mileage: '',
  engine: '',
  transmission: 'Automatic',
  drivetrain: 'AWD',
  fuel_type: 'Gasoline',
  accidents_or_damage: 'None reported',
  one_owner: '1',
  personal_use_only: '1',
  driver_rating: '4.5',
  driver_reviews_num: '0',
}

function PricePrediction() {
  const [form, setForm] = useState<PredictionForm>(initialForm)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [result, setResult] = useState<PredictionResponse | null>(null)

  const updateField = (
    field: keyof PredictionForm,
    value: string
  ) => {
    setForm(previous => ({
      ...previous,
      [field]: value,
    }))
  }

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()

    if (loading) return

    setError('')
    setResult(null)

    const year = Number(form.year)
    const mileage = Number(form.mileage)
    const driverRating = Number(form.driver_rating)
    const reviewsNumber = Number(form.driver_reviews_num)

    if (!form.manufacturer.trim() || !form.model.trim()) {
      setError('Please enter the car manufacturer and model.')
      return
    }

    if (!form.year || !form.mileage || !form.engine.trim()) {
      setError('Please complete all required car information.')
      return
    }

    if (!Number.isFinite(year) || year < 1980 || year > new Date().getFullYear() + 1) {
      setError('Please enter a valid manufacturing year.')
      return
    }

    if (!Number.isFinite(mileage) || mileage < 0) {
      setError('Please enter a valid mileage.')
      return
    }

    if (!Number.isFinite(driverRating) || driverRating < 0 || driverRating > 5) {
      setError('Driver rating must be between 0 and 5.')
      return
    }

    if (!Number.isInteger(reviewsNumber) || reviewsNumber < 0) {
      setError('Please enter a valid whole number of driver reviews.')
      return
    }

    const accidentValue =
      form.accidents_or_damage === 'None reported'
        ? 0
        : form.accidents_or_damage === 'Accident reported'
          ? 1
          : 2

    const payload = {
      manufacturer: form.manufacturer.trim(),
      model: form.model.trim(),
      year,
      mileage,
      engine: form.engine.trim(),
      transmission: form.transmission,
      drivetrain: form.drivetrain,
      fuel_type: form.fuel_type,
      accidents_or_damage: accidentValue,
      one_owner: Number(form.one_owner),
      personal_use_only: Number(form.personal_use_only),
      driver_rating: driverRating,
      driver_reviews_num: reviewsNumber,
    }

    setLoading(true)

    try {
      let response: Response | null = null
      for (let attempt = 0; attempt < 4; attempt++) {
        try {
          response = await fetch(`${API_URL}/predict-price`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload),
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
        let message = 'Unable to predict the car price.'

        if (typeof data.detail === 'string') {
          message = data.detail
        } else if (Array.isArray(data.detail)) {
          message = data.detail
            .map((item: { msg?: string }) => item.msg || 'Invalid input')
            .join(', ')
        }

        throw new Error(message)
      }

      if (typeof data.predicted_price !== 'number') {
        throw new Error('The server returned an invalid prediction.')
      }

      setResult({
        predicted_price: data.predicted_price,
        currency: data.currency || 'USD',
      })
    } catch (err) {
      if (err instanceof TypeError) {
        setError('Cannot connect to the server. Make sure the backend is running.')
      } else {
        setError(
          err instanceof Error
            ? err.message
            : 'Something went wrong. Please try again.'
        )
      }
    } finally {
      setLoading(false)
    }
  }

  const resetForm = () => {
    setForm(initialForm)
    setResult(null)
    setError('')
  }

  const formattedPrice = result
    ? new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: result.currency || 'USD',
        maximumFractionDigits: 0,
      }).format(result.predicted_price)
    : ''

  return (
    <section className="prediction-section">
      <div className="prediction-container">
        <div className="prediction-header">
          <span className="prediction-tag">MACHINE LEARNING POWERED</span>
          <h2>
            AI Car Price <span>Prediction</span>
          </h2>
          <p>
            Enter your car details and let our XGBoost model estimate its
            market value.
          </p>
        </div>

        <div className="prediction-card">
          <div className="prediction-card-top">
            <div>
              <span className="prediction-model-label">MODEL</span>
              <h3>Vehicle Price Estimator</h3>
            </div>
            <div className="prediction-model-icon">AI</div>
          </div>

          <form className="prediction-form" onSubmit={handleSubmit}>
            <div className="prediction-form-heading">
              <span>01</span>
              <div>
                <h3>Vehicle Information</h3>
                <p>Tell us about the car you want to evaluate.</p>
              </div>
            </div>

            <div className="prediction-fields">
              <div className="prediction-field">
                <label htmlFor="prediction-manufacturer">Manufacturer *</label>
                <select
                  id="prediction-manufacturer"
                  value={form.manufacturer}
                  onChange={e => setForm(prev => ({ ...prev, manufacturer: e.target.value, model: '' }))}
                  required
                >
                  <option value="">Select Manufacturer</option>
                  {manufacturers.map(m => <option key={m} value={m}>{m}</option>)}
                </select>
              </div>

              <div className="prediction-field">
                <label htmlFor="prediction-model">Model *</label>
                <select
                  id="prediction-model"
                  value={form.model}
                  onChange={e => updateField('model', e.target.value)}
                  disabled={!form.manufacturer}
                  required
                >
                  <option value="">{form.manufacturer ? 'Select Model' : 'Select manufacturer first'}</option>
                  {(modelsByManufacturer[form.manufacturer] || []).map(m => <option key={m} value={m}>{m}</option>)}
                </select>
              </div>

              <div className="prediction-field">
                <label htmlFor="prediction-year">Year *</label>
                <select
                  id="prediction-year"
                  value={form.year}
                  onChange={e => updateField('year', e.target.value)}
                  required
                >
                  <option value="">Select Year</option>
                  {YEARS.map(y => <option key={y} value={y}>{y}</option>)}
                </select>
              </div>

              <div className="prediction-field">
                <label htmlFor="prediction-mileage">Mileage *</label>
                <select
                  id="prediction-mileage"
                  value={form.mileage}
                  onChange={e => updateField('mileage', e.target.value)}
                  required
                >
                  <option value="">Select Mileage</option>
                  {EXACT_MILEAGE_OPTIONS.map(m => <option key={m.value} value={m.value}>{m.label}</option>)}
                </select>
              </div>

              <div className="prediction-field prediction-full-width">
                <label htmlFor="prediction-engine">Engine *</label>
                <select
                  id="prediction-engine"
                  value={form.engine}
                  onChange={e => updateField('engine', e.target.value)}
                  required
                >
                  <option value="">Select Engine</option>
                  {PREDICT_ENGINE_OPTIONS.map(e => <option key={e} value={e}>{e}</option>)}
                </select>
              </div>

              <div className="prediction-field">
                <label htmlFor="prediction-transmission">Transmission</label>
                <select
                  id="prediction-transmission"
                  value={form.transmission}
                  onChange={e => updateField('transmission', e.target.value)}
                >
                  <option value="Automatic">Automatic</option>
                  <option value="Manual">Manual</option>
                  <option value="CVT">CVT</option>
                </select>
              </div>

              <div className="prediction-field">
                <label htmlFor="prediction-drivetrain">Drivetrain</label>
                <select
                  id="prediction-drivetrain"
                  value={form.drivetrain}
                  onChange={e => updateField('drivetrain', e.target.value)}
                >
                  <option value="FWD">FWD</option>
                  <option value="RWD">RWD</option>
                  <option value="AWD">AWD</option>
                  <option value="4WD">4WD</option>
                </select>
              </div>

              <div className="prediction-field">
                <label htmlFor="prediction-fuel">Fuel Type</label>
                <select
                  id="prediction-fuel"
                  value={form.fuel_type}
                  onChange={e => updateField('fuel_type', e.target.value)}
                >
                  <option value="Gasoline">Gasoline</option>
                  <option value="Diesel">Diesel</option>
                  <option value="Hybrid">Hybrid</option>
                  <option value="Electric">Electric</option>
                  <option value="Plug-In Hybrid">Plug-In Hybrid</option>
                </select>
              </div>

              <div className="prediction-field">
                <label htmlFor="prediction-accidents">Accident History</label>
                <select
                  id="prediction-accidents"
                  value={form.accidents_or_damage}
                  onChange={e => updateField('accidents_or_damage', e.target.value)}
                >
                  <option value="None reported">No reported accidents</option>
                  <option value="Accident reported">Accident reported</option>
                  <option value="Damage reported">Damage reported</option>
                </select>
              </div>
            </div>

            <div className="prediction-form-heading prediction-second-heading">
              <span>02</span>
              <div>
                <h3>Ownership &amp; Ratings</h3>
                <p>Additional details help improve the estimate.</p>
              </div>
            </div>

            <div className="prediction-fields">
              <div className="prediction-field">
                <label htmlFor="prediction-owner">One Owner</label>
                <select
                  id="prediction-owner"
                  value={form.one_owner}
                  onChange={e => updateField('one_owner', e.target.value)}
                >
                  <option value="1">Yes</option>
                  <option value="0">No</option>
                </select>
              </div>

              <div className="prediction-field">
                <label htmlFor="prediction-personal">Personal Use Only</label>
                <select
                  id="prediction-personal"
                  value={form.personal_use_only}
                  onChange={e => updateField('personal_use_only', e.target.value)}
                >
                  <option value="1">Yes</option>
                  <option value="0">No</option>
                </select>
              </div>

              <div className="prediction-field">
                <label htmlFor="prediction-rating">Driver Rating</label>
                <select
                  id="prediction-rating"
                  value={form.driver_rating}
                  onChange={e => updateField('driver_rating', e.target.value)}
                >
                  {DRIVER_RATINGS.map(r => <option key={r} value={r}>{r} / 5.0</option>)}
                </select>
              </div>

              <div className="prediction-field">
                <label htmlFor="prediction-reviews">Number of Reviews</label>
                <select
                  id="prediction-reviews"
                  value={form.driver_reviews_num}
                  onChange={e => updateField('driver_reviews_num', e.target.value)}
                >
                  {REVIEW_COUNTS.map(r => <option key={r.value} value={r.value}>{r.label}</option>)}
                </select>
              </div>
            </div>

            {error && (
              <div className="prediction-error" role="alert">
                <span>!</span>
                {error}
              </div>
            )}

            <div className="prediction-actions">
              <button
                type="submit"
                className="prediction-submit"
                disabled={loading}
              >
                {loading ? (
                  <>
                    <span className="prediction-spinner" />
                    Predicting Price...
                  </>
                ) : (
                  <>
                    Predict Car Price
                    <span className="prediction-arrow">{'→'}</span>
                  </>
                )}
              </button>

              <button
                type="button"
                className="prediction-reset"
                onClick={resetForm}
                disabled={loading}
              >
                Reset
              </button>
            </div>
          </form>

          {result && (
            <div className="prediction-result" aria-live="polite">
              <div className="prediction-result-icon">{'✔'}</div>
              <div className="prediction-result-text">
                <span>ESTIMATED MARKET VALUE</span>
                <h3>{formattedPrice}</h3>
                <p>Based on the vehicle information you provided.</p>
              </div>
              <div className="prediction-result-badge">AI Estimate</div>
            </div>
          )}
        </div>

        <p className="prediction-disclaimer">
          This estimate is generated by a machine learning model and should
          be used as a guide, not as a guaranteed selling price.
        </p>
      </div>
    </section>
  )
}

export default PricePrediction
