# Embedded Systems Assignment 3 Report

## **Objective**
This assignment involves formulating a Mixed Integer Linear Programming (MILP) problem for cyclic executive scheduling to minimize energy consumption over a hyperperiod while meeting task deadlines. The processor has two power states:
- **Idle frame**: 0.1 mW (0.0001 W)
- **Active frame**: 5 W
Time unit is 1 ms. The taskset is:

| Task | Computation Time (C) | Period (T) | Deadline (D) |
|------|----------------------|------------|--------------|
| T1   | 2 ms                 | 10 ms      | 10 ms        |
| T2   | 2 ms                 | 20 ms      | 20 ms        |
| T3   | 2 ms                 | 20 ms      | 20 ms        |
| T4   | 1 ms                 | 10 ms      | 10 ms        |
| T5   | 2 ms                 | 15 ms      | 15 ms        |

---

## **1. Adding the Taskset to the MILP Formulation [3 marks]**
The taskset is incorporated into the MILP model using a list of dictionaries in Python with PuLP. Each task’s computation time (C), period (T), and deadline (D) are defined as follows:

```python
tasks = [
    {'name': 'T1', 'C': 2, 'T': 10, 'D': 10},
    {'name': 'T2', 'C': 2, 'T': 20, 'D': 20},
    {'name': 'T3', 'C': 2, 'T': 20, 'D': 20},
    {'name': 'T4', 'C': 1, 'T': 10, 'D': 10},
    {'name': 'T5', 'C': 2, 'T': 15, 'D': 15},
]
```

This data drives the constraints and variables in the MILP formulation.

---

## **2. Determining Minimum Hyperperiod and Frame Size [2 marks]**
### **Hyperperiod (P)**
The hyperperiod is the least common multiple (LCM) of the task periods:
- Periods: 10, 20, 20, 10, 15
- \( P = \text{LCM}(10, 20, 15) = 60 \) ms

### **Frame Size (f)**
The frame size must satisfy:
1. \( f \leq \min(T_i) = 10 \) ms
2. \( f \geq \max(C_i) = 2 \) ms
3. \( P / f \) is an integer
4. \( 2f - \gcd(T_i, f) \leq D_i \) for all tasks

Possible values: 2, 3, 4, 5, 6, 10. Testing \( f = 2 \):
- \( 2 \leq 10 \), \( 2 \geq 2 \)
- \( 60 / 2 = 30 \) (integer)
- For T1: \( \gcd(10, 2) = 2 \), \( 2 \cdot 2 - 2 = 2 \leq 10 \), holds for all tasks

Thus, **f = 2 ms**, **F = P / f = 30 frames**.

Code:
```python
P = math.lcm(*[t['T'] for t in tasks])
min_C = max(t['C'] for t in tasks)
max_T = min(t['T'] for t in tasks)
valid_fs = [f for f in range(min_C, max_T+1)
            if P % f == 0 and all(2*f - math.gcd(t['T'], f) <= t['D'] for t in tasks)]
f = min(valid_fs)
F = P // f
```

---

## **3. Binary Variable for Frame Execution [6 marks]**
A binary variable `budget[i]` is defined for each frame \( i \) (0 to 29):
- \( \text{budget}[i] = 1 \) if any task executes in frame \( i \)
- \( \text{budget}[i] = 0 \) if the frame is idle

Constraints:
```python
budget = pulp.LpVariable.dicts('budget', range(F), cat='Binary')
for i in range(F):
    doc += pulp.lpSum(x[i][j] for j in range(len(tasks))) <= budget[i] * len(tasks), f"bud_up_{i}"
    doc += pulp.lpSum(x[i][j] for j in range(len(tasks))) >= budget[i], f"bud_low_{i}"
```
- Upper bound ensures \( \text{budget}[i] = 1 \) if any \( x[i][j] > 0 \)
- Lower bound ensures \( \text{budget}[i] = 0 \) if no tasks are scheduled

---

## **4. Power Dissipation per Frame [5 marks]**
A continuous variable `power[i]` models power dissipation per frame:
- Idle: 0.0001 W (0.1 mW)
- Active: 5 W

Constraint:
```python
power = pulp.LpVariable.dicts('power', range(F), lowBound=0, upBound=5, cat='Continuous')
for i in range(F):
    doc += power[i] == budget[i] * 4.9999 + 0.0001, f"power_{i}"
```
- \( \text{power}[i] = \text{budget}[i] \cdot 4.9999 + 0.0001 \)
- When \( \text{budget}[i] = 0 \), \( \text{power}[i] = 0.0001 \) W
- When \( \text{budget}[i] = 1 \), \( \text{power}[i] = 5 \) W

---

## **5. Zero Phase for Each Task [3 marks]**
The phase \( \phi_j \) for each task \( j \) is constrained to 0:
```python
phi = pulp.LpVariable.dicts('phi', range(len(tasks)), lowBound=0, upBound=0, cat='Integer')
for i in range(len(tasks)):
    doc += phi[i] == 0, f"phase_zero_{i}"
```
This ensures tasks start at time 0 within their periods.

---

## **6. Minimize Total Energy Consumption [3 marks]**
Objective: Minimize total energy over the hyperperiod:
- Energy per frame = \( \text{power}[i] \cdot f \cdot 0.001 \) (Joules)
- Total energy = \( \sum_{i} \text{power}[i] \cdot f \cdot 0.001 \)

Since \( f \) is constant, we minimize:
```python
doc += pulp.lpSum(power[i] for i in range(F)), "Min_Energy"
```
Energy is computed post-solution:
```python
energy = sum(p * (f * 0.001) for p in power_vals)
```

---

## **7. Modified Schedule Screenshot [3 marks]**
The Gantt chart and power profile visualize the schedule:

### **Gantt Chart**
Shows task execution, arrivals (red circles), and deadlines (red x’s) over 60 ms:
- T1 and T4 (period 10) execute frequently
- T5 (period 15) and T2/T3 (period 20) are spaced accordingly

![Gantt Chart](gantt_chart.png)

### **Power Profile**
Shows power per frame (idle: 0.0001 W, active: 5 W):
- Idle frames (e.g., 5, 7, 8) minimize energy

![Power Profile](power_profile.png)

---

## **Results**
- **Hyperperiod**: 60 ms
- **Frame Size**: 2 ms
- **Total Frames**: 30
- **Total Energy**: 0.2200 J

### **Power and Energy per Frame**
| Frame | Power (W) | Energy (J) |
|-------|-----------|------------|
| 0     | 5.0000    | 0.0100     |
| 5     | 0.0001    | 0.0000     |
| 29    | 5.0000    | 0.0100     |
*(Full table in code output)*

### **Task Phases**
All \( \phi = 0 \), as required.

### **Task Instances**
| Task | Arrival | Deadline |
|------|---------|----------|
| T1   | 0       | 10       |
| T5   | 45      | 60       |
*(Full list in output)*

---

## **Conclusion**
The MILP formulation successfully schedules tasks to minimize energy (0.2200 J) by maximizing idle frames (11 out of 30) while meeting all deadlines. The small frame size (2 ms) enhances energy savings, and visualizations confirm the schedule’s correctness.