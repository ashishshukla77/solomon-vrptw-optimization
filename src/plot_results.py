import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
df=pd.read_csv(ROOT/"results/heuristic_results.csv")
c=df[df.instance.str.upper()=="C101"]
ax=c.plot(x="method", y="distance", kind="bar", legend=False)
ax.set_ylabel("Total distance")
ax.set_title("C101 heuristic comparison")
plt.tight_layout()
plt.savefig(ROOT/"figures/c101_method_comparison.png", dpi=180)
