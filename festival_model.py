import csv
import gurobipy as gp
from gurobipy import GRB
from data_generation import generate_data

BUDGET = 50.0 #Budget in millions of dollars
LAMBDA = 20.0 #Weight for audience overlap penalties
OVERLAP = 0.60 #maximum genre overlap without penalties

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

    valid_stages = {
        i: [
            s for s in S
            if artists[i]["ExpectedAttendance"] <= stage_capacity[s]
        ]
        for i in I
    }

    for i in I:
        if len(valid_stages[i]) == 0:
            print(artists[i]["Artist"], "cannot fit on any stage.")

    assignments = [(i,s,t) for i in I for s in valid_stages[i] for t in T]

    pairs = []

    for i in I:
        for j in I:
            if i < j:
                if overlap[i, j] >= OVERLAP:
                    pairs.append((i, j))

    model = gp.Model("Music_Festival")

    
    x = model.addVars(assignments, vtype=GRB.BINARY, name="x")
    y = model.addVars(I, vtype=GRB.BINARY, name="y")
    z = model.addVars(pairs, T, vtype=GRB.CONTINUOUS, lb=0.0, ub=1.0, name="z")


    # Objective Function

    total_popularity = gp.quicksum(
        artists[i]["Popularity"] * y[i]
        for i in I
    )

    total_overlap = gp.quicksum(
        overlap[i, j] * z[i, j, t]
        for i, j in pairs
        for t in T
    )

    model.setObjective(total_popularity - LAMBDA * total_overlap,GRB.MAXIMIZE)

    # Constraints

    # Sum of artist booking costs cannot exceed budget
    model.addConstr(gp.quicksum(artists[i]["BookingCost"] * y[i] for i in I) <= BUDGET,
                    name="Budget")
    
    # Each artist can only perform once
    for i in I:
        model.addConstr(
            gp.quicksum(x[i, s, t] for s in valid_stages[i] for t in T) == y[i],
            name=f"ArtistAssignment_{i}")

    # Each stage can only have one artist per time slot
    for s in S:
        for t in T:
            model.addConstr(
            gp.quicksum(x[i, s, t] for i in I if s in valid_stages[i]) <= 1,
            name=f"StageAvailability_{s}_{t}")

    # # artists can play on stage that holds less people that expected attendance
    # for i in I:
    #     for s in S:
    #         for t in T:
    #             model.addConstr(
    #             artists[i]["ExpectedAttendance"] * x[i, s, t]
    #             <= stage_capacity[s],
    #             name=f"StageCapacity_{i}_{s}_{t}")

    for i, j in pairs:
        for t in T:

            qi = gp.quicksum(x[i, s, t] for s in valid_stages[i])
            qj = gp.quicksum(x[j, s, t] for s in valid_stages[j])

            model.addConstr(z[i, j, t] >= qi + qj - 1)
            model.addConstr(z[i, j, t] <= qi)
            model.addConstr(z[i, j, t] <= qj)

    # Require at least one artist in every time slot
    for t in T:
        model.addConstr(
            gp.quicksum(
                x[i, s, t]
                for i in I
                for s in valid_stages[i]
            ) >= 1,
        name=f"EverySlot_{t}"
    )


    model.Params.OutputFlag = 1
    model.Params.TimeLimit = 100
    model.Params.MIPGap = 0.03
    model.optimize()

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
    print("Overlap penalty:", round(LAMBDA * total_conflicts, 2))

    # print schedule
    print("\nFESTIVAL SCHEDULE")

    for t in T:
        time = times[t - 1]

        print("\n" + time["Day"] + " | " + time["Start"] + " - " + time["End"])

        for s in S:
            for i in I:
                if (i, s, t) in x and x[i, s, t].X > 0.5:
                    print("  " + stages[s]["Stage"] + ": " + artists[i]["Artist"])

main()
