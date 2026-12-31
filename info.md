# 🚌 El Casetero (Línea 603) — Zaragoza para Home Assistant

Consulta los tiempos de paso del autobús **Línea 603 (Zaragoza ⇄ Casetas), "El Casetero"** (y su refuerzo **613**) en una parada concreta, a partir de los **datos abiertos del Ayuntamiento de Zaragoza**.

Crea un sensor por parada con los **minutos hasta el próximo autobús** y, en sus atributos, las próximas llegadas, para tus automatizaciones y paneles.

---

## ✨ Características

* **Próximo autobús:** el estado del sensor muestra los minutos hasta el próximo 603/613.
* **Atributos:** `proximas_llegadas`, `destino_inmediato`, `parada_solicitada`, `actualizado_en`.
* **Asíncrono:** `DataUpdateCoordinator` + `aiohttp`, sin bloqueos.

---

## 🛠️ Instalación (Marketplace nativo)

> En Home Assistant **2026.11+** HACS fue reemplazado por el **Marketplace** integrado.

1. **Ajustes → Marketplace → ⋮ → Repositorios personalizados**.
2. Pega la URL de este repositorio, categoría **Integración**, y **Descarga**.
3. **Reinicia** Home Assistant.

## ⚙️ Configuración

Desde la interfaz (no por YAML): **Ajustes → Dispositivos y servicios → Añadir integración → "Línea 603 El Casetero Zaragoza"** e introduce el **número de poste/parada**. Se crea `sensor.casetero_parada_<nº>`.

---

> ⚠️ La 603 es **interurbana (CTAZ/Avanza)**; la API municipal de tiempos cubre sobre todo paradas urbanas y es **intermitente**. Consulta el `README` para más detalle.
