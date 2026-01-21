"""
Plot SVR (Canadian iShares silver ETF) price vs COMEX silver futures price (SI=F).

Assumptions made:
- SVR is the TSX-listed iShares silver ETF accessible as "SVR.TO" on Yahoo Finance.
- COMEX silver futures ticker on Yahoo is "SI=F".
- We will filter rows where silver futures closing price is between 20 and 100 USD and plot
  ETF price (in CAD) vs silver price (USD) on a scatter plot with a regression line.

Usage:
    python plot_svr_vs_silver.py --start 2016-01-01 --end 2026-01-01 --out svr_vs_silver.png

Requires internet access to download data from Yahoo via yfinance.
"""
import argparse
from datetime import datetime
import numpy as np
import pandas as pd
import yfinance as yf
import matplotlib.pyplot as plt
import seaborn as sns

def fetch_close(ticker, start, end):
    t = yf.Ticker(ticker)
    df = t.history(start=start, end=end)
    if df.empty:
        raise RuntimeError(f"No data returned for {ticker} between {start} and {end}")
    return df['Close'].rename(ticker)

def main(args):
    sns.set(style='whitegrid')

    # Tickers (assumptions)
    svr_ticker = 'SVR.TO'   # SVR on TSX (quoted in CAD)
    cgl_ticker = 'CGL.TO'   # CGL on TSX (Canadian gold ETF)
    silver_ticker = 'SI=F'  # COMEX silver futures (USD)
    gold_ticker = 'GC=F'    # COMEX gold futures (USD)

    print(f"Downloading {svr_ticker}, {cgl_ticker}, {silver_ticker} and {gold_ticker} from {args.start} to {args.end}...")
    svr = fetch_close(svr_ticker, args.start, args.end)
    cgl = fetch_close(cgl_ticker, args.start, args.end)
    silver = fetch_close(silver_ticker, args.start, args.end)
    gold = fetch_close(gold_ticker, args.start, args.end)

    # Align by date
    df = pd.concat([svr, cgl, silver, gold], axis=1, join='inner')
    df.columns = ['SVR', 'CGL', 'Silver', 'Gold']
    df = df.dropna()

    # Filter by silver price range (USD)
    mask = (df['Silver'] >= args.min_silver) & (df['Silver'] <= args.max_silver)
    df_filt = df.loc[mask]

    if df_filt.empty:
        raise RuntimeError(f"No data points where silver is between {args.min_silver} and {args.max_silver} USD")

    x = df_filt['Silver'].values
    y = df_filt['SVR'].values

    # Determine paper size in inches
    paper = args.paper.lower()
    if paper == 'a4':
        # A4 portrait is 8.27 x 11.69 in; use landscape for wider scatter
        figsize = (11.69, 8.27)
    elif paper == 'letter':
        figsize = (11.0, 8.5)
    else:
        # allow custom float input like '10x7'
        try:
            w, h = paper.split('x')
            figsize = (float(w), float(h))
        except Exception:
            figsize = (11.69, 8.27)

    title = f'SVR (SVR.TO) vs COMEX Silver Futures (SI=F) — Silver in [{args.min_silver}, {args.max_silver}] USD'

    # Create high-resolution figure suitable for printing
    plt.figure(figsize=figsize)
    plt.scatter(x, y, s=20, alpha=0.6, label='Data points')

    # Regression line
    coeffs = np.polyfit(x, y, deg=1)
    poly = np.poly1d(coeffs)
    xs = np.linspace(x.min(), x.max(), 200)
    plt.plot(xs, poly(xs), color='red', linewidth=2, label=f'Linear fit: y={coeffs[0]:.4f}x+{coeffs[1]:.2f}')

    plt.xlabel('COMEX Silver Futures Close (USD)')
    plt.ylabel('SVR Close (CAD)')
    plt.title(title)
    plt.legend()
    plt.tight_layout()

    # Save outputs according to requested format(s)
    base_out = args.out
    if args.format in ('png', 'both'):
        out_png = base_out if base_out.lower().endswith('.png') else f"{base_out}.png"
        plt.savefig(out_png, dpi=args.dpi, bbox_inches='tight')
        print(f"Saved PNG to {out_png} (points: {len(df_filt)}, size: {figsize} in, dpi: {args.dpi})")
    if args.format in ('pdf', 'both'):
        out_pdf = base_out if base_out.lower().endswith('.pdf') else f"{base_out}.pdf"
        plt.savefig(out_pdf, dpi=args.dpi, bbox_inches='tight')
        print(f"Saved PDF to {out_pdf} (points: {len(df_filt)}, size: {figsize} in, dpi: {args.dpi})")

    # Save CSV if requested (aligned & filtered)
    if args.save_csv:
        out_csv = base_out if base_out.lower().endswith('.csv') else f"{base_out}.csv"
        # Save Date, SVR, CGL, Silver, Gold
        df_filt.to_csv(out_csv, index_label='Date', date_format='%Y-%m-%d')
        print(f"Saved CSV to {out_csv} (rows: {len(df_filt)})")

    # Time-series overlay (SVR, CGL, Silver, Gold) if requested
    if args.timeseries:
        # Prepare figure
        plt.close('all')
        fig, ax1 = plt.subplots(figsize=figsize)
        ax2 = ax1.twinx()

        # Use the index (dates)
        dates = df_filt.index
        # Left axis: SVR and CGL (CAD)
        ax1.plot(dates, df_filt['SVR'], color='tab:blue', linewidth=1.25, label='SVR (CAD)')
        ax1.plot(dates, df_filt['CGL'], color='tab:green', linewidth=1.0, label='CGL (CAD)')
        # Right axis: Silver and Gold (USD)
        ax2.plot(dates, df_filt['Silver'], color='tab:orange', linewidth=1.0, label='Silver (USD)')
        ax2.plot(dates, df_filt['Gold'], color='tab:red', linewidth=1.0, label='Gold (USD)')

        ax1.set_xlabel('Date')
        ax1.set_ylabel('ETF Close (CAD)', color='tab:blue')
        ax2.set_ylabel('Metal Futures Close (USD)', color='tab:orange')

        # Improve formatting for print
        ax1.tick_params(axis='y', labelcolor='tab:blue')
        ax2.tick_params(axis='y', labelcolor='tab:orange')
        ax1.grid(True, which='major', axis='both', linestyle='--', linewidth=0.5)

        # Legends: combine handles
        h1, l1 = ax1.get_legend_handles_labels()
        h2, l2 = ax2.get_legend_handles_labels()
        ax1.legend(h1 + h2, l1 + l2, loc='upper left')

        plt.title(title + ' — Time-series overlay (SVR, CGL, Silver, Gold)')
        fig.tight_layout()

        # Save time-series outputs
        ts_base = f"{base_out}_timeseries"
        if args.format in ('png', 'both'):
            out_png = ts_base if ts_base.lower().endswith('.png') else f"{ts_base}.png"
            fig.savefig(out_png, dpi=args.dpi, bbox_inches='tight')
            print(f"Saved timeseries PNG to {out_png} (rows: {len(df_filt)}, size: {figsize} in, dpi: {args.dpi})")
        if args.format in ('pdf', 'both'):
            out_pdf = ts_base if ts_base.lower().endswith('.pdf') else f"{ts_base}.pdf"
            fig.savefig(out_pdf, dpi=args.dpi, bbox_inches='tight')
            print(f"Saved timeseries PDF to {out_pdf} (rows: {len(df_filt)}, size: {figsize} in, dpi: {args.dpi})")


if __name__ == '__main__':
    p = argparse.ArgumentParser(description='Plot SVR vs COMEX silver (SI=F)')
    p.add_argument('--start', type=str, default='2020-01-01')
    p.add_argument('--end', type=str, default=datetime.today().strftime('%Y-%m-%d'))
    p.add_argument('--min-silver', type=float, default=20.0)
    p.add_argument('--max-silver', type=float, default=100.0)
    p.add_argument('--out', type=str, default='svr_vs_silver')
    p.add_argument('--format', choices=['png', 'pdf', 'both'], default='both', help='Output format for printable graph')
    p.add_argument('--paper', type=str, default='A4', help="Paper size: 'A4', 'letter', or custom like '10x7' (inches)")
    p.add_argument('--dpi', type=int, default=300, help='DPI for output files (use 300 for print)')
    p.add_argument('--timeseries', action='store_true', help='Also produce a time-series overlay plot (SVR and Silver on same date axis)')
    p.add_argument('--save-csv', action='store_true', help='Save the aligned, filtered data to a CSV file')
    args = p.parse_args()

    main(args)
