
import unittest
import pandas as pd

from datetime import datetime, timezone
from src.validate_data import validate_exchange_rates


class TestExchangeRateValidation(unittest.TestCase):

    def setUp(self):
        today = datetime.now(timezone.utc).date().isoformat()

        self.df = pd.DataFrame({
            "date": [today] * 5,
            "currency": ["USD", "GBP", "EUR", "SAR", "AED"],
            "rate_to_pkr": [276.5, 362.1, 303.5, 73.7, 75.3]
        })

    def test_valid_data(self):
        self.assertTrue(validate_exchange_rates(self.df))

    def test_negative_rate(self):
        self.df.loc[0, "rate_to_pkr"] = -100

        with self.assertRaises(ValueError):
            validate_exchange_rates(self.df)

    def test_missing_value(self):
        self.df.loc[1, "rate_to_pkr"] = None

        with self.assertRaises(ValueError):
            validate_exchange_rates(self.df)

    def test_duplicate_currency(self):
        self.df.loc[1, "currency"] = "USD"

        with self.assertRaises(ValueError):
            validate_exchange_rates(self.df)


if __name__ == "__main__":
    unittest.main()
