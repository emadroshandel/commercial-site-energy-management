# The model

This page gives the equations behind the code. The numbers in brackets are the
equation numbers in the [paper](https://doi.org/10.1109/EICEEAI60672.2023.10590218).
The time step is one hour and the simulation covers one year (8760 hours).

## 1. Wind turbine: `csem/wind.py`

The output of one turbine depends on the wind speed $w$ (1):

$$
P_w(t)=\eta_w\begin{cases}
0 & w < w_c \ \text{or}\ w > w_f\\
P_{w,r}\left(\dfrac{w-w_c}{w_t-w_c}\right)^3 & w_c \le w < w_t\\
P_{w,r} & w_t \le w \le w_f
\end{cases}
$$

$w_c$, $w_t$ and $w_f$ are the cut-in, rated and cut-out speeds, $P_{w,r}$ is the
rated power and $\eta_w$ is the electrical efficiency of the turbine system.

## 2. EV parking lot: `csem/ev.py`

Four quantities are uncertain: the number of EVs each day and, for each EV, the
arrival hour, the departure hour and the state of charge (SOC) at arrival. They
are drawn from normal distributions (9). Draws outside a sensible range are
repeated.

| Quantity | Distribution | Range kept |
|---|---|---|
| EVs per day | N(5, 1) | 4 to 7 |
| Arrival hour | N(8, 3) | 7 to 9 |
| Departure hour | N(15, 3) | 14 to 18 |
| Arrival SOC | N(50 %, 30 %) | 20 % to 85 % |

Each EV charges at charger power from arrival until it is full or leaves (7, 8).
The EVs only charge; they do not feed energy back. The grid connection can always
supply the chargers, so the EV demand does not depend on the design and is
computed once.

## 3. Hourly power balance: `csem/dispatch.py`

The first step compares wind generation with the demand of the site and the EVs:

$$B(t) = N_w P_w(t) - P_l(t) - P_{ev}(t)$$

**Surplus, $B(t) > 0$.** The battery is charged first. The rest is exported up
to the limit $P_e^{max}$ (11), and anything above the limit is dumped (12):

$$P_{ch}=\min\left(B,\ N_b P_b,\ \frac{E_{max}-E}{\eta}\right)$$

$$P_e=\min(P_e^{max},\ B-P_{ch}) \qquad P_d = B-P_{ch}-P_e$$

**Shortage, $B(t) < 0$.** The battery is discharged first and the grid supplies
the rest (10):

$$P_{dch}=\min\left(-B,\ N_b P_b,\ (E-E_{min})\,\eta\right) \qquad P_i=-B-P_{dch}$$

The energy stored in the battery follows from (2) to (6):

$$E(t+1)=E(t)+\eta P_{ch}(t)-\frac{P_{dch}(t)}{\eta},\qquad \eta=\sqrt{\eta_{\text{round trip}}}$$

$E_{min}$ and $E_{max}$ are the SOC limits multiplied by the capacity $N_b E_b$. The battery
is charged only from surplus wind, never from the grid.

## 4. Economics: `csem/economics.py`

The present value of 1 $ paid every year for $n$ years at the rate $x$ is

$$A(x,n)=\frac{(1+x)^n-1}{x(1+x)^n},$$

and the capital recovery factor is its inverse, $CRF(x,n)=1/A(x,n)$ (16, 17).

**Components (18 to 20).** The net present cost (NPC) of one unit contains the
capital cost $CC$, the replacements $RC_1$ and the yearly maintenance $MC_1$:

$$NPC_{unit}=CC+RC_1\sum_{y\,\in\,\text{replacement years}}\frac{1}{(1+i)^y}+MC_1\,A(i,n)$$

A part with a 10-year life in a 20-year project is replaced once, in year 10.

**Grid (21, 22).** The yearly bill is the cost of imports minus the income from
exports. The real rate $j$ includes the yearly growth $e$ of electricity prices:

$$EC=\sum_t R(t)P_i(t)-\sum_t FT(t)P_e(t),\qquad NPC_g=EC\cdot A(j,n),\qquad j=\frac{i-e}{1+e}$$

**Cost of energy (13 to 15).** This is the quantity that is minimised:

$$COE=\frac{NPC_c\,CRF(i,n)+NPC_g\,CRF(j,n)}{E_{annual}}$$

$E_{annual}$ is the yearly demand of the site and the EVs.

**Payback period.** This is the net present cost of the components divided by the
reduction of the yearly bill, compared with the same site without wind and battery.

## 5. Optimisation: `csem/pso.py`

Particle swarm optimisation searches for the numbers of turbines $N_w$ and
battery packages $N_b$ with the lowest COE. Every particle $x$ remembers its own best
design $p$, and all of them know the best design $g$ found so far:

$$v \leftarrow \omega v + c_1 r_1 (p-x) + c_2 r_2 (g-x), \qquad x \leftarrow x+v$$

$r_1$ and $r_2$ are random numbers between 0 and 1. Positions are rounded to whole
units before the cost is calculated. The inertia weight $\omega$ falls linearly from
0.9 to 0.9 × 0.3 during the search. This is how the code uses the damping factor in
the paper.

## 6. Parameters

All inputs are in `csem/config.py`. Each one is marked `[paper]` if it is given in the
paper or `[assumed]` if it is not. Check the assumed values before you use the model
for a real site.
