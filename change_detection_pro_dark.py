import rasterio
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
import matplotlib.patches as mpatches

# 1. Load & Compute NDVI
def calculate_ndvi(red_path, nir_path):
    with rasterio.open(red_path) as red_src:
        red = red_src.read(1).astype('float32')
        profile = red_src.profile
    with rasterio.open(nir_path) as nir_src:
        nir = nir_src.read(1).astype('float32')
    np.seterr(divide='ignore', invalid='ignore')
    return (nir - red) / (nir + red), profile

ndvi_2020, profile = calculate_ndvi('B04_2020.tiff', 'B08_2020.tiff')
ndvi_2025, _ = calculate_ndvi('B04_2025.tiff', 'B08_2025.tiff')
ndvi_change = ndvi_2025 - ndvi_2020

# Stats
valid_mask = ~np.isnan(ndvi_change)
valid_change = ndvi_change[valid_mask]
valid_2020 = ndvi_2020[~np.isnan(ndvi_2020)]
valid_2025 = ndvi_2025[~np.isnan(ndvi_2025)]

mean_change = np.mean(valid_change)
loss_pct = (np.sum(valid_change < -0.1) / valid_change.size) * 100
gain_pct = (np.sum(valid_change > 0.1) / valid_change.size) * 100
stable_pct = 100.0 - (loss_pct + gain_pct)

# 2. Modern Dark-Mode Scientific Theme
BG_COLOR = '#0f172a'      # Deep Slate Dark
PANEL_BG = '#1e293b'      # Card Background
TEXT_MAIN = '#f8fafc'     # Crisp White
TEXT_MUTED = '#94a3b8'    # Soft Gray
GRID_COLOR = '#334155'

plt.rcParams.update({
    'figure.facecolor': BG_COLOR,
    'axes.facecolor': PANEL_BG,
    'text.color': TEXT_MAIN,
    'axes.labelcolor': TEXT_MUTED,
    'xtick.color': TEXT_MUTED,
    'ytick.color': TEXT_MUTED,
    'axes.edgecolor': GRID_COLOR,
    'font.family': 'sans-serif'
})

fig = plt.figure(figsize=(16, 9), dpi=150)
gs = fig.add_gridspec(2, 3, height_ratios=[1.15, 1], hspace=0.28, wspace=0.18,
                      left=0.04, right=0.94, top=0.86, bottom=0.08)

# Main Title
fig.text(0.04, 0.94, 'HYDERABAD URBAN & VEGETATION CHANGE DETECTION',
         fontsize=18, fontweight='bold', color=TEXT_MAIN)
fig.text(0.04, 0.905, 'ESA Copernicus Sentinel-2 L2A  |  March 2020 vs March 2025  |  Multi-Temporal NDVI & GeoAI Analytics',
         fontsize=10.5, color='#38bdf8')

# Row 1: Spatial Maps (Clean, Scientific Palettes)
ax1 = fig.add_subplot(gs[0, 0])
ax1.imshow(ndvi_2020, cmap='viridis', vmin=-0.1, vmax=0.7)
ax1.set_title('NDVI — March 2020', fontsize=11.5, fontweight='bold', pad=8)
ax1.axis('off')

ax2 = fig.add_subplot(gs[0, 1])
ax2.imshow(ndvi_2025, cmap='viridis', vmin=-0.1, vmax=0.7)
ax2.set_title('NDVI — March 2025', fontsize=11.5, fontweight='bold', pad=8)
ax2.axis('off')

ax3 = fig.add_subplot(gs[0, 2])
im3 = ax3.imshow(ndvi_change, cmap='RdBu', vmin=-0.35, vmax=0.35)
ax3.set_title('NDVI Anomaly (2025 − 2020)', fontsize=11.5, fontweight='bold', pad=8)
ax3.axis('off')
cbar = fig.colorbar(im3, ax=ax3, fraction=0.042, pad=0.03)
cbar.set_label('Δ NDVI (Red = Loss | Blue = Gain)', fontsize=8.5, color=TEXT_MUTED)
cbar.ax.yaxis.set_tick_params(color=TEXT_MUTED)
plt.setp(plt.getp(cbar.ax.axes, 'yticklabels'), color=TEXT_MUTED, fontsize=8)

