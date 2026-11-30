
import matplotlib.pyplot as plt
import os

# Creates a folder to save the figures
os.makedirs("figures", exist_ok=True)

budgets = [25, 50, 75, 100]
lambdas = [0, 10, 20, 50]

# Data from the post-optimality analysis tables
objective_values = {
    0: [905.36, 1590.52, 2147.10, 2191.90],
    10: [889.31, 1569.58, 2089.64, 2127.39],
    20: [889.31, 1565.84, 2042.89, 2076.04],
    50: [889.31, 1565.84, 1957.66, 1964.83]
}

audience_overlap = {
    25: [3, 0, 0, 0],
    50: [8.6, 0.7, 0, 0],
    75: [13.85, 5, 4.7, 1.3],
    100: [12.6, 5.4, 5, 2]
}

# Total popularity at a budget of $75 million
popularity_75 = [2147.10, 2139.64, 2136.89, 2022.66]


# Figure 1

plt.figure(figsize=(8, 5))

for lam in lambdas:
    plt.plot(budgets, objective_values[lam],
             marker="o", label=f"Lambda = {lam}")

plt.title("Impact of Budget on Objective Value")
plt.xlabel("Budget ($ Millions)")
plt.ylabel("Objective Value")
plt.xticks(budgets)
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig("figures/budget_objective.png", dpi=300)
plt.close()


# Figure 2

plt.figure(figsize=(8, 5))

for budget in budgets:
    plt.plot(lambdas, audience_overlap[budget],
             marker="o", label=f"Budget = ${budget}M")

plt.title("Impact of Lambda on Audience Overlap")
plt.xlabel("Lambda")
plt.ylabel("Weighted Audience Overlap")
plt.xticks(lambdas)
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig("figures/lambda_overlap.png", dpi=300)
plt.close()


# Figure 3

plt.figure(figsize=(8, 5))

for i in range(len(lambdas)):
    plt.scatter(audience_overlap[75][i], popularity_75[i], s=80, label=f"Lambda = {lambdas[i]}")

plt.title("Popularity and Audience Overlap Trade-off ($75M Budget)")
plt.xlabel("Weighted Audience Overlap")
plt.ylabel("Total Artist Popularity")
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig("figures/popularity_overlap.png", dpi=300)
plt.close()
