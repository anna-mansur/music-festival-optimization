import csv
import gurobipy as gp
from gurobipy import GRB
from data_generation import generate_data

BUDGET = 100.0 #Budget in millions of dollars
LAMBDA = 25.0 #Weight for audience overlap penalties

def read_csv(filename):
    with open(filename, "r", newline="", encoding="utf-8-sig") as file:
        return list(csv.DictReader(file))

def main():

    artists, overlap = generate_data()
    stages = read_csv("data/stages.csv")

    times = read_csv("data/time_slots.csv")

    I = range(len(artists))
    S = range(len(stages))
    T = [int(row["Time"]) for row in times]

    stage_capacity = {
        s: float(stages[s]["Capacity"])
        for s in S
    }

    assignments = [(i,s,t) for i in I for s in S for t in T]

    pairs = list(overlap.keys())

    model = gp.Model("Music_Festival")

    x = model.addVars(assignments, vtype=GRB.BINARY, name="x")
    y = model.addVars(I, vtype=GRB.BINARY, name="y")
    z = model.addVars(pairs, T, vtype=GRB.BINARY, name="z")

    a = {}

    for i in I:
        for t in T:
            a[i, t] = gp.quicksum(x[i, s, t] for s in S)

    # Objective Function

    popularity = gp.quicksum(artists[i]["Popularity"] * x[i,s,t]
                             for (i,s,t) in assignments)
    conflicts = gp.quicksum(overlap[i,j] *z[i,j,t]
                            for (i,j) in pairs
                            for t in T)

    model.setObjective(popularity - LAMBDA*conflicts, GRB.MAXIMIZE)

    # Constraints

    # Sum of artist booking costs cannot exceed budget
    model.addConstr(gp.quicksum(artists[i]["BookingCost"] * y[i] for i in I) <= BUDGET,
                    name="Budget")
    
    # Each artist can only perform once
    for i in I:
        model.addConstr(
            gp.quicksum(x[i, s, t] for s in S for t in T) == y[i],
            name=f"ArtistAssignment_{i}")

    # Each stage must have one artist per time slot
    for s in S:
        for t in T:
            model.addConstr(
            gp.quicksum(x[i, s, t] for i in I) == 1,
            name=f"StageAvailability_{s}_{t}")

    # artists with can play on stage that holds less people that expected attendance
    for i in I:
        for s in S:
            for t in T:
                model.addConstr(
                artists[i]["ExpectedAttendance"] * x[i, s, t]
                <= stage_capacity[s],
                name=f"StageCapacity_{i}_{s}_{t}")

    # z[i,j,t] = 1 when both artists perform at time t
    for(i, j) in pairs:
        for t in T:
            model.addConstr(z[i,j,t] >= a[i,t] + a[j,t] - 1)
            model.addConstr(z[i,j,t] <= a[i,t])
            model.addConstr(z[i,j,t] <= a[j,t])

    # every time slot must have an artist performing
    for t in T:
        model.addConstr(
            gp.quicksum(x[i, s, t] for i in I for s in S) >= 1,
            name=f"EverySlot_{t}"
    )

    costs = sorted(artists[i]["BookingCost"] for i in I)

    model.optimize()
    model.Params.OutputFlag = 0

    if model.SolCount == 0:
        print("No feasible solution found.")
        return

    selected = [i for i in I if y[i].X > 0.5]

    total_cost = sum(artists[i]["BookingCost"] for i in selected)
    total_popularity = sum(artists[i]["Popularity"] for i in selected)
    total_conflicts = sum(
        overlap[i, j] * z[i, j, t].X
        for (i, j) in pairs
        for t in T
    )

    # print results
    print("Objective value:", round(model.ObjVal, 2))
    print("Artists selected:", len(selected))
    print("Total popularity:", round(total_popularity, 2))
    print("Total booking cost: $", round(total_cost, 2), "million")
    print("Budget: $", BUDGET, "million")
    print("Weighted audience overlap:", round(total_conflicts, 2))

    # print schedule
    print("\nFESTIVAL SCHEDULE")

    for t in T:
        time = times[t - 1]

        print("\n" + time["Day"] + " | " + time["Start"] + " - " + time["End"])

        for s in S:
            for i in I:
                if x[i, s, t].X > 0.5:
                    print("  " + stages[s]["Stage"] + ": " + artists[i]["Artist"])

main()
