export const manufacturers = [
  'Acura', 'Audi', 'BMW', 'Buick', 'Cadillac', 'Chevrolet',
  'Chrysler', 'Dodge', 'Ford', 'GMC', 'Honda', 'Hyundai',
  'INFINITI', 'Jaguar', 'Jeep', 'Kia', 'Land Rover', 'Lexus',
  'Lincoln', 'Mazda', 'Mercedes-Benz', 'Mitsubishi', 'Nissan',
  'Porsche', 'RAM', 'Subaru', 'Tesla', 'Toyota', 'Volkswagen', 'Volvo',
]

export const modelsByManufacturer: Record<string, string[]> = {
  Acura:          ['ILX', 'TLX', 'RDX', 'MDX', 'RLX', 'NSX', 'Integra'],
  Audi:           ['A3', 'A4', 'A5', 'A6', 'A7', 'A8', 'Q3', 'Q5', 'Q7', 'Q8', 'e-tron', 'TT', 'R8', 'S4', 'S5'],
  BMW:            ['2 Series', '3 Series', '4 Series', '5 Series', '7 Series', 'X1', 'X2', 'X3', 'X4', 'X5', 'X6', 'X7', 'M2', 'M3', 'M4', 'M5', 'Z4', 'i4', 'iX'],
  Buick:          ['Encore', 'Encore GX', 'Envision', 'Enclave', 'LaCrosse'],
  Cadillac:       ['CT4', 'CT5', 'XT4', 'XT5', 'XT6', 'Escalade', 'ATS', 'CTS', 'SRX'],
  Chevrolet:      ['Camaro', 'Corvette', 'Malibu', 'Cruze', 'Equinox', 'Trailblazer', 'Trax', 'Blazer', 'Traverse', 'Tahoe', 'Suburban', 'Colorado', 'Silverado 1500', 'Silverado 2500'],
  Chrysler:       ['300', 'Pacifica', 'Voyager', 'Town & Country'],
  Dodge:          ['Charger', 'Challenger', 'Durango', 'Grand Caravan', 'Journey', 'Dart', 'Viper'],
  Ford:           ['Mustang', 'Fusion', 'Focus', 'Taurus', 'F-150', 'F-250', 'F-350', 'Ranger', 'Edge', 'Escape', 'Explorer', 'Expedition', 'Transit', 'EcoSport', 'Bronco', 'Maverick'],
  GMC:            ['Terrain', 'Acadia', 'Yukon', 'Yukon XL', 'Sierra 1500', 'Sierra 2500', 'Canyon'],
  Honda:          ['Civic', 'Accord', 'Fit', 'Insight', 'HR-V', 'CR-V', 'Pilot', 'Passport', 'Odyssey', 'Ridgeline'],
  Hyundai:        ['Elantra', 'Sonata', 'Kona', 'Tucson', 'Santa Fe', 'Palisade', 'Ioniq', 'Ioniq 5', 'Ioniq 6', 'Veloster', 'Accent'],
  INFINITI:       ['Q50', 'Q60', 'QX50', 'QX55', 'QX60', 'QX80'],
  Jaguar:         ['XE', 'XF', 'XJ', 'F-Type', 'E-Pace', 'F-Pace', 'I-Pace', 'XKR', 'XK8'],
  Jeep:           ['Renegade', 'Compass', 'Cherokee', 'Grand Cherokee', 'Wrangler', 'Wrangler Unlimited', 'Gladiator', 'Wagoneer', 'Grand Wagoneer'],
  Kia:            ['Rio', 'Forte', 'K5', 'Stinger', 'Soul', 'Seltos', 'Sportage', 'Sorento', 'Telluride', 'Carnival', 'Optima'],
  'Land Rover':   ['Discovery Sport', 'Discovery', 'Range Rover Evoque', 'Range Rover Velar', 'Range Rover Sport', 'Range Rover', 'Defender'],
  Lexus:          ['IS', 'ES', 'GS', 'LS', 'UX', 'NX', 'RX', 'GX', 'LX', 'LC', 'RC', 'ES 350', 'NX 300', 'RX 350'],
  Lincoln:        ['Corsair', 'Nautilus', 'Aviator', 'Navigator', 'MKZ', 'MKC', 'MKX', 'Continental'],
  Mazda:          ['Mazda3', 'Mazda6', 'CX-3', 'CX-30', 'CX-5', 'CX-9', 'CX-50', 'MX-5 Miata'],
  'Mercedes-Benz':['A-Class', 'C-Class', 'E-Class', 'S-Class', 'CLA', 'CLS', 'GLA', 'GLB', 'GLC', 'GLE', 'GLS', 'G-Class', 'C 300', 'CLA 250', 'GLC 300', 'GLE 350', 'AMG GT'],
  Mitsubishi:     ['Mirage', 'Eclipse Cross', 'Outlander Sport', 'Outlander', 'Galant'],
  Nissan:         ['Versa', 'Sentra', 'Altima', 'Maxima', 'Z', 'GT-R', 'Kicks', 'Rogue Sport', 'Rogue', 'Murano', 'Pathfinder', 'Armada', 'Frontier', 'Titan'],
  Porsche:        ['718 Boxster', '718 Cayman', '911', '911 Carrera', 'Cayenne', 'Cayenne S', 'Macan', 'Macan S', 'Panamera', 'Taycan'],
  RAM:            ['1500', '2500', '3500', 'ProMaster', 'ProMaster City'],
  Subaru:         ['Impreza', 'Legacy', 'WRX', 'BRZ', 'Crosstrek', 'Forester', 'Outback', 'Ascent', 'Solterra'],
  Tesla:          ['Model 3', 'Model Y', 'Model S', 'Model X', 'Cybertruck'],
  Toyota:         ['Corolla', 'Camry', 'Avalon', 'Prius', 'C-HR', 'RAV4', 'Venza', 'Highlander', '4Runner', 'Sequoia', 'Tacoma', 'Tundra', 'Sienna', 'GR86', 'Supra'],
  Volkswagen:     ['Jetta', 'Passat', 'Arteon', 'Taos', 'Tiguan', 'Atlas', 'ID.4', 'Golf', 'GTI', 'Golf R'],
  Volvo:          ['S60', 'S90', 'V60', 'V90', 'XC40', 'XC60', 'XC90', 'C40'],
}

