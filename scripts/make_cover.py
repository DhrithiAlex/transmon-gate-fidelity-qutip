"""Regenerate the evidence-based README/social-preview cover from the SciPy model."""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
from transmon_fidelity.fidelity import average_gate_fidelity
ROOT=Path(__file__).resolve().parents[1]
t1=np.geomspace(.1,100,75);t2=np.geomspace(.1,100,75)
data=np.full((len(t2),len(t1)),np.nan)
for i,b in enumerate(t2):
    for j,a in enumerate(t1):
        if b<=2*a:
            data[i,j]=max(1e-14,1-average_gate_fidelity("X",1000*a,1000*b,duration=20))
fig=plt.figure(figsize=(12.8,6.4),dpi=100,facecolor="#102d41")
fig.text(.055,.90,"QUANTUM CONTROL  /  COMPUTATIONAL PHYSICS",color="#8ad4c8",fontsize=12,weight="bold")
fig.text(.055,.74,"Transmon\nGate Fidelity",color="white",fontsize=37,weight="bold",ha="left",va="top",linespacing=1.1)
fig.text(.057,.40,"Driven Lindblad dynamics\nX and Hadamard gates\nRelaxation · pure dephasing",color="#c5dae0",fontsize=16,va="top",linespacing=1.55)
f=average_gate_fidelity("X",50_000,80_000,duration=20)
fig.text(.057,.16,f"{100*f:.5f}%  model fidelity",fontsize=18,color="#8ad4c8",weight="bold")
fig.text(.057,.11,"X gate · 20 ns · T₁ = 50 µs · T₂ = 80 µs",fontsize=10,color="#c5dae0")
fig.text(.057,.045,"DHRITHI MARIA  ·  SYNTHETIC TWO-LEVEL MODEL",fontsize=9,color="#99bac6",weight="bold")
ax=fig.add_axes([.57,.14,.319,.69],facecolor="#29485b")
cmap=plt.colormaps["viridis"].copy();cmap.set_bad("#29485b")
im=ax.pcolormesh(t1,t2,data,shading="nearest",cmap=cmap,norm=LogNorm(vmin=np.nanmin(data),vmax=np.nanmax(data)))
ax.set_xscale("log");ax.set_yscale("log")
ax.set_xlabel("Relaxation T₁ (µs)",color="#e2ecef",fontsize=12);ax.set_ylabel("Coherence T₂ (µs)",color="#e2ecef",fontsize=12)
ax.set_title("Average X-gate infidelity · 20 ns",color="white",fontsize=13,pad=14)
ax.tick_params(colors="#e2ecef",which="both");ax.spines[:].set_color("#547786")
ax.plot(t1,2*t1,"--",lw=1,color="white",alpha=.7)
ax.set_xlim(.1,100);ax.set_ylim(.1,100)
ax.scatter([50],[80],s=75,facecolors="none",edgecolor="white",lw=1.7)
ax.text(.12,50,"T₂ > 2T₁\nexcluded",color="#b5cfd7",fontsize=10,va="center")
cb=fig.colorbar(im,cax=fig.add_axes([.91,.14,.017,.69]));cb.ax.tick_params(colors="#e2ecef",labelsize=9);cb.outline.set_edgecolor("#547786")
fig.savefig(ROOT/"assets"/"transmon-cover.png",dpi=100)
plt.close(fig)
print("Baseline X:",f,"H:",average_gate_fidelity("H",50000,80000,duration=30))
