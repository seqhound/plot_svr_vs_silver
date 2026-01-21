# SVR vs COMEX Silver (SI=F) plot

This small script downloads historical close prices for the Canadian iShares silver ETF `SVR.TO` and COMEX silver futures (`SI=F`) from Yahoo Finance and plots ETF price vs silver price for points where silver price is between 20 and 100 USD.

Files added:
- `scripts/plot_svr_vs_silver.py` — main script
- `requirements.txt` — Python dependencies

Quick start (PowerShell):

1. Create a virtual environment (optional but recommended):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
``` 

2. Install dependencies:

```powershell
pip install -r requirements.txt
```

3. Run the script (example):

```powershell
python .\scripts\plot_svr_vs_silver.py --start 2020-01-01 --end 2026-01-01 --out svr_vs_silver
```

By default the script will save both a high-resolution PNG and a PDF ready for printing (A4 landscape, 300 DPI). To customize output use:

```powershell
# PDF only, letter size, 300 DPI
python .\scripts\plot_svr_vs_silver.py --out svr_vs_silver_print --format pdf --paper letter --dpi 300

# PNG only, custom size 10x7 inches
python .\scripts\plot_svr_vs_silver.py --out svr_vs_silver_print --format png --paper 10x7 --dpi 300
```

To produce a time-series overlay (SVR and Silver on the same date axis) and save the aligned, filtered data to CSV:

```powershell
python .\scripts\plot_svr_vs_silver.py --start 2020-01-01 --end 2026-01-01 --out svr_vs_silver_print --format both --paper A4 --dpi 300 --timeseries --save-csv
```

This will generate:
- `svr_vs_silver_print.png`/`.pdf` — scatter + regression (if format includes png/pdf)
- `svr_vs_silver_print_timeseries.png`/`.pdf` — time-series overlay plot
- `svr_vs_silver_print.csv` — filtered CSV with Date, SVR, Silver
```

Notes and assumptions:
- The script assumes the TSX ticker `SVR.TO` for the SVR ETF. If your broker uses a different symbol, change the `svr_ticker` variable in the script or pass a modified script.
- The COMEX silver futures ticker used is `SI=F` as listed on Yahoo Finance.
- No currency conversion is performed: SVR is plotted in CAD (as quoted on TSX) and silver futures are USD. The x-axis is silver price in USD; the y-axis is SVR price in CAD.
- The script needs an internet connection to fetch data from Yahoo via `yfinance`.

If you want SVR prices converted to USD (or vice versa) before plotting, tell me and I will add USD/CAD FX conversion.
