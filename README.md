# ISE 3230 Final Project - Music Festival Schedule Optimization

## Team Members

- Elliot Corso
- Anna Mansur
- Sophiya Khurana

## Problem Description

The goal of this optimization model is to create a three-day music festival schedule that maximizes audience interest while minimizing scheduling conflicts between artists with overlapping audiences. The festival has three stages, with different audience capacities, and four performance time slots per day.

The model determines which artists should be selected, which stage they should perform on, and which time slot they should be assigned. It also considers artist popularity, booking costs, expected attendance, stage capacities, and audience overlap.

The model assumes that all artists are available during every time slot. Each artist can perform at most once during the festival, and each stage can host at most one artist during a time slot.

### Indices

- $i,j \in I$: Artists
- $s \in S$: Stages
- $t \in T$: Performance time slots

There are over 50 potential artists, 3 stages, and 36 total time slots, 12 times slots a day. 

### Parameters

| Parameter | Description |
|---|---|
| $L_i$ | Spotify monthly listeners for artist $i$ |
| $P_i$ | Normalized popularity score of artist $i$, ranging from 0 to 100 |
| $C_i$ | Estimated booking cost of artist $i$ |
| $A_i$ | Expected attendance for artist $i$ |
| $K_s$ | Maximum audience capacity of stage $s$ |
| $B$ | Total festival artist booking budget |
| $O_{ij}$ | Estimated audience overlap between artists $i$ and $j$, ranging from 0 to 1 |
| $\lambda$ | Weight assigned to scheduling conflict penalties |
| $U$ | Set of unique artist pairs with audience overlap greater than or equal to 0.60 | 

### Popularity Score

Artist popularity is calculated using Spotify monthly listener counts. A logarithmic transformation is used to normalize the listener counts so artists with extremely large listener counts won't skew the popularity scores.

$$
P_i =
100\left(
\frac{\ln(1+L_i)-\ln(1+L_{\min})}
{\ln(1+L_{\max})-\ln(1+L_{\min})}
\right)
$$

This will give a popularity score between 0 and 100, higher values represent more popular artists.

### Booking Cost

Booking costs used are set values based off of the artist popularity score.

| Pop. Score | Cost |
|---|---:|
| $P_i\le$ 25 | $500,000 |
| $25 < P_i \le 50$ | $1,000,000 |
| $50 < P_i \le 75$ | $2,000,000 |
| $P_i \le 100$ | $4,000,000 |

### Expected Attendance

Expected attendance is estimated based on artist popularity.

$$
A_i = 2000 + 180P_i
$$

This estimates attendance between approximately 2,000 and 20,000 people.

### Stage Capacities

Maximum audience capacity for each stage:

| Stage | Capacity |
|---|---:|
| Main Stage | 20,000 |
| Second Stage | 15,000 |
| Third Stage | 10,000 |

### Audience Overlap

Audience overlap estimates how similar the audiences of two artists are based on their primary genres. A genre similarity matrix is used to assign an overlap value to each pair of artists.

The parameter $O_{ij}$ represents the estimated audience overlap between artists $i$ and $j$. Values range from 0 to 1, with higher values representing more similar audiences and lower values representing less similar audiences.

These values are estimates based on genre similarity rather than actual shared listener data.

## Decision Variables

| Variable | Description |
|---|---|
| $x_{ist}$ | 1 if artist $i$ is assigned to stage $s$ during time slot $t$; 0 otherwise |
| $y_i$ | 1 if artist $i$ is selected for the festival; 0 otherwise |
| $z_{ijt}$ | 1 if artists $i$ and $j$ perform at the same time during time slot $t$; 0 otherwise |

All decision variables are binary.

$$
x_{ist}, y_i, z_{ijt} \in \{0,1\}
$$

## Objective Function

The objective is to maximize total artist popularity while minimizing scheduling conflicts between artists with overlapping audiences.

$$
\max Z = \sum_{i \in I} P_i y_{i} - \lambda \sum_{(i,j)\in U}\sum_{t \in T} O_{ij}z_{ijt}
$$

The first term maximizes the total popularity of the selected artists. Artists with higher popularity scores contribute more to the objective.

The second term penalizes scheduling artists with overlapping audiences at the same time. When two artists with similar audiences perform simultaneously, some audience members may have to choose between the performances. The overlap parameter determines the size of the penalty, and $\lambda$ controls how strongly the model prioritizes avoiding these conflicts.

A larger value of $\lambda$ places more importance on reducing audience overlap, while a smaller value places more importance on selecting the most popular artists.

## Constraints

### Budget Constraint

The total booking cost of all selected artists cannot exceed the festival's budget.

$$
\sum_{i \in I} C_i y_i \leq B
$$

### Artist Assignment Constraint

Each selected artist must be assigned to exactly one stage and one time slot. Artists who are not selected cannot be assigned to a performance.

$$
\sum_{s \in S}\sum_{t \in T} x_{ist} = y_i
\qquad \forall i \in I
$$

### Stage Availability Constraint

Each stage can host at most one artist during a given time slot.

$$
\sum_{i \in I} x_{ist} \leq 1
\qquad \forall s \in S,\ t \in T
$$

### Stage Capacity Constraint

An artist can only be assigned to a stage if their expected attendance does not exceed that stage's capacity.

$$
A_i \leq K_s
\qquad \forall i\in I,\ s\in S_i
$$

Instead of checking this constraint after creating all of the artist-stage combinations $x_{ist}$, this is checked before, and the model only creates $x_{ist}$ variables for artists-stage combinations where the expected attendance does not exceed the stage capacity. We chose to check this before creating the variables in an effort to make the model more efficient.  

### Audience Overlap Constraints

This identifies when two artists are scheduled to perform during the same time slot, regardless of which stages they are assigned to.

This finds whether artist $i$ performs during time slot $t$:

$$
a_{it} = \sum_{s \in S} x_{ist}
$$

These constraints connect the conflict variable $z_{ijt}$ to the artists' schedules:

$$
z_{ijt}\geq a_{it}+a_{jt}-1
\qquad \forall (i,j)\in U,\ t\in T
$$

$$
z_{ijt} \leq a_{it}
\qquad \forall (i,j)\in U,\ t \in T
$$

$$
z_{ijt} \leq a_{jt}
\qquad \forall (i,j)\in U,\ t \in T
$$

$U$ is the set of all unique pairs of artists. These constraints ensure that $z_{ijt}=1$ when both artists perform during the same time slot and $z_{ijt}=0$ otherwise. The audience overlap parameter $O_{ij}$ is then used in the objective function to determine the penalty associated with scheduling those artists simultaneously.

### Time Slot Constraint

At least one artist must perform during every time slot across the three days.

$$
\sum_{i\in I}\sum_{s\in S_i}x_{ist}\geq 1
\qquad \forall t\in T
$$

This means that the festival has at least one performance happening during every time slot, it doesn't mean that all three stages need to be occupied.

### Binary Constraints

All decision variables are binary.

$$
x_{ist} \in \{0,1\}
\qquad \forall i \in I,\ s \in S,\ t \in T
$$

$$
y_i \in \{0,1\}
\qquad \forall i \in I
$$

$$
z_{ijt} \in \{0,1\}
\qquad \forall (i,j)\in P,\ t \in T
$$