export const YEARS = Array.from({ length: 21 }, (_, i) => 2025 - i)

export const PRICE_OPTIONS = [
  { label: '$5,000',   value: '5000' },
  { label: '$10,000',  value: '10000' },
  { label: '$15,000',  value: '15000' },
  { label: '$20,000',  value: '20000' },
  { label: '$25,000',  value: '25000' },
  { label: '$30,000',  value: '30000' },
  { label: '$35,000',  value: '35000' },
  { label: '$40,000',  value: '40000' },
  { label: '$50,000',  value: '50000' },
  { label: '$60,000',  value: '60000' },
  { label: '$75,000',  value: '75000' },
  { label: '$100,000', value: '100000' },
  { label: '$125,000', value: '125000' },
  { label: '$150,000', value: '150000' },
  { label: '$200,000', value: '200000' },
]

export const MILEAGE_OPTIONS = [
  { label: 'Under 10,000 km',  value: '10000' },
  { label: 'Under 25,000 km',  value: '25000' },
  { label: 'Under 50,000 km',  value: '50000' },
  { label: 'Under 75,000 km',  value: '75000' },
  { label: 'Under 100,000 km', value: '100000' },
  { label: 'Under 150,000 km', value: '150000' },
  { label: 'Under 200,000 km', value: '200000' },
]

export const EXACT_MILEAGE_OPTIONS = [
  { label: '5,000 km',   value: '5000' },
  { label: '10,000 km',  value: '10000' },
  { label: '20,000 km',  value: '20000' },
  { label: '30,000 km',  value: '30000' },
  { label: '40,000 km',  value: '40000' },
  { label: '50,000 km',  value: '50000' },
  { label: '60,000 km',  value: '60000' },
  { label: '70,000 km',  value: '70000' },
  { label: '80,000 km',  value: '80000' },
  { label: '90,000 km',  value: '90000' },
  { label: '100,000 km', value: '100000' },
  { label: '120,000 km', value: '120000' },
  { label: '150,000 km', value: '150000' },
  { label: '175,000 km', value: '175000' },
  { label: '200,000 km', value: '200000' },
]

