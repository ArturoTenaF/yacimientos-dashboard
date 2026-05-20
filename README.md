# Dashboard de Yacimientos de Mexico

Proyecto base para analizar produccion y reservas por campo usando archivos CSV.

## Estructura

```text
yacimientos-dashboard/
├── data/
│   ├── PRODUCCION_CAMPOS.csv
│   └── RESERVAS_CAMPO.csv
├── scripts/
│   └── analisis.py
├── dashboard/
│   └── dashboard_yacimientos_mexico.html
├── requirements.txt
└── README.md
```

## Uso

1. Instala dependencias:

```bash
pip install -r requirements.txt
```

2. Reemplaza los CSV de `data/` con tus datos.

3. Genera el dashboard:

```bash
python scripts/analisis.py
```

El resultado se guarda en `dashboard/dashboard_yacimientos_mexico.html`.

## Columnas esperadas

`PRODUCCION_CAMPOS.csv`:

- `campo`
- `region`
- `anio`
- `mes`
- `aceite_bpd`
- `gas_mmpcd`
- `agua_bpd`

`RESERVAS_CAMPO.csv`:

- `campo`
- `region`
- `anio`
- `reserva_1p_mmbl`
- `reserva_2p_mmbl`
- `reserva_3p_mmbl`

El script intenta normalizar nombres frecuentes como `año`, `produccion_aceite`, `gas`, `1p`, `2p` y `3p`.
