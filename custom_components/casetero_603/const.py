"""Constantes para la integración del Casetero 603."""
DOMAIN = "casetero_603"
CONF_STOP_ID = "stop_id"

# Endpoint de datos abiertos del Ayuntamiento de Zaragoza (tiempos por poste).
POSTE_URL = (
    "https://www.zaragoza.es/api/recurso/urbanismo-infraestructuras/"
    "transporte-urbano/poste/tuzsa-{stop_id}.json"
)

# Líneas a vigilar: 603 (El Casetero) y su refuerzo 613.
LINEAS = ("603", "613")

# Frecuencia de consulta (segundos).
SCAN_INTERVAL_SECONDS = 60