export const SEARCH_ENGINE_OPTIONS = [
  '4-Cylinder', 'V6', 'V8', 'V10', 'V12',
  'Hybrid', 'Electric', 'Diesel', 'Turbo 4', 'Turbo V6',
]

export const PREDICT_ENGINE_OPTIONS = [
  '1.5L I4', '1.5L Turbo I4', '2.0L I4', '2.0L Turbo I4',
  '2.4L I4', '2.5L I4', '2.5L Hybrid',
  '3.0L V6', '3.5L V6', '3.6L V6', '3.0L Turbo V6',
  '4.0L V8', '5.0L V8', '5.7L V8', '6.2L V8',
  'Electric', 'Hybrid', 'Plug-In Hybrid', 'Diesel',
]

export const EXTERIOR_COLORS = [
  'Black', 'White', 'Gray', 'Silver', 'Red', 'Blue',
  'Green', 'Brown', 'Orange', 'Yellow', 'Gold', 'Beige',
]

export const INTERIOR_COLORS = [
  'Black', 'Beige', 'Gray', 'White', 'Red', 'Brown', 'Tan',
]

export const ENGINE_SIZES = [
  '1.0', '1.5', '1.6', '1.8', '2.0', '2.4', '2.5',
  '3.0', '3.5', '3.6', '4.0', '5.0', '5.7', '6.2', '6.4',
]

export const CYLINDERS = ['3', '4', '5', '6', '8', '10', '12']

export const GEARS = ['4', '5', '6', '7', '8', '9', '10']

export const DRIVER_RATINGS = [
  '1.0', '1.5', '2.0', '2.5', '3.0', '3.5', '4.0', '4.5', '5.0',
]

export const REVIEW_COUNTS = [
  { label: '0 reviews',     value: '0' },
  { label: '5 reviews',     value: '5' },
  { label: '10 reviews',    value: '10' },
  { label: '25 reviews',    value: '25' },
  { label: '50 reviews',    value: '50' },
  { label: '100 reviews',   value: '100' },
  { label: '250 reviews',   value: '250' },
  { label: '500 reviews',   value: '500' },
  { label: '1,000 reviews', value: '1000' },
]

export const TOLERANCE_OPTIONS = [
  { label: '$500',   value: '500' },
  { label: '$1,000', value: '1000' },
  { label: '$2,000', value: '2000' },
  { label: '$3,000', value: '3000' },
  { label: '$5,000', value: '5000' },
  { label: '$7,500', value: '7500' },
  { label: '$10,000', value: '10000' },
  { label: '$15,000', value: '15000' },
  { label: '$20,000', value: '20000' },
]

export const ASKING_PRICE_OPTIONS = [
  { label: '$5,000',   value: '5000' },
  { label: '$7,500',   value: '7500' },
  { label: '$10,000',  value: '10000' },
  { label: '$12,500',  value: '12500' },
  { label: '$15,000',  value: '15000' },
  { label: '$17,500',  value: '17500' },
  { label: '$20,000',  value: '20000' },
  { label: '$22,500',  value: '22500' },
  { label: '$25,000',  value: '25000' },
  { label: '$27,500',  value: '27500' },
  { label: '$30,000',  value: '30000' },
  { label: '$35,000',  value: '35000' },
  { label: '$40,000',  value: '40000' },
  { label: '$45,000',  value: '45000' },
  { label: '$50,000',  value: '50000' },
  { label: '$60,000',  value: '60000' },
  { label: '$75,000',  value: '75000' },
  { label: '$100,000', value: '100000' },
  { label: '$125,000', value: '125000' },
  { label: '$150,000', value: '150000' },
  { label: '$200,000', value: '200000' },
]
