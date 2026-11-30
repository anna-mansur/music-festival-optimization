def validate_model(model, x, y, z, artists, stages, times, overlap, budget, lambda_value, threshold):

    tolerance = 1e-6
    checks = {}

    schedule = []

    for i, s, t in x.keys():
        if x[i, s, t].X > 0.5:
            schedule.append((i, s, t))

    selected = []

    for i in range(len(artists)):
        if y[i].X > 0.5:
            selected.append(i)

    # 1. Budget Constraint
    total_cost = 0

    for i in selected:
        total_cost += artists[i]["BookingCost"]

    checks["Budget constraint"] = (
        total_cost <= budget + tolerance
    )

    # 2. Artist Assignment Constraint
    assignment_valid = True

    for i in range(len(artists)):

        performance_count = 0

        for artist, stage, time in schedule:
            if artist == i:
                performance_count += 1

        if performance_count != round(y[i].X):
            assignment_valid = False

    checks["Artist assignment constraint"] = assignment_valid

    # 3. Stage Availability Constraint
    stage_valid = True
    occupied_slots = set()

    for i, s, t in schedule:

        if (s, t) in occupied_slots:
            stage_valid = False

        occupied_slots.add((s, t))

    checks["Stage availability constraint"] = stage_valid

    # 4. Stage Capacity Constraint
    capacity_valid = True

    for i, s, t in schedule:

        attendance = artists[i]["ExpectedAttendance"]
        capacity = float(stages[s]["Capacity"])

        if attendance > capacity + tolerance:
            capacity_valid = False

    checks["Stage capacity constraint"] = capacity_valid

    # 5. Time Slot Coverage Constraint
    coverage_valid = True

    for t in range(len(times)):

        performance_count = 0

        for artist, stage, time in schedule:
            if time == t:
                performance_count += 1

        if performance_count == 0:
            coverage_valid = False

    checks["Time slot coverage constraint"] = coverage_valid

    # 6. Audience Overlap Constraints
    overlap_valid = True
    calculated_overlap = 0
    performing = set()

    # Stores artist-time combinations
    for i, s, t in schedule:
        performing.add((i, t))

    # Checks artist pairs against the overlap threshold
    for (i, j), score in overlap.items():

        for t in range(len(times)):

            if score >= threshold:

                expected_conflict = 0

                if (i, t) in performing and (j, t) in performing:
                    expected_conflict = 1
                    calculated_overlap += score

                if (i, j, t) not in z:
                    overlap_valid = False
                    continue

                if abs(z[i, j, t].X - expected_conflict) > tolerance:
                    overlap_valid = False

            elif (i, j, t) in z:
                overlap_valid = False

    checks["Audience overlap constraints"] = overlap_valid

    # 7. Objective Function
    total_popularity = 0

    for i in selected:
        total_popularity += artists[i]["Popularity"]

    calculated_objective = (
        total_popularity - lambda_value * calculated_overlap
    )

    checks["Objective function"] = (
        abs(calculated_objective - model.ObjVal) <= tolerance
    )

    # 8. Binary Decision Variables
    binary_valid = True

    for variables in [x, y, z]:

        for variable in variables.values():

            value = variable.X

            if min(abs(value), abs(value - 1)) > tolerance:
                binary_valid = False

    checks["Binary decision variables"] = binary_valid

    # Prints validation results
    print("\nMODEL VALIDATION")

    for name, passed in checks.items():

        if passed:
            print(name + ": PASS")
        else:
            print(name + ": FAIL")

    # Prints independently calculated results
    print("\nVALIDATED RESULTS")
    print("Artists selected:", len(selected))
    print("Total booking cost: $", round(total_cost, 2), "million")
    print("Total popularity:", round(total_popularity, 2))
    print("Weighted audience overlap:", round(calculated_overlap, 2))
    print("Calculated objective:", round(calculated_objective, 2))
    print("Gurobi objective:", round(model.ObjVal, 2))

    # Determines if all validation checks passed
    if all(checks.values()):
        print("\nAll model validation checks passed.")
    else:
        print("\nModel validation failed.")

    return all(checks.values())
