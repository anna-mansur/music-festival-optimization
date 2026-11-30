import csv
import gurobipy as gp
from gurobipy import GRB
from data_generation import generate_data
from model_validation import validate_model

BUDGET = 50.0 #Budget in millions of dollars
LAMBDA = 20.0 #Weight for audience overlap penalties
OVERLAP = 0.60 #maximum genre overlap without penalties

def read_csv(filename):
    with open(filename, "r", newline="", encoding="utf-8-sig") as file:
        return list(csv.DictReader(file))

def main():

    # generates data and reads csv files
    # artists is a list containing artist information along with popularity score, booking cost, and expected attendance
    # overlap is a dictionary of the audience overlap scores of every artist pair
    artists, overlap = generate_data()
    stages = read_csv("data/stages.csv")
    times = read_csv("data/time_slots.csv")

    # defines the indices for the different sets used throughout
    I = range(len(artists))
    S = range(len(stages))
    T = range(len(times))

    # creates a dictionary of the capacity for each stage
    stage_capacity = {
        s: float(stages[s]["Capacity"])
        for s in S
    }

    # determines which stages each artist can perform on based on expected attendance
    valid_stages = {
        i: [
            s for s in S
            if artists[i]["ExpectedAttendance"] <= stage_capacity[s]
        ]
        for i in I
    }

    # check to see if any artists have an expected attendance too large for any stage
    for i in I:
        if len(valid_stages[i]) == 0:
            print(artists[i]["Artist"], "cannot fit on any stage.")

    # creates a list of every artist, time, and stage combination that is valid
    assignments = [(i,s,t) for i in I for s in valid_stages[i] for t in T]

    # identifies which pairs of artists have an audience overlap value that is significant
    pairs = []

    for i in I:
        for j in I:
            if i < j:
                if overlap[i, j] >= OVERLAP:
                    pairs.append((i, j))


    model = gp.Model("Music_Festival")

    x = model.addVars(assignments, vtype=GRB.BINARY, name="x")
    y = model.addVars(I, vtype=GRB.BINARY, name="y")
    z = model.addVars(pairs, T, vtype=GRB.BINARY, name="z")


    # Objective Function

    # sum of popularity scores of selected artists
    total_popularity = gp.quicksum(
        artists[i]["Popularity"] * y[i]
        for i in I
    )

    # audience overlap penalty across the entire festival
    total_overlap = gp.quicksum(
        overlap[i, j] * z[i, j, t]
        for i, j in pairs
        for t in T
    )

    model.setObjective(total_popularity - LAMBDA * total_overlap,GRB.MAXIMIZE)

    # Constraints

    # Sum of artist booking costs cannot exceed budget
    model.addConstr(gp.quicksum(artists[i]["BookingCost"] * y[i] for i in I) <= BUDGET)
    
    # Each artist can only perform once
    for i in I:
        model.addConstr(
            gp.quicksum(x[i, s, t] for s in valid_stages[i] for t in T) == y[i])

    # Each stage can only have one artist per time slot
    for s in S:
        for t in T:
            model.addConstr(
                gp.quicksum(x[i, s, t] for i in I if s in valid_stages[i]) <= 1)

    # identifies if two artists performing at the same time
    for i, j in pairs:
        for t in T:

            ai = gp.quicksum(x[i, s, t] for s in valid_stages[i])
            aj = gp.quicksum(x[j, s, t] for s in valid_stages[j])

            # z_{ijt} only equals 1 if artists perform at the same time
            model.addConstr(z[i, j, t] >= ai + aj - 1)
            model.addConstr(z[i, j, t] <= ai)
            model.addConstr(z[i, j, t] <= aj)

    # Require every time slot (not stage) to have at least one artist
    for t in T:
        model.addConstr(
            gp.quicksum(
                x[i, s, t]
                for i in I
                    for s in valid_stages[i]
            ) >= 1,
        )

    model.Params.OutputFlag = 1
    model.Params.TimeLimit = 180
    model.Params.MIPGap = 0.02
    model.optimize()

    # checks if a solution exists
    if model.SolCount == 0:
        print("No feasible solution found.")
        return

    # Solver performance and solution quality
    print("\nSOLVER PERFORMANCE")
    print("Solver status:", model.Status)
    print("Runtime:", round(model.Runtime, 3), "seconds")
    print("Number of variables:", model.NumVars)
    print("Number of constraints:", model.NumConstrs)
    print("Best objective bound:", round(model.ObjBound, 2))
    print("Optimality gap:", round(model.MIPGap * 100, 4), "%")

    # Independently validates the generated solution
    validate_model(
        model, x, y, z, artists, stages, times,
        overlap, BUDGET, LAMBDA, OVERLAP
    )

    # identifies the selected artists
    selected = [i for i in I if y[i].X > 0.5]

    # calculates values like total booking cost and total popularity and conflict scores
    total_cost = sum(artists[i]["BookingCost"] for i in selected)
    total_popularity = sum(artists[i]["Popularity"] for i in selected)
    total_conflicts = sum(
        overlap[i, j] * z[i, j, t].X
        for (i, j) in pairs
        for t in T
    )

    # print results
    print("\nObjective value:", round(model.ObjVal, 2))
    print("Artists selected:", len(selected))
    print("Total popularity:", round(total_popularity, 2))
    print("Total booking cost: $", round(total_cost, 2), "million")
    print("Budget: $", BUDGET, "million")
    print("Weighted audience overlap:", round(total_conflicts, 2))
    print("Overlap penalty:", round(LAMBDA * total_conflicts, 2))

    # print schedule
    print("\nFESTIVAL SCHEDULE")

    for t in T:
        time = times[t]

        print("\n" + time["Day"] + " | " + time["Start"] + " - " + time["End"])

        for s in S:
            for i in I:
                if (i, s, t) in x and x[i, s, t].X > 0.5:
                    print("  " + stages[s]["Stage"] + ": " + artists[i]["Artist"])

main()
