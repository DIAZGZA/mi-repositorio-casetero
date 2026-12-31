# 🚌 El Casetero — Línea 603 Zaragoza (para Home Assistant)

[![Home Assistant](https://img.shields.io/badge/Home%20Assistant-2024.1%2B-41BDF5?logo=home-assistant&logoColor=white)](https://www.home-assistant.io/)
[![Marketplace](https://img.shields.io/badge/Marketplace-Custom-blue)](https://my.home-assistant.io/redirect/config_flow_start/?domain=casetero_603)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

Integración personalizada para **Home Assistant** que consulta los tiempos de paso del autobús **Línea 603 (Zaragoza ⇄ Casetas), "El Casetero"** (y su refuerzo **613**) en una parada concreta, a partir del portal de **datos abiertos del Ayuntamiento de Zaragoza**.

Crea un sensor por parada con los **minutos hasta el próximo autobús** y, en sus atributos, el listado de próximas llegadas, para usarlo en automatizaciones y paneles.

---

## 🚀 Características

* 🕒 **Próximo autobús:** el estado del sensor muestra los minutos hasta el próximo 603/613.
* 📋 **Atributos:** `proximas_llegadas`, `destino_inmediato`, `parada_solicitada` y `actualizado_en`.
* ⚙️ **Configuración por interfaz gráfica** (config flow): sin tocar `configuration.yaml`.
* ⚡ **Asíncrono:** usa `DataUpdateCoordinator` + `aiohttp`, sin llamadas bloqueantes.

---

## 🛠️ Instalación (Marketplace nativo)

> En Home Assistant **2026.11+**, HACS ha sido reemplazado por el **Marketplace** integrado. Esta integración se instala como **repositorio personalizado** del Marketplace.

1. Ve a **Ajustes → Marketplace** (o **Ajustes → Complementos y Marketplace**).
2. Menú **⋮ → Repositorios personalizados**.
3. Pega la URL `https://github.com/DIAZGZA/mi-repositorio-casetero` y categoría **Integración**.
4. Busca **"Línea 603 El Casetero Zaragoza"**, **Descarga** y **reinicia Home Assistant**.

### Instalación manual (alternativa)

1. Copia la carpeta `custom_components/casetero_603/` dentro de `config/` de tu Home Assistant.
2. La ruta final debe quedar `config/custom_components/casetero_603/sensor.py`.
3. **Reinicia Home Assistant**.

---

## ⚙️ Configuración

Se configura **desde la interfaz**, no por YAML:

[![Añadir integración](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=casetero_603)

1. **Ajustes → Dispositivos y servicios → Añadir integración**.
2. Busca **"Línea 603 El Casetero Zaragoza"**.
3. Introduce el **poste** de la parada. La **603 es interurbana (Consorcio/CTAZ)**, así que su poste es **`rural-…`** (p. ej. `rural-220`). Si pones solo dígitos se asume interurbano (`rural-`); para una parada urbana usa `tuzsa-…`. Puedes repetir el proceso para varias paradas.

Se creará una entidad por parada: `sensor.casetero_parada_<nº>`.

---

## 📊 Tarjeta de ejemplo (Lovelace / Markdown)

```yaml
type: markdown
title: "🚍 Casetero 603"
content: >
  ### Próximo autobús: **{{ states('sensor.casetero_parada_1246') }}**

  {% set proximos = state_attr('sensor.casetero_parada_1246', 'proximas_llegadas') %}
  {% if proximos %}
  {% for p in proximos[:3] %}- {{ p }}
  {% endfor %}
  {% else %}
  No hay autobuses 603/613 próximos.
  {% endif %}

  *Actualizado: {{ state_attr('sensor.casetero_parada_1246', 'actualizado_en') }}*
```

> Sustituye `1246` por el número de tu parada.

---

## ⚠️ Limitaciones / fuente de datos

* La **603 es una línea interurbana del Consorcio de Transportes del Área de Zaragoza (CTAZ) / Avanza**. El tiempo real por poste procede del portal de datos abiertos municipal (`zaragoza.es`), que **cubre sobre todo paradas urbanas** y puede **no exponer** la 603 en algunas paradas.
* La API municipal de tiempos es **intermitente**: a veces responde `Parametros incorrectos`. En esos casos el sensor queda temporalmente **no disponible** y reintenta solo.
* Usa el número de poste correcto (el que aparece en la propia parada o en el portal de datos abiertos de Zaragoza).

---

## 📄 Licencia

Proyecto bajo **Licencia MIT** (ver `LICENSE`).

## 🤝 Contribuciones

Si cambia el formato de la web de origen y falla el parseo, abre un **Issue** o un **Pull Request**.
