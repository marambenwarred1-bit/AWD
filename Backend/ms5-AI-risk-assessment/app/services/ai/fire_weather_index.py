"""
Fire Weather Index (FWI) calculation enhanced with ML.

Based on the Canadian Forest Fire Weather Index System,
adapted with machine learning for local calibration.

Components:
- FFMC: Fine Fuel Moisture Code (surface litter moisture)
- DMC: Duff Moisture Code (moderate-depth organic layer)
- DC: Drought Code (deep organic layer)
- ISI: Initial Spread Index (fire spread rate)
- BUI: Build Up Index (fuel available for combustion)
- FWI: Fire Weather Index (fire intensity)
"""

import logging
import math

logger = logging.getLogger(__name__)


class FireWeatherIndex:
    """Calculate FWI components from weather observations."""

    def calculate(
        self,
        temperature: float,
        humidity: float,
        wind_speed: float,
        precipitation: float = 0.0,
    ) -> dict:
        """
        Calculate a simplified Fire Weather Index.

        Args:
            temperature: Temperature in °C
            humidity: Relative humidity in %
            wind_speed: Wind speed in km/h
            precipitation: 24h precipitation in mm

        Returns:
            dict with FFMC, DMC, ISI, BUI, FWI values and interpretation
        """
        # Simplified FFMC (Fine Fuel Moisture Code)
        # Higher = drier fuel = higher risk
        moisture_factor = max(0, 100 - humidity)
        temp_effect = max(0, temperature - 10) * 1.5
        rain_dampening = min(precipitation * 10, 50)
        ffmc = min(99, max(0, moisture_factor + temp_effect - rain_dampening))

        # Simplified DMC (Duff Moisture Code)
        dmc = max(0, (temperature * 0.8 + (100 - humidity) * 0.5 - precipitation * 2))

        # Simplified ISI (Initial Spread Index) — combines wind and FFMC
        wind_effect = 0.208 * wind_speed
        moisture_effect = 91.9 * math.exp(-0.1386 * (101 - ffmc))
        isi = wind_effect * moisture_effect / 100

        # Simplified BUI (Build Up Index) — combines DMC and drought
        bui = dmc * 0.8

        # FWI — final index combining ISI and BUI
        if bui <= 0:
            fwi = 0
        else:
            fwi_raw = 0.1 * isi * bui
            fwi = min(100, fwi_raw)

        # Interpretation
        if fwi >= 30:
            danger_class = "EXTREME"
        elif fwi >= 20:
            danger_class = "VERY_HIGH"
        elif fwi >= 12:
            danger_class = "HIGH"
        elif fwi >= 5:
            danger_class = "MODERATE"
        else:
            danger_class = "LOW"

        return {
            "ffmc": round(ffmc, 2),
            "dmc": round(dmc, 2),
            "isi": round(isi, 2),
            "bui": round(bui, 2),
            "fwi": round(fwi, 2),
            "danger_class": danger_class,
            "description": self._describe(danger_class),
        }

    @staticmethod
    def _describe(danger_class: str) -> str:
        descriptions = {
            "LOW": "Risque faible — les feux ne démarrent pas facilement.",
            "MODERATE": "Risque modéré — feux de surface possibles.",
            "HIGH": "Risque élevé — propagation rapide en cas d'ignition.",
            "VERY_HIGH": "Risque très élevé — feux intenses et difficiles à contrôler.",
            "EXTREME": "Risque extrême — conditions propices aux feux de grande ampleur.",
        }
        return descriptions.get(danger_class, "")
