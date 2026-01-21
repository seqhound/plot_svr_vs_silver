"""
Generate a synthetic (not historical) mapping between COMEX silver price (USD)
and an estimated SVR ETF price (CAD) under simple linear scale scenarios.

This script does NOT use market history — it creates hypothetical mappings so
you can quickly see rough ETF price ranges given silver future prices.

By default it uses two scale factors (conservative and aggressive) and an
USD->CAD FX rate. You can change the scale factors or FX via CLI.

Usage example:
    python synthetic_svr_mapping.py --min 20 --max 100 --factors 0.30 0.50 --fx 1.35 --examples 20 100 --out synthetic_map

Outputs:
  - synthetic_map.png and synthetic_map.pdf (print-ready, 300 DPI)
  - synthetic_map.csv (Silver_USD, Silver_CAD, SVR_factor_<factor> columns)

Note: Factors are simple multipliers so SVR_CAD = factor * Silver_USD * FX.
      Choose factors that reflect how many CAD dollars of ETF price you'd
      expect per CAD-dollar of silver price. These are for rough comparison only.
"""
import argparse
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


def main():
    p = argparse.ArgumentParser(description='Create synthetic SVR vs Silver mappings (no market history)')
    p.add_argument('--min', type=float, default=20.0, help='Minimum silver price (USD)')
    p.add_argument('--max', type=float, default=100.0, help='Maximum silver price (USD)')
    p.add_argument('--steps', type=int, default=161, help='Number of points across range')
    p.add_argument('--factors', type=float, nargs='+', default=[0.30, 0.50], help='Scale factors (e.g., 0.30 0.50)')
    p.add_argument('--fx', type=float, default=1.35, help='USD->CAD FX rate (e.g., 1.35)')
    p.add_argument('--examples', type=float, nargs='+', default=[20.0, 100.0], help='Example silver USD prices to mark on plot')
    p.add_argument('--out', type=str, default='synthetic_map', help='Output basename (no extension)')
    p.add_argument('--paper', type=str, default='A4', help="Paper size: 'A4', 'letter', or custom like '10x7' (inches)")
    p.add_argument('--dpi', type=int, default=300, help='DPI for output (300 recommended for print)')
    args = p.parse_args()

    silver_usd = np.linspace(args.min, args.max, args.steps)
    silver_cad = silver_usd * args.fx

    # Build DataFrame
    df = pd.DataFrame({'Silver_USD': silver_usd, 'Silver_CAD': silver_cad})
    for f in args.factors:
        col = f'SVR_factor_{f:.2f}'
        df[col] = f * silver_cad

    # Determine figure size
    paper = args.paper.lower()
    if paper == 'a4':
        figsize = (11.69, 8.27)
    elif paper == 'letter':
        figsize = (11.0, 8.5)
    else:
        try:
            w, h = paper.split('x')
            figsize = (float(w), float(h))
        except Exception:
            figsize = (11.69, 8.27)

    plt.close('all')
    fig, ax = plt.subplots(figsize=figsize)

    # Plot each factor line
    for f in args.factors:
        col = f'SVR_factor_{f:.2f}'
        ax.plot(df['Silver_USD'], df[col], label=f'factor {f:.2f} (SVR = {f:.2f} * Silver_CAD)')

    # Mark example points
    for ex in args.examples:
        ex_cad = ex * args.fx
        labels = []
        for f in args.factors:
            val = f * ex_cad
            ax.plot(ex, val, 'o')
            labels.append(f'{ex}$ → {val:.2f} CAD (f={f:.2f})')
        # annotate near first factor point
        ax.annotate('\n'.join(labels), xy=(ex, f * ex_cad), xytext=(5, 5), textcoords='offset points', fontsize=8)

    ax.set_xlabel('COMEX Silver Futures Price (USD)')
    ax.set_ylabel('Estimated SVR Price (CAD)')
    ax.set_title('Synthetic SVR vs Silver (no historical data)')
    ax.grid(True, linestyle='--', linewidth=0.5)
    ax.legend()
    fig.tight_layout()

    png = args.out + '.png'
    pdf = args.out + '.pdf'
    csv = args.out + '.csv'
    fig.savefig(png, dpi=args.dpi, bbox_inches='tight')
    fig.savefig(pdf, dpi=args.dpi, bbox_inches='tight')
    df.to_csv(csv, index=False, float_format='%.4f')

    print(f'Wrote: {png}, {pdf}, {csv} (fx={args.fx}, factors={args.factors})')


if __name__ == '__main__':
    main()
