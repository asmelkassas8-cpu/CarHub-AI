
import { useEffect, useState, type FormEvent } from 'react'
import './CarSearch.css'
import {
  manufacturers,
  modelsByManufacturer,
  YEARS,
  PRICE_OPTIONS,
  MILEAGE_OPTIONS,
  SEARCH_ENGINE_OPTIONS,
  EXTERIOR_COLORS,
  INTERIOR_COLORS,
} from './carData'

interface Car {
  id: number
  manufacturer: string
  model: string
  year: number
  price: number
  mileage: number
  engine?: string | null
  transmission?: string | null
  fuel_type?: string | null
  drivetrain?: string | null
  mpg?: string | null
  exterior_color?: string | null
  interior_color?: string | null
  accident_status?: string | null
  one_owner?: number | null
  personal_use_only?: number | null
  seller_name?: string | null
  seller_rating?: number | null
  driver_rating?: number | null
}

interface CarsResponse {
  total: number
  count: number
  cars: Car[]
}

interface ComparisonCar extends Car {
  rank: number
  topsis_score: number
}

interface CompareResponse {
  used_criteria: string[]
  cars: ComparisonCar[]
}

interface SimilarCar {
  manufacturer: string
  model: string
  year: number
  price: number
  mileage: number
  distance: number
}

interface SimilarCarsResponse {
  count: number
  results: SimilarCar[]
}

interface SearchFilters {
  q: string
  manufacturer: string
  model: string
  min_year: string
  max_year: string
  min_price: string
  max_price: string
  max_mileage: string
  transmission: string
  fuel_type: string
  accident_status: string
  drivetrain: string
  engine: string
  exterior_color: string
  interior_color: string
  one_owner: string
  personal_use_only: string
}

const API_URL = import.meta.env.VITE_API_URL || 'https://carhub-api-den8.onrender.com'
const PAGE_SIZE = 20


const emptyFilters: SearchFilters = {
  q: '',
  manufacturer: '',
  model: '',
  min_year: '',
  max_year: '',
  min_price: '',
  max_price: '',
  max_mileage: '',
  transmission: '',
  fuel_type: '',
  accident_status: '',
  drivetrain: '',
  engine: '',
  exterior_color: '',
  interior_color: '',
  one_owner: '',
  personal_use_only: '',
}

function normalize(value: string): string {
  return value.toLowerCase().replace(/[^a-z0-9]/g, '')
}

