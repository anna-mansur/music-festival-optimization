import csv
import math
import random

def generate_data():
    random.seed(3230)

    with open("data/artists.csv", newline="", encoding="utf-8-sig") as file:
        artists = list(csv.DictReader(file))

    with open("data/genre_overlap.csv", newline="", encoding="utf-8-sig") as file:
            genre_rows = list(csv.DictReader(file))

    # gets the highest and lowest monthly listener counts
    listeners = [int(row["MonthlyListeners"].strip()) for row in artists]
    min_listeners = min(listeners)
    max_listeners = max(listeners)

    similarity = {}

    for row in genre_rows:
        genre1 = row["Genre1"]
        genre2 = row["Genre2"]
        value = float(row["OverlapVal"])

        similarity[genre1, genre2] = value
        similarity[genre2, genre1] = value


    for i in range(len(artists)):

        L = int(artists[i]["MonthlyListeners"])

        popularity = 100 * (
            (math.log(1 + L) - math.log(1 + min_listeners))
            /
            (math.log(1 + max_listeners) - math.log(1 + min_listeners))
        )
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

        artists[i]["BookingCost"] = booking_cost
        artists[i]["ExpectedAttendance"] = 2000 + 180 * popularity

    # audience overlap for every pair of artists
    overlap = {}

    for i in range(len(artists)):
        for j in range(i + 1, len(artists)):

            genre1 = artists[i]["Genre"]
            genre2 = artists[j]["Genre"]

            if (genre1, genre2) not in similarity:
                raise ValueError(
                    "Missing similarity value for "
                    + genre1 + " and " + genre2
                )

            overlap[i, j] = similarity[genre1, genre2]

    return artists, overlap



