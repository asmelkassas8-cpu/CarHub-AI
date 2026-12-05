import pandas as pd

from app.services.car_price_service import predict_car_price


cars = pd.DataFrame([
    {
        "manufacturer": "Toyota",
        "model": "Corolla",
        "year": 2015,
        "mileage": 120000,
        "engine": "2.0L I4",
        "transmission": "Automatic 6-Speed",
        "drivetrain": "FWD",
        "fuel_type": "Gasoline",
        "accidents_or_damage": 0,
        "one_owner": 1,
        "personal_use_only": 1,
        "driver_rating": 4.5,
        "driver_reviews_num": 100
    },
    {
        "manufacturer": "Toyota",
        "model": "Corolla",
        "year": 2020,
        "mileage": 50000,
        "engine": "2.0L I4",
        "transmission": "Automatic 6-Speed",
        "drivetrain": "FWD",
        "fuel_type": "Gasoline",
        "accidents_or_damage": 0,
        "one_owner": 1,
        "personal_use_only": 1,
        "driver_rating": 4.5,
        "driver_reviews_num": 100
    },
    {
        "manufacturer": "Toyota",
        "model": "Corolla",
        "year": 2024,
        "mileage": 10000,
        "engine": "2.0L I4",
        "transmission": "Automatic 6-Speed",
        "drivetrain": "FWD",
        "fuel_type": "Gasoline",
        "accidents_or_damage": 0,
        "one_owner": 1,
        "personal_use_only": 1,
        "driver_rating": 4.5,
        "driver_reviews_num": 100
    }
])

prices = predict_car_price(cars)

for i, price in enumerate(prices):
    print(f"Car {i + 1}: ${price:,.2f}")