const carImages: {
  manufacturer: string
  keywords: string[]
  image: string
}[] = [
  // Ford
  { manufacturer: 'Ford', keywords: ['fusion'], image: 'Ford_Fusion_SE.jpg' },
  { manufacturer: 'Ford', keywords: ['focus'], image: 'Ford_Focus_SE.jpg' },
  { manufacturer: 'Ford', keywords: ['f150'], image: 'Ford_F_150_XLT.jpg' },
  { manufacturer: 'Ford', keywords: ['edge'], image: 'Ford_Edge_SEL.jpg' },
  { manufacturer: 'Ford', keywords: ['escape'], image: 'Ford_Escape_SE.jpg' },
  { manufacturer: 'Ford', keywords: ['explorer'], image: 'Ford_Explorer_XLT.jpg' },
  { manufacturer: 'Ford', keywords: ['ranger'], image: 'Ford_Ranger_XLT.jpg' },
  { manufacturer: 'Ford', keywords: ['transit'], image: 'Ford_Transit_250.jpg' },

  // Toyota
  { manufacturer: 'Toyota', keywords: ['corolla'], image: 'Toyota_Corolla_LE.jpg' },
  { manufacturer: 'Toyota', keywords: ['camry'], image: 'Toyota_Camry.jpg' },
  { manufacturer: 'Toyota', keywords: ['rav4'], image: 'Toyota_RAV4.jpg' },

  // Kia
  { manufacturer: 'Kia', keywords: ['sportage'], image: 'Kia_Sportage_LX.jpg' },
  { manufacturer: 'Kia', keywords: ['optima'], image: 'Kia_Optima_LX.jpg' },

  // Nissan
  { manufacturer: 'Nissan', keywords: ['sentra'], image: 'Nissan_Sentra_SV.jpg' },
  { manufacturer: 'Nissan', keywords: ['rogue'], image: 'Nissan_Rogue_SV.jpg' },

  // Mercedes-Benz
  { manufacturer: 'Mercedes-Benz', keywords: ['glc300'], image: 'Mercedes_Benz_GLC_300.jpg' },
  { manufacturer: 'Mercedes-Benz', keywords: ['cclass', 'c300'], image: 'Mercedes_Benz_C_Class_C_300.jpg' },
  { manufacturer: 'Mercedes-Benz', keywords: ['cla250', 'cla'], image: 'Mercedes_Benz_CLA_250.jpg' },
  // Chevrolet
  { manufacturer: 'Chevrolet', keywords: ['malibu'], image: 'Chevrolet_Malibu.jpg' },
  { manufacturer: 'Chevrolet', keywords: ['trax'], image: 'Chevrolet_Trax.jpg' },

  // Jeep
  { manufacturer: 'Jeep', keywords: ['wranglerunlimited'], image: 'Jeep_Wrangler_Unlimited.jpg' },
  { manufacturer: 'Jeep', keywords: ['wranglersport', 'wrangler'], image: 'Jeep_Wrangler_Sport.jpg' },
  { manufacturer: 'Jeep', keywords: ['grandcherokee'], image: 'Jeep_Grand_Cherokee.jpg' },
  { manufacturer: 'Jeep', keywords: ['renegade'], image: 'Jeep_Renegade.jpg' },

  // Lexus and Buick
  { manufacturer: 'Lexus', keywords: ['rx350'], image: 'Lexus_RX_350.jpg' },
  { manufacturer: 'Buick', keywords: ['encore'], image: 'Buick_Encore.jpg' },

  // Dodge
  { manufacturer: 'Dodge', keywords: ['grandcaravan'], image: 'Dodge_Grand_Caravan.jpg' },
  { manufacturer: 'Dodge', keywords: ['charger'], image: 'Dodge_Charger.jpg' },

  // Toyota (additional)
  { manufacturer: 'Toyota', keywords: ['tundra'], image: 'Toyota_Tundra_SR5.jpg' },
  { manufacturer: 'Toyota', keywords: ['highlander'], image: 'Toyota_Highlander.jpg' },

  // Kia (additional)
  { manufacturer: 'Kia', keywords: ['sorento'], image: 'Kia_Sorento_LX.jpg' },
  { manufacturer: 'Kia', keywords: ['forte'], image: 'Kia_Forte_LXS.jpg' },

  // Honda
  { manufacturer: 'Honda', keywords: ['odyssey'], image: 'Honda_Odyssey_EX_L.jpg' },
  { manufacturer: 'Honda', keywords: ['pilot'], image: 'Honda_Pilot.jpg' },

  // Volkswagen
  { manufacturer: 'Volkswagen', keywords: ['tiguan'], image: 'Volkswagen_Tiguan.jpg' },

  // Chrysler
  { manufacturer: 'Chrysler', keywords: ['pacifica'], image: 'Chrysler_Pacifica.jpg' },

  // Nissan (additional)
  { manufacturer: 'Nissan', keywords: ['frontier'], image: 'Nissan_Frontier.jpg' },

  // Mazda
  { manufacturer: 'Mazda', keywords: ['cx5', 'cx-5'], image: 'Mazda_CX_5.jpg' },

  // Jeep (additional)
  { manufacturer: 'Jeep', keywords: ['wranglerunlimitedsport'], image: 'Jeep_Wrangler_Unlimited_Sport.jpg' },
  { manufacturer: 'Jeep', keywords: ['compass'], image: 'Jeep_Compass.jpg' },

  // GMC
  { manufacturer: 'GMC', keywords: ['yukon'], image: 'GMC_Yukon_Denali.jpg' },
  { manufacturer: 'GMC', keywords: ['terrain'], image: 'GMC_Terrain.jpg' },
  { manufacturer: 'GMC', keywords: ['sierra'], image: 'GMC_Sierra_1500.jpg' },

  // BMW
  { manufacturer: 'BMW', keywords: ['3series', '330', '328', '320', '340'], image: 'BMW_3_Series.jpg' },
  { manufacturer: 'BMW', keywords: ['5series', '530', '540', '528', '520', '550'], image: 'BMW_5_Series.jpg' },
  { manufacturer: 'BMW', keywords: ['x3'], image: 'BMW_X3.jpg' },
  { manufacturer: 'BMW', keywords: ['x5'], image: 'BMW_X5.jpg' },

  // Subaru
  { manufacturer: 'Subaru', keywords: ['outback'], image: 'Subaru_Outback.jpg' },
  { manufacturer: 'Subaru', keywords: ['forester'], image: 'Subaru_Forester.jpg' },
  { manufacturer: 'Subaru', keywords: ['impreza'], image: 'Subaru_Impreza.jpg' },

  // Hyundai
  { manufacturer: 'Hyundai', keywords: ['elantra'], image: 'Hyundai_Elantra.jpg' },
  { manufacturer: 'Hyundai', keywords: ['sonata'], image: 'Hyundai_Sonata.jpg' },
  { manufacturer: 'Hyundai', keywords: ['tucson'], image: 'Hyundai_Tucson.jpg' },

  // RAM
  { manufacturer: 'RAM', keywords: ['1500'], image: 'RAM_1500.jpg' },

  // Audi
  { manufacturer: 'Audi', keywords: ['a4'], image: 'Audi_A4.jpg' },
  { manufacturer: 'Audi', keywords: ['q5'], image: 'Audi_Q5.jpg' },

  // Cadillac
  { manufacturer: 'Cadillac', keywords: ['xt5'], image: 'Cadillac_XT5.jpg' },
  { manufacturer: 'Cadillac', keywords: ['escalade'], image: 'Cadillac_Escalade.jpg' },

  // Land Rover
  { manufacturer: 'Land Rover', keywords: ['rangeroversport'], image: 'Land_Rover_Range_Rover_Sport.jpg' },
  { manufacturer: 'Land Rover', keywords: ['rangerover', 'range'], image: 'Land_Rover_Range_Rover.jpg' },

  // INFINITI
  { manufacturer: 'INFINITI', keywords: ['qx50'], image: 'INFINITI_QX50.jpg' },
  { manufacturer: 'INFINITI', keywords: ['qx60'], image: 'INFINITI_QX60.jpg' },

  // Lincoln
  { manufacturer: 'Lincoln', keywords: ['navigator'], image: 'Lincoln_Navigator.jpg' },

  // Volvo
  { manufacturer: 'Volvo', keywords: ['xc90'], image: 'Volvo_XC90.jpg' },
  { manufacturer: 'Volvo', keywords: ['xc60'], image: 'Volvo_XC60.jpg' },

  // Acura
  { manufacturer: 'Acura', keywords: ['tlx', 'tl'], image: 'Acura_TLX.jpg' },
  { manufacturer: 'Acura', keywords: ['mdx'], image: 'Acura_MDX.jpg' },

  // Tesla
  { manufacturer: 'Tesla', keywords: ['model3'], image: 'Tesla_Model_3.jpg' },
  { manufacturer: 'Tesla', keywords: ['modely'], image: 'Tesla_Model_Y.jpg' },

  // Mitsubishi
  { manufacturer: 'Mitsubishi', keywords: ['outlander'], image: 'Mitsubishi_Outlander.jpg' },

  // Jaguar
  { manufacturer: 'Jaguar', keywords: ['fpace'], image: 'Jaguar_F_PACE.jpg' },
  { manufacturer: 'Jaguar', keywords: ['xkr'], image: 'Jaguar_XKR.jpg' },
  { manufacturer: 'Jaguar', keywords: ['xk8', 'xk'], image: 'Jaguar_XK8.jpg' },
  { manufacturer: 'Jaguar', keywords: ['xe'], image: 'Jaguar_XE.jpg' },

  // Honda (additional)
  { manufacturer: 'Honda', keywords: ['accord'], image: 'Honda_Accord.jpg' },

  // Nissan (additional)
  { manufacturer: 'Nissan', keywords: ['altima'], image: 'Nissan_Altima.jpg' },
  { manufacturer: 'Nissan', keywords: ['murano'], image: 'Nissan_Murano.jpg' },

  // Chevrolet (additional)
  { manufacturer: 'Chevrolet', keywords: ['equinox'], image: 'Chevrolet_Equinox.jpg' },
  { manufacturer: 'Chevrolet', keywords: ['silverado'], image: 'Chevrolet_Silverado_1500.jpg' },

  // Dodge (additional)
  { manufacturer: 'Dodge', keywords: ['durango'], image: 'Dodge_Durango.jpg' },

  // Jeep (additional)
  { manufacturer: 'Jeep', keywords: ['cherokee'], image: 'Jeep_Cherokee.jpg' },

  // Volkswagen (additional)
  { manufacturer: 'Volkswagen', keywords: ['jetta'], image: 'Volkswagen_Jetta.jpg' },

  // Lexus (additional)
  { manufacturer: 'Lexus', keywords: ['es350', 'es300'], image: 'Lexus_ES_350.jpg' },
  { manufacturer: 'Lexus', keywords: ['nx300', 'nx200'], image: 'Lexus_NX_300.jpg' },

  // Mercedes-Benz (additional)
  { manufacturer: 'Mercedes-Benz', keywords: ['eclass', 'e300', 'e350', 'e400', 'e450'], image: 'Mercedes_Benz_E_Class.jpg' },
  { manufacturer: 'Mercedes-Benz', keywords: ['gle350', 'gle'], image: 'Mercedes_Benz_GLE_350.jpg' },

  // Porsche
  { manufacturer: 'Porsche', keywords: ['911', 'carrera', 'targa', 'turbo'], image: 'Porsche_911_Carrera.jpg' },
  { manufacturer: 'Porsche', keywords: ['cayenne'], image: 'Porsche_Cayenne_S.jpg' },
  { manufacturer: 'Porsche', keywords: ['macan'], image: 'Porsche_Macan_S.jpg' },

  // Honda (additional)
  { manufacturer: 'Honda', keywords: ['civic'], image: 'Honda_Civic_LX.jpg' },
  { manufacturer: 'Honda', keywords: ['crv', 'cr-v'], image: 'Honda_CR_V_EX.jpg' },
  { manufacturer: 'Honda', keywords: ['hrv', 'hr-v'], image: 'Honda_HR_V_LX.jpg' },

  // Volkswagen (additional)
  { manufacturer: 'Volkswagen', keywords: ['atlas'], image: 'Volkswagen_Atlas.jpg' },
  { manufacturer: 'Volkswagen', keywords: ['passat'], image: 'Volkswagen_Passat.jpg' },
  { manufacturer: 'Volkswagen', keywords: ['taos'], image: 'Volkswagen_Taos.jpg' },

  // Lincoln (additional)
  { manufacturer: 'Lincoln', keywords: ['nautilus'], image: 'Lincoln_Nautilus.jpg' },
  { manufacturer: 'Lincoln', keywords: ['corsair'], image: 'Lincoln_Corsair.jpg' },
  { manufacturer: 'Lincoln', keywords: ['aviator'], image: 'Lincoln_Aviator.jpg' },
  { manufacturer: 'Lincoln', keywords: ['mkz', 'mkc', 'mkx'], image: 'Lincoln_Navigator.jpg' },

  // Subaru (additional)
  { manufacturer: 'Subaru', keywords: ['crosstrek'], image: 'Subaru_Crosstrek.jpg' },

  // Toyota (additional)
  { manufacturer: 'Toyota', keywords: ['4runner'], image: 'Toyota_4Runner.jpg' },

  // Kia (additional)
  { manufacturer: 'Kia', keywords: ['soul'], image: 'Kia_Soul.jpg' },

  // Buick (additional)
  { manufacturer: 'Buick', keywords: ['enclave'], image: 'Buick_Enclave.jpg' },
  { manufacturer: 'Buick', keywords: ['envision'], image: 'Buick_Envision.jpg' },

  // Dodge (additional)
  { manufacturer: 'Dodge', keywords: ['challenger'], image: 'Dodge_Challenger.jpg' },

  // Chevrolet (additional)
  { manufacturer: 'Chevrolet', keywords: ['tahoe'], image: 'Chevrolet_Tahoe.jpg' },

  // Tesla (additional)
  { manufacturer: 'Tesla', keywords: ['modelx'], image: 'Tesla_Model_X.jpg' },
  { manufacturer: 'Tesla', keywords: ['models'], image: 'Tesla_Model_S.jpg' },

  // Volvo (additional)
  { manufacturer: 'Volvo', keywords: ['xc40'], image: 'Volvo_XC40.jpg' },

  // Mitsubishi (additional)
  { manufacturer: 'Mitsubishi', keywords: ['outlandersport', 'outlander sport'], image: 'Mitsubishi_Outlander_Sport.jpg' },

  // INFINITI (additional)
  { manufacturer: 'INFINITI', keywords: ['qx80'], image: 'INFINITI_QX80.jpg' },
  { manufacturer: 'INFINITI', keywords: ['q50', 'q60', 'q70'], image: 'INFINITI_Q50.jpg' },

  // Jaguar (additional)
  { manufacturer: 'Jaguar', keywords: ['ftype', 'f-type'], image: 'Jaguar_F_TYPE.jpg' },
  { manufacturer: 'Jaguar', keywords: ['epace', 'e-pace'], image: 'Jaguar_E_PACE.jpg' },
  { manufacturer: 'Jaguar', keywords: ['xj'], image: 'Jaguar_XJ.jpg' },

  // Chrysler (additional)
  { manufacturer: 'Chrysler', keywords: ['300', 'voyager', 'town'], image: 'Chrysler_300.jpg' },
]