# Row 2: Classified Mask + Modern Charts
change_class = np.full(ndvi_change.shape, np.nan)
change_class[valid_mask & (ndvi_change < -0.1)] = 0
change_class[valid_mask & (ndvi_change >= -0.1) & (ndvi_change <= 0.1)] = 1
change_class[valid_mask & (ndvi_change > 0.1)] = 2
class_cmap = ListedColormap(['#ef4444', '#334155', '#22c55e'])

ax4 = fig.add_subplot(gs[1, 0])
ax4.imshow(change_class, cmap=class_cmap, vmin=0, vmax=2)
ax4.set_title('Classified Change Mask (±0.1)', fontsize=11.5, fontweight='bold', pad=8)
ax4.axis('off')
patches = [
    mpatches.Patch(color='#ef4444', label=f'Loss ({loss_pct:.1f}%)'),
    mpatches.Patch(color='#334155', label=f'Stable ({stable_pct:.1f}%)'),
    mpatches.Patch(color='#22c55e', label=f'Gain ({gain_pct:.1f}%)')
]
leg = ax4.legend(handles=patches, loc='lower left', facecolor='#0f172a',
                 edgecolor=GRID_COLOR, fontsize=8.5, framealpha=0.9)
for text in leg.get_texts():
    text.set_color(TEXT_MAIN)

# Bar Chart
ax5 = fig.add_subplot(gs[1, 1])
cats = ['Vegetation Loss\n(< −0.1)', 'Stable Urban/Veg\n(−0.1 to +0.1)', 'Vegetation Gain\n(> +0.1)']
vals = [loss_pct, stable_pct, gain_pct]
cols = ['#ef4444', '#64748b', '#22c55e']
bars = ax5.bar(cats, vals, color=cols, width=0.55, edgecolor='none', zorder=3)
ax5.set_title('Land Cover Transition (%)', fontsize=11.5, fontweight='bold', pad=8)
ax5.set_ylim(0, max(vals) * 1.25)
ax5.grid(axis='y', color=GRID_COLOR, linestyle='--', linewidth=0.6, zorder=0)
ax5.spines['top'].set_visible(False)
ax5.spines['right'].set_visible(False)
ax5.tick_params(axis='x', labelsize=8.5)
for bar, v in zip(bars, vals):
    ax5.text(bar.get_x() + bar.get_width()/2, v + 1.5, f'{v:.2f}%',
             ha='center', va='bottom', fontsize=9.5, fontweight='bold', color=TEXT_MAIN)

# Smooth Distribution Comparison
ax6 = fig.add_subplot(gs[1, 2])
ax6.hist(valid_2020, bins=60, range=(-0.25, 0.75), density=True, alpha=0.45, color='#38bdf8', label='March 2020', zorder=3)
ax6.hist(valid_2025, bins=60, range=(-0.25, 0.75), density=True, alpha=0.45, color='#fb923c', label='March 2025', zorder=3)
ax6.set_title('NDVI Spectral Distribution', fontsize=11.5, fontweight='bold', pad=8)
ax6.set_xlabel('NDVI Value', fontsize=9)
ax6.set_ylabel('Density', fontsize=9)
ax6.grid(color=GRID_COLOR, linestyle='--', linewidth=0.6, zorder=0)
ax6.spines['top'].set_visible(False)
ax6.spines['right'].set_visible(False)
leg2 = ax6.legend(facecolor=BG_COLOR, edgecolor=GRID_COLOR, fontsize=8.5)
for text in leg2.get_texts():
    text.set_color(TEXT_MAIN)

# Subtle Footer
footer = f"Mean ΔNDVI: {mean_change:+.4f}   •   Loss: {loss_pct:.2f}%   •   Stable: {stable_pct:.2f}%   •   Gain: {gain_pct:.2f}%   •   CRS: WGS 84 (EPSG:4326)   •   Author: Vignesh Junuthula"
fig.text(0.5, 0.025, footer, ha='center', va='center', fontsize=9, color=TEXT_MUTED)

plt.savefig('hyderabad_ndvi_dark_pro.png', dpi=300, facecolor=BG_COLOR, bbox_inches='tight')
print("Saved: hyderabad_ndvi_dark_pro.png")
print(f"Mean NDVI Change: {mean_change:+.4f} | Loss: {loss_pct:.2f}% | Stable: {stable_pct:.2f}% | Gain: {gain_pct:.2f}%")
plt.show()
