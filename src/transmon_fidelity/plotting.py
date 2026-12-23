import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm

def plot_fidelity_heatmap(F, T1_vals, T2_vals, gate, ax):
    """Plot actual infidelity on a log scale; invalid coherence pairs masked."""
    T1_us=np.asarray(T1_vals)/1e3
    T2_us=np.asarray(T2_vals)/1e3
    error=np.ma.masked_invalid(1-np.asarray(F))
    positive=error.compressed(); positive=positive[positive>0]
    cmap=plt.colormaps['viridis'].copy();cmap.set_bad('#e0e5e9')
    im=ax.pcolormesh(T2_us,T1_us,np.ma.masked_less_equal(error,0),cmap=cmap,
                    norm=LogNorm(vmin=float(positive.min()),vmax=float(positive.max())),shading='nearest')
    plt.colorbar(im,ax=ax,label='Average gate infidelity (1 − F)')
    diag=np.linspace(T2_us.min(),T2_us.max(),200)
    ax.plot(diag,diag/2,'--',lw=1.3,color='#1d374b',label='T₂ = 2T₁')
    ax.set_xlim(T2_us.min(),T2_us.max());ax.set_ylim(T1_us.min(),T1_us.max())
    ax.set_title(f'{gate} gate · {20 if gate=="X" else 30} ns')
    ax.set_xlabel('Coherence T₂ (µs)');ax.set_ylabel('Relaxation T₁ (µs)')
    ax.legend(loc='upper right',fontsize=8)