function getCarImage(car: Car): string | null {
  const manufacturer = normalize(car.manufacturer)
  const model = normalize(car.model)

  // Mercedes special models
  if (manufacturer.includes('mercedes') && model.includes('g63')) {
    return '/cars/Mercedes-AMG_G_63_4x4%C2%B2_1X7A6595.jpg'
  }

  if (manufacturer.includes('mercedes') && model.includes('g550')) {
    return '/cars/Mercedes-Benz_G_550_(W464)_front.jpg'
  }

  const match = carImages.find(item => {
    const imageManufacturer = normalize(item.manufacturer)

    return (
      manufacturer === imageManufacturer &&
      item.keywords.some(keyword => model.includes(normalize(keyword)))
    )
  })

  if (match) return `/cars/${match.image}`

  // Manufacturer-level fallback: any image from same brand
  const fallback = carImages.find(item => normalize(item.manufacturer) === manufacturer)
  return fallback ? `/cars/${fallback.image}` : null
}

function formatNumber(value: number | null | undefined): string {
  if (value == null) return 'N/A'
  return value.toLocaleString()
}

function shortTransmission(t: string | null | undefined): string {
  if (!t) return 'N/A'
  if (/manual/i.test(t)) return 'Manual'
  if (/cvt/i.test(t)) return 'CVT'
  if (/automatic/i.test(t)) return 'Auto'
  return t
}

