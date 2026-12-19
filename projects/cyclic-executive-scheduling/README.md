# Cyclic Executive Scheduling — MILP Optimisation (Embedded Systems)

Energy-aware real-time scheduling formulated as a Mixed Integer Linear Programming problem (Python + PuLP).

- 5-task periodic taskset (periods 10–20 ms), hyperperiod 60 ms, frame size derived from deadline constraints
- MILP minimises energy over the hyperperiod by packing jobs into active frames vs idle frames (5 W active / 0.1 mW idle)
- Deadline, release-time and frame-capacity constraints modelled explicitly

See `REPORT.md` for the full formulation and `cyclic_executive_MILP.ipynb` for the executable notebook.
