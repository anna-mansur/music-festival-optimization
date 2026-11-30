import csv
import math

def generate_data():

    with open("data/artists.csv", newline="", encoding="utf-8-sig") as file:
        artists = list(csv.DictReader(file))

    with open("data/genre_overlap.csv", newline="", encoding="utf-8-sig") as file:
            genre_rows = list(csv.DictReader(file))

    # gets the highest and lowest monthly listener counts for popularity score calculation
    listeners = [int(row["MonthlyListeners"].strip()) for row in artists]
    min_listeners = min(listeners)
    max_listeners = max(listeners)

    # creates dictionary of overlap scores for each genre
    similarity = {}

    for row in genre_rows:
        genre1 = row["Genre1"]
        genre2 = row["Genre2"]
        value = float(row["OverlapVal"])

        # stores both for easy look up since pop & rap is the same as rap & pop
        similarity[genre1, genre2] = value
        similarity[genre2, genre1] = value


    # calculates the popularity score, booking cost, and expected attendance for each artist
    for i in range(len(artists)):

        L = int(artists[i]["MonthlyListeners"])

        popularity = 100 * (
            (math.log(1 + L) - math.log(1 + min_listeners))
            /
            (math.log(1 + max_listeners) - math.log(1 + min_listeners))
        )
        # stores new values in artists dictionary
        artists[i]["MonthlyListeners"] = L
        artists[i]["Popularity"] = popularity

        # Booking costs are simulated based on artist popularity score
        if popularity < 25:
            booking_cost = 0.5
        elif popularity < 50:
            booking_cost = 1.0
        elif popularity < 75:
            booking_cost = 2.0
        else:
            booking_cost = 4.0

        # stores booking cost and expected attendance in artists dictionary as well
        artists[i]["BookingCost"] = booking_cost
        artists[i]["ExpectedAttendance"] = 2000 + 180 * popularity

    # audience overlap for every pair of artists
    overlap = {}

    # makes sure same pair isn't calculated twice
    for i in range(len(artists)):
        for j in range(i + 1, len(artists)):

            genre1 = artists[i]["Genre"]
            genre2 = artists[j]["Genre"]

            # checks if genres have a value in the matrix
            if (genre1, genre2) not in similarity:
                raise ValueError(
                    "Missing similarity value for "
                    + genre1 + " and " + genre2
                )

            # stores overlap scores for pairs of artists
            overlap[i, j] = similarity[genre1, genre2]

    return artists, overlap