function getCarKey(car: Car): string {
  return String(car.id)
}

function CarSearch() {
  const [cars, setCars] = useState<Car[]>([])
  const [total, setTotal] = useState(0)
  const [page, setPage] = useState(0)
  const [filters, setFilters] = useState<SearchFilters>(emptyFilters)
  const [activeFilters, setActiveFilters] = useState<SearchFilters>(emptyFilters)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [selectedCar, setSelectedCar] = useState<Car | null>(null)

  const [compareCars, setCompareCars] = useState<Car[]>([])
  const [showCompare, setShowCompare] = useState(false)
  const [comparisonResult, setComparisonResult] = useState<CompareResponse | null>(null)
  const [comparisonLoading, setComparisonLoading] = useState(false)
  const [comparisonError, setComparisonError] = useState('')
  const [showSimilarCars, setShowSimilarCars] = useState(false)
  const [similarSourceCar, setSimilarSourceCar] = useState<Car | null>(null)
  const [similarCars, setSimilarCars] = useState<SimilarCar[]>([])
  const [similarLoading, setSimilarLoading] = useState(false)
  const [similarError, setSimilarError] = useState('')

  const loadCars = async (
    pageNumber: number,
    selectedFilters: SearchFilters = activeFilters
  ) => {
    setLoading(true)
    setError('')

    try {
      const params = new URLSearchParams()

      Object.entries(selectedFilters).forEach(([key, value]) => {
        if (value.trim() !== '') {
          params.set(key, value.trim())
        }
      })

      params.set('skip', String(pageNumber * PAGE_SIZE))
      params.set('limit', String(PAGE_SIZE))

      let response: Response | null = null
      for (let attempt = 0; attempt < 4; attempt++) {
        try {
          response = await fetch(`${API_URL}/search-cars?${params.toString()}`)
          break
        } catch {
          if (attempt < 3) {
            setError('Server is starting up, retrying...')
            await new Promise(r => setTimeout(r, 15000))
          }
        }
      }
      if (!response) throw new Error('Server unavailable — please try again in a moment.')

      if (!response.ok) {
        const errorData = await response.json().catch(() => null)
        throw new Error(
          errorData?.detail || `Request failed: ${response.status}`
        )
      }

      const data: CarsResponse = await response.json()

      setCars(data.cars || [])
      setTotal(data.total || 0)
      setPage(pageNumber)
      setActiveFilters(selectedFilters)
    } catch (err) {
      console.error('Car search error:', err)
      setError(
        err instanceof Error
          ? err.message
          : 'Could not connect to the server.'
      )
      setCars([])
      setTotal(0)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadCars(0, emptyFilters)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  useEffect(() => {
    if (!selectedCar && !showCompare && !showSimilarCars) return

    const handleKeyDown = (event: KeyboardEvent) => {
      if (event.key === 'Escape') {
        setSelectedCar(null)
        setShowCompare(false)
        setShowSimilarCars(false)
      }
    }

    window.addEventListener('keydown', handleKeyDown)

    return () => {
      window.removeEventListener('keydown', handleKeyDown)
    }
  }, [selectedCar, showCompare, showSimilarCars])

  const updateFilter = (key: keyof SearchFilters, value: string) => {
    setFilters(previous => ({
      ...previous,
      [key]: value,
    }))
  }

  const handleSearch = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    setSelectedCar(null)
    setShowCompare(false)
    loadCars(0, filters)
  }

  const clearFilters = () => {
    setFilters(emptyFilters)
    setSelectedCar(null)
    setShowCompare(false)
    loadCars(0, emptyFilters)
  }

  const isInCompare = (car: Car) =>
    compareCars.some(item => getCarKey(item) === getCarKey(car))

  const toggleCompare = (car: Car) => {
    setCompareCars(previous => {
      const alreadyAdded = previous.some(
        item => getCarKey(item) === getCarKey(car)
      )

      if (alreadyAdded) {
        return previous.filter(item => getCarKey(item) !== getCarKey(car))
      }

      if (previous.length >= 2) return previous

      return [...previous, car]
    })
  }

  const removeFromCompare = (car: Car) => {
    setCompareCars(previous =>
      previous.filter(item => getCarKey(item) !== getCarKey(car))
    )
  }

  const openCarDetails = (car: Car) => {
    setShowCompare(false)
    setSelectedCar(car)
  }

  const openComparison = async () => {
    if (compareCars.length !== 2 || comparisonLoading) return

    setSelectedCar(null)
    setShowCompare(true)
    setComparisonLoading(true)
    setComparisonError('')
    setComparisonResult(null)

    try {
      let response: Response | null = null
      for (let attempt = 0; attempt < 4; attempt++) {
        try {
          response = await fetch(`${API_URL}/compare-cars`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ car_ids: compareCars.map(car => car.id) }),
          })
          break
        } catch {
          if (attempt < 3) {
            setComparisonError('Server is starting up, retrying...')
            await new Promise(r => setTimeout(r, 15000))
          }
        }
      }
      if (!response) throw new Error('Server unavailable — please try again in a moment.')

      if (!response.ok) {
        const errorData = await response.json().catch(() => null)
        throw new Error(errorData?.detail || `Comparison failed: ${response.status}`)
      }

      const data: CompareResponse = await response.json()
      setComparisonResult(data)
    } catch (err) {
      setComparisonError(
        err instanceof Error ? err.message : 'Could not compare these cars.'
      )
    } finally {
      setComparisonLoading(false)
    }
  }

  const openSimilarCars = async (car: Car) => {
    setSelectedCar(null)
    setShowCompare(false)
    setSimilarSourceCar(car)
    setShowSimilarCars(true)
    setSimilarCars([])
    setSimilarError('')
    setSimilarLoading(true)

    try {
      let response: Response | null = null
      for (let attempt = 0; attempt < 4; attempt++) {
        try {
          response = await fetch(`${API_URL}/similar-cars`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ listing_id: car.id, top_n: 5 }),
          })
          break
        } catch {
          if (attempt < 3) {
            setSimilarError('Server is starting up, retrying...')
            await new Promise(r => setTimeout(r, 15000))
          }
        }
      }
      if (!response) throw new Error('Server unavailable — please try again in a moment.')

      if (!response.ok) {
        const errorData = await response.json().catch(() => null)
        throw new Error(errorData?.detail || `Similar cars request failed: ${response.status}`)
      }

      const data: SimilarCarsResponse = await response.json()
      setSimilarCars(data.results || [])
    } catch (err) {
      setSimilarError(
        err instanceof Error ? err.message : 'Could not find similar cars.'
      )
    } finally {
      setSimilarLoading(false)
    }
  }

  const totalPages = Math.ceil(total / PAGE_SIZE)

  const carDetails = selectedCar
    ? [
        { label: 'Year', value: selectedCar.year },
        { label: 'Mileage', value: selectedCar.mileage != null ? `${formatNumber(selectedCar.mileage)} km` : null },
        { label: 'Engine', value: selectedCar.engine },
        { label: 'Transmission', value: selectedCar.transmission },
        { label: 'Fuel Type', value: selectedCar.fuel_type },
        { label: 'Drivetrain', value: selectedCar.drivetrain },
        { label: 'MPG', value: selectedCar.mpg },
        { label: 'Exterior Color', value: selectedCar.exterior_color },
        { label: 'Interior Color', value: selectedCar.interior_color },
        { label: 'Accident History', value: selectedCar.accident_status },
        {
          label: 'One Owner',
          value: selectedCar.one_owner == null
            ? null
            : selectedCar.one_owner === 1
              ? 'Yes'
              : 'No',
        },
        {
          label: 'Personal Use Only',
          value: selectedCar.personal_use_only == null
            ? null
            : selectedCar.personal_use_only === 1
              ? 'Yes'
              : 'No',
        },
        { label: 'Seller', value: selectedCar.seller_name },
        { label: 'Seller Rating', value: selectedCar.seller_rating != null ? `${selectedCar.seller_rating}/5` : null },
        { label: 'Driver Rating', value: selectedCar.driver_rating != null ? `${Number(selectedCar.driver_rating).toFixed(1)}/5` : null },
      ].filter(item => item.value != null && item.value !== '')
    : []

  const comparisonRows = [
    { label: 'Price', value: (car: Car) => formatNumber(car.price) },
    { label: 'Year', value: (car: Car) => String(car.year ?? 'N/A') },
    { label: 'Mileage', value: (car: Car) => car.mileage != null ? `${formatNumber(car.mileage)} km` : 'N/A' },
    { label: 'Engine', value: (car: Car) => car.engine || 'N/A' },
    { label: 'Transmission', value: (car: Car) => car.transmission || 'N/A' },
    { label: 'Fuel Type', value: (car: Car) => car.fuel_type || 'N/A' },
    { label: 'Drivetrain', value: (car: Car) => car.drivetrain || 'N/A' },
    { label: 'MPG', value: (car: Car) => car.mpg || 'N/A' },
    { label: 'Exterior Color', value: (car: Car) => car.exterior_color || 'N/A' },
    { label: 'Interior Color', value: (car: Car) => car.interior_color || 'N/A' },
    { label: 'Accident History', value: (car: Car) => car.accident_status || 'N/A' },
    { label: 'One Owner', value: (car: Car) => car.one_owner == null ? 'N/A' : car.one_owner === 1 ? 'Yes' : 'No' },
    { label: 'Personal Use Only', value: (car: Car) => car.personal_use_only == null ? 'N/A' : car.personal_use_only === 1 ? 'Yes' : 'No' },
    { label: 'Seller', value: (car: Car) => car.seller_name || 'N/A' },
    { label: 'Seller Rating', value: (car: Car) => car.seller_rating != null ? `${car.seller_rating}/5` : 'N/A' },
    { label: 'Driver Rating', value: (car: Car) => car.driver_rating != null ? `${Number(car.driver_rating).toFixed(1)}/5` : 'N/A' },
  ]

  return (
    <section className="car-search-section">
      <div className="search-header">
        <span className="search-tag">SMART CAR FINDER</span>
        <h1>
          Find Your Perfect <span>Car</span>
        </h1>
        <p>Search and filter our car collection to find the right match.</p>
      </div>

      <form className="search-container" onSubmit={handleSearch}>
        <div className="search-field">
          <label>Manufacturer</label>
          <select value={filters.manufacturer} onChange={e => {
            setFilters(prev => ({ ...prev, manufacturer: e.target.value, model: '' }))
          }}>
            <option value="">Any Manufacturer</option>
            {manufacturers.map(m => <option key={m} value={m}>{m}</option>)}
          </select>
        </div>

        <div className="search-field">
          <label>Model</label>
          <select value={filters.model} onChange={e => updateFilter('model', e.target.value)} disabled={!filters.manufacturer}>
            <option value="">{filters.manufacturer ? 'Any Model' : 'Select manufacturer first'}</option>
            {(modelsByManufacturer[filters.manufacturer] || []).map(m => <option key={m} value={m}>{m}</option>)}
          </select>
        </div>

        <div className="search-field">
          <label>Minimum Year</label>
          <select value={filters.min_year} onChange={e => updateFilter('min_year', e.target.value)}>
            <option value="">Any Year</option>
            {YEARS.map(y => <option key={y} value={y}>{y}</option>)}
          </select>
        </div>

        <div className="search-field">
          <label>Maximum Year</label>
          <select value={filters.max_year} onChange={e => updateFilter('max_year', e.target.value)}>
            <option value="">Any Year</option>
            {YEARS.map(y => <option key={y} value={y}>{y}</option>)}
          </select>
        </div>

        <div className="search-field">
          <label>Minimum Price</label>
          <select value={filters.min_price} onChange={e => updateFilter('min_price', e.target.value)}>
            <option value="">No Minimum</option>
            {PRICE_OPTIONS.map(p => <option key={p.value} value={p.value}>{p.label}</option>)}
          </select>
        </div>

        <div className="search-field">
          <label>Maximum Price</label>
          <select value={filters.max_price} onChange={e => updateFilter('max_price', e.target.value)}>
            <option value="">No Maximum</option>
            {PRICE_OPTIONS.map(p => <option key={p.value} value={p.value}>{p.label}</option>)}
          </select>
        </div>

        <div className="search-field">
          <label>Maximum Mileage</label>
          <select value={filters.max_mileage} onChange={e => updateFilter('max_mileage', e.target.value)}>
            <option value="">Any Mileage</option>
            {MILEAGE_OPTIONS.map(m => <option key={m.value} value={m.value}>{m.label}</option>)}
          </select>
        </div>

        <div className="search-field">
          <label>Transmission</label>
          <select value={filters.transmission} onChange={e => updateFilter('transmission', e.target.value)}>
            <option value="">Any Transmission</option>
            <option value="Automatic">Automatic</option>
            <option value="Manual">Manual</option>
            <option value="CVT">CVT</option>
          </select>
        </div>

        <div className="search-field">
          <label>Fuel Type</label>
          <select value={filters.fuel_type} onChange={e => updateFilter('fuel_type', e.target.value)}>
            <option value="">Any Fuel Type</option>
            <option value="Gasoline">Gasoline</option>
            <option value="Diesel">Diesel</option>
            <option value="Hybrid">Hybrid</option>
            <option value="Electric">Electric</option>
            <option value="Plug-In Hybrid">Plug-In Hybrid</option>
          </select>
        </div>

        <div className="search-field">
          <label>Accident History</label>
          <select value={filters.accident_status} onChange={e => updateFilter('accident_status', e.target.value)}>
            <option value="">Any History</option>
            <option value="No Reported Accident">No Reported Accident</option>
            <option value="Accident Reported">Accident Reported</option>
          </select>
        </div>

        <div className="search-field">
          <label>Drivetrain</label>
          <select value={filters.drivetrain} onChange={e => updateFilter('drivetrain', e.target.value)}>
            <option value="">Any Drivetrain</option>
            <option value="Front-wheel Drive">Front-wheel Drive</option>
            <option value="Rear-wheel Drive">Rear-wheel Drive</option>
            <option value="All-wheel Drive">All-wheel Drive</option>
            <option value="Four-wheel Drive">Four-wheel Drive</option>
          </select>
        </div>

        <div className="search-field">
          <label>Engine Type</label>
          <select value={filters.engine} onChange={e => updateFilter('engine', e.target.value)}>
            <option value="">Any Engine</option>
            {SEARCH_ENGINE_OPTIONS.map(e => <option key={e} value={e}>{e}</option>)}
          </select>
        </div>

        <div className="search-field">
          <label>Exterior Color</label>
          <select value={filters.exterior_color} onChange={e => updateFilter('exterior_color', e.target.value)}>
            <option value="">Any Color</option>
            {EXTERIOR_COLORS.map(c => <option key={c} value={c}>{c}</option>)}
          </select>
        </div>

        <div className="search-field">
          <label>Interior Color</label>
          <select value={filters.interior_color} onChange={e => updateFilter('interior_color', e.target.value)}>
            <option value="">Any Color</option>
            {INTERIOR_COLORS.map(c => <option key={c} value={c}>{c}</option>)}
          </select>
        </div>

        <div className="search-field">
          <label>One Owner</label>
          <select value={filters.one_owner} onChange={e => updateFilter('one_owner', e.target.value)}>
            <option value="">Any</option>
            <option value="yes">Yes — Single Owner</option>
            <option value="no">No — Multiple Owners</option>
          </select>
        </div>

        <div className="search-field">
          <label>Personal Use Only</label>
          <select value={filters.personal_use_only} onChange={e => updateFilter('personal_use_only', e.target.value)}>
            <option value="">Any</option>
            <option value="yes">Yes — Personal Use</option>
            <option value="no">No — Commercial Use</option>
          </select>
        </div>

        <div className="search-actions">
          <button type="submit" className="search-submit" disabled={loading}>
            {loading ? 'Searching...' : 'Search Cars ?'}
          </button>
          <button type="button" className="clear-filters" onClick={clearFilters} disabled={loading}>
            Clear All
          </button>
        </div>
      </form>

      {error && <p className="search-message">{error}</p>}

      <div className="car-results">
        <h2>Available Cars</h2>
        <p className="results-subtitle">
          {loading ? 'Searching cars...' : `${total.toLocaleString()} matching cars found`}
        </p>

        {loading ? (
          <p className="search-message">Loading cars...</p>
        ) : cars.length > 0 ? (
          <>
            <div className="car-results-grid">
              {cars.map((car) => {
                const image = getCarImage(car)
                const addedToCompare = isInCompare(car)

                return (
                  <article
                    className="car-result-card"
                    key={car.id}
                    role="button"
                    tabIndex={0}
                    aria-label={`View details for ${car.manufacturer} ${car.model}`}
                    onClick={() => openCarDetails(car)}
                    onKeyDown={event => {
                      if (event.key === 'Enter' || event.key === ' ') {
                        event.preventDefault()
                        openCarDetails(car)
                      }
                    }}
                  >
                    <div className="car-image-placeholder">
                      <span className="car-fallback">
                        {car.manufacturer ? car.manufacturer.substring(0, 2).toUpperCase() : '??'}
                      </span>
                      {image && (
                        <img
                          src={image}
                          alt={`${car.manufacturer} ${car.model}`}
                          loading="lazy"
                          onLoad={e => {
                            const fallback = e.currentTarget.parentElement?.querySelector('.car-fallback') as HTMLElement | null
                            if (fallback) fallback.style.display = 'none'
                          }}
                          onError={e => {
                            e.currentTarget.style.display = 'none'
                          }}
                        />
                      )}
                      <span className="car-year">{car.year}</span>
                    </div>

                    <div className="car-card-content">
                      <p className="car-price">${formatNumber(car.price)}</p>
                      <h3>{car.manufacturer} {car.model}</h3>

                      <div className="car-chips">
                        <span className="car-chip">{car.year}</span>
                        <span className="car-chip">{formatNumber(car.mileage)} km</span>
                        <span className="car-chip">{shortTransmission(car.transmission)}</span>
                      </div>

                      <div className="car-card-secondary-actions">
                        <button
                          type="button"
                          className={`compare-select-btn ${addedToCompare ? 'selected' : ''}`}
                          disabled={compareCars.length >= 2 && !addedToCompare}
                          onClick={event => {
                            event.stopPropagation()
                            toggleCompare(car)
                          }}
                        >
                          {addedToCompare ? '? Compare' : '+ Compare'}
                        </button>

                        <button
                          type="button"
                          className="similar-cars-btn"
                          onClick={event => {
                            event.stopPropagation()
                            void openSimilarCars(car)
                          }}
                        >
                          Similar Cars
                        </button>
                      </div>

                      <div className="car-view-details">View Details ?</div>
                    </div>
                  </article>
                )
              })}
            </div>

            <div className="pagination">
              <button className="search-submit" onClick={() => loadCars(page - 1)} disabled={page === 0 || loading}>
                ? Previous
              </button>

              <span>
                Page {(page + 1).toLocaleString()} of {totalPages.toLocaleString()}
              </span>

              <button className="search-submit" onClick={() => loadCars(page + 1)} disabled={page + 1 >= totalPages || loading}>
                Next ?
              </button>
            </div>
          </>
        ) : (
          !error && <p className="search-message">No cars found. Try changing your search filters.</p>
        )}
      </div>

      {compareCars.length > 0 && (
        <div className="compare-floating-bar">
          <div className="compare-bar-info">
            <div className="compare-bar-icon">?</div>
            <div>
              <strong>Compare Cars</strong>
              <span>{compareCars.length} of 2 cars selected</span>
            </div>
          </div>

          <div className="compare-selected-list">
            {compareCars.map(car => (
              <div className="compare-selected-car" key={getCarKey(car)}>
                <span>{car.manufacturer} {car.model}</span>
                <button type="button" aria-label={`Remove ${car.manufacturer} ${car.model}`} onClick={() => removeFromCompare(car)}>
                  ×
                </button>
              </div>
            ))}
          </div>

          <div className="compare-bar-actions">
            <button type="button" className="compare-clear-btn" onClick={() => {
              setCompareCars([])
              setComparisonResult(null)
              setComparisonError('')
              setShowCompare(false)
            }}>
              Clear
            </button>

            <button type="button" className="compare-now-btn" disabled={compareCars.length !== 2 || comparisonLoading} onClick={openComparison}>
              {comparisonLoading ? 'Calculating...' : 'Compare Now'} <span>?</span>
            </button>
          </div>
        </div>
      )}

      {selectedCar && (
        <div className="car-modal-overlay" onClick={() => setSelectedCar(null)}>
          <div className="car-modal" role="dialog" aria-modal="true" aria-labelledby="car-modal-title" onClick={event => event.stopPropagation()}>
            <button className="car-modal-close" type="button" aria-label="Close details" onClick={() => setSelectedCar(null)}>
              ×
            </button>

            <div className="car-modal-image">
              <span className="car-modal-fallback">
                {selectedCar.manufacturer ? selectedCar.manufacturer.substring(0, 2).toUpperCase() : '??'}
              </span>
              {getCarImage(selectedCar) && (
                <img
                  src={getCarImage(selectedCar) as string}
                  alt={`${selectedCar.manufacturer} ${selectedCar.model}`}
                  onLoad={event => {
                    const fallback = event.currentTarget.parentElement?.querySelector('.car-modal-fallback') as HTMLElement | null
                    if (fallback) fallback.style.display = 'none'
                  }}
                  onError={event => {
                    event.currentTarget.style.display = 'none'
                  }}
                />
              )}
            </div>

            <div className="car-modal-content">
              <span className="car-modal-tag">VEHICLE DETAILS</span>
              <h2 id="car-modal-title">{selectedCar.manufacturer} {selectedCar.model}</h2>
              <p className="car-modal-price">{formatNumber(selectedCar.price)}</p>
              <h3 className="car-modal-section-title">Specifications</h3>

              <div className="car-details-grid">
                {carDetails.map(item => (
                  <div className="car-detail-item" key={item.label}>
                    <span>{item.label}</span>
                    <strong>{item.value}</strong>
                  </div>
                ))}
              </div>

              <button className="car-modal-done" type="button" onClick={() => setSelectedCar(null)}>
                Close Details
              </button>
            </div>
          </div>
        </div>
      )}

      {showCompare && compareCars.length === 2 && (
        <div className="compare-modal-overlay" onClick={() => setShowCompare(false)}>
          <div className="compare-modal" role="dialog" aria-modal="true" aria-labelledby="compare-modal-title" onClick={event => event.stopPropagation()}>
            <div className="compare-modal-header">
              <div>
                <span className="compare-modal-tag">SIDE-BY-SIDE REVIEW</span>
                <h2 id="compare-modal-title">Compare Your Cars</h2>
                <p>Check the specifications and choose the right car for you.</p>
              </div>

              <button type="button" className="compare-modal-close" aria-label="Close comparison" onClick={() => setShowCompare(false)}>
                ×
              </button>
            </div>

            {comparisonLoading && (
              <p className="search-message">Calculating TOPSIS ranking...</p>
            )}

            {comparisonError && (
              <p className="search-message" role="alert">{comparisonError}</p>
            )}

            {comparisonResult && comparisonResult.cars.length > 0 && (
              <div className="comparison-ranking">
                <h3>TOPSIS Recommendation</h3>
                <p>
                  Best match: <strong>
                    {comparisonResult.cars[0].manufacturer} {comparisonResult.cars[0].model}
                  </strong>
                </p>
                <div className="comparison-ranking-list">
                  {comparisonResult.cars.map(car => (
                    <div className="comparison-ranking-item" key={car.id}>
                      <strong>#{car.rank} &bull; {car.manufacturer} {car.model}</strong>
                      <span>TOPSIS Score: {(car.topsis_score * 100).toFixed(2)}%</span>
                    </div>
                  ))}
                </div>
                <p>
                  Criteria used: {comparisonResult.used_criteria
                    .map(item => item.replace(/_/g, ' '))
                    .join(', ')}
                </p>
              </div>
            )}

            <div className="compare-table-wrapper">
              <table className="compare-table">
                <thead>
                  <tr>
                    <th className="compare-feature-heading">Specifications</th>
                    {compareCars.map(car => (
                      <th key={getCarKey(car)}>
                        <div className="compare-car-heading">
                          <div className="compare-car-image">
                            {getCarImage(car) ? (
                              <img src={getCarImage(car) as string} alt={`${car.manufacturer} ${car.model}`} />
                            ) : (
                              <span className="compare-car-initials">
                                {car.manufacturer ? car.manufacturer.substring(0, 2).toUpperCase() : '??'}
                              </span>
                            )}
                          </div>
                          <strong>{car.manufacturer} {car.model}</strong>
                          <span>{car.year}</span>
                        </div>
                      </th>
                    ))}
                  </tr>
                </thead>

                <tbody>
                  {comparisonRows.map(row => (
                    <tr key={row.label}>
                      <th>{row.label}</th>
                      {compareCars.map(car => (
                        <td key={getCarKey(car)}>{row.value(car)}</td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            <div className="compare-modal-footer">
              <button type="button" className="compare-modal-remove" onClick={() => {
                setCompareCars([])
                setComparisonResult(null)
                setComparisonError('')
                setShowCompare(false)
              }}>
                Clear Comparison
              </button>

              <button type="button" className="compare-modal-done" onClick={() => setShowCompare(false)}>
                Done
              </button>
            </div>
          </div>
        </div>
      )}
      {showSimilarCars && (
        <div className="compare-modal-overlay" onClick={() => setShowSimilarCars(false)}>
          <div
            className="compare-modal similar-cars-modal"
            role="dialog"
            aria-modal="true"
            aria-labelledby="similar-cars-title"
            onClick={event => event.stopPropagation()}
          >
            <div className="compare-modal-header">
              <div>
                <span className="compare-modal-tag">KNN RECOMMENDATIONS</span>
                <h2 id="similar-cars-title">
                  Cars Similar to {similarSourceCar
                    ? `${similarSourceCar.manufacturer} ${similarSourceCar.model}`
                    : 'Your Car'}
                </h2>
                <p>Vehicles with the closest feature profiles to the selected listing.</p>
              </div>
              <button
                type="button"
                className="compare-modal-close"
                onClick={() => setShowSimilarCars(false)}
                aria-label="Close"
              >
                &times;
              </button>
            </div>

            {similarLoading && <p className="search-message">Finding similar cars...</p>}
            {similarError && <p className="search-message" role="alert">{similarError}</p>}
            {!similarLoading && !similarError && similarCars.length === 0 && (
              <p className="search-message">No similar cars found.</p>
            )}

            {similarCars.length > 0 && (
              <div className="similar-car-list">
                {similarCars.map((similarCar, index) => (
                  <article
                    className="similar-car-item"
                    key={`${similarCar.manufacturer}-${similarCar.model}-${similarCar.year}-${index}`}
                  >
                    <div>
                      <strong>{similarCar.manufacturer} {similarCar.model}</strong>
                      <span>{similarCar.year} &bull; {formatNumber(similarCar.mileage)} km</span>
                    </div>
                    <div className="similar-car-meta">
                      <strong>{formatNumber(similarCar.price)}</strong>
                      <span>Distance: {similarCar.distance.toFixed(4)}</span>
                    </div>
                  </article>
                ))}
              </div>
            )}

            <p className="similar-cars-note">
              Lower distance means a closer match in the KNN feature space; it is not a probability.
            </p>

            <div className="compare-modal-footer">
              <button
                type="button"
                className="compare-modal-done"
                onClick={() => setShowSimilarCars(false)}
              >
                Done
              </button>
            </div>
          </div>
        </div>
      )}

    </section>
  )
}

export default CarSearch

