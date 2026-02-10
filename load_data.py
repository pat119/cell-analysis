import pandas as pd
import matplotlib.pyplot as plt

# Part 1: Data Management
# We use the pandas library to load the cell database and model it as a DataFrame
db_path = "cell-count.csv"
cell_db = pd.read_csv(db_path)

# Part 2: Initial Analysis - Data Overview
# Collect the sample ids, total counts, population counts, cell counts,
# and relative frequencies for each sample population, and create a 
# summary table
sample_col, total_count_col, population_col, count_col, percentage_col = [], [], [], [], []
samples_col = cell_db["sample"]
cell_type = ["b_cell", "cd8_t_cell", "cd4_t_cell", "nk_cell", "monocyte"]

for i, row in cell_db.iterrows():
    total_count = row.loc[cell_type].sum()   
    for c_type in cell_type:
        sample_col.append(row.loc["sample"])    # sample id of each population
        total_count_col.append(total_count)     # total cell count of each population's sample
        population_col.append(c_type)           # name of immune cell population
        count_col.append(row.loc[c_type])       # cell count
        percentage_col.append(float(row.loc[c_type]) / total_count)     # relative frequency
cols = list(zip(sample_col, total_count_col, population_col, count_col, percentage_col))
col_names = ["sample", "total_count", "population", "count", "percentage"]
cell_summary_db = pd.DataFrame(cols, columns = col_names)

# Part 3: Statistical Analysis
# The box plots show that there is no significant difference between responders
# and non-responders in relative population frequency for cell types
melanoma_yes = cell_db.query('sample_type == "PBMC" and condition == "melanoma" and response == "yes"').copy()
melanoma_no = cell_db.query('sample_type == "PBMC" and condition == "melanoma" and response == "no"').copy()
# Use the summary to obtain population relative frequency data
melanoma_yes_summary = cell_summary_db[cell_summary_db["sample"].isin(list(melanoma_yes["sample"]))]
melanoma_no_summary = cell_summary_db[cell_summary_db["sample"].isin(list(melanoma_no["sample"]))]

for c_type in cell_type:
    mel_yes_pop = list(melanoma_yes_summary.query(f'population == "{c_type}"')["percentage"])
    mel_no_pop = list(melanoma_no_summary.query(f'population == "{c_type}"')["percentage"])

    fig, ax = plt.subplots(figsize=(10, 7))
    plt.title(f"{c_type} population relative frequencies of melanoma patients receiving miraclib based on response")
    plt.boxplot([mel_yes_pop, mel_no_pop])
    ax.set_xticklabels(["Response", "No response"])
    ax.set_ylabel("Relative frequency of population")
    plt.savefig(f"figure_{c_type}.png")


# Part 4: Data Subset Analysis
# Fulfills the below requirements
# Identify all melanoma PBMC samples at baseline (time_from_treatment_start is 0) 
# from patients who have been treated with miraclib. 
# Among these samples, extend the query to determine:
# 1. How many samples from each project
# 2. How many subjects were responders/non-responders 
# 3. How many subjects were males/females
# Also calculates the answer to "Considering Melanoma males, 
# what is the average number of B cells for responders at time=0?"
subset = cell_db.query('sample_type == "PBMC" and condition == "melanoma" and time_from_treatment_start == 0').copy()
projects = set(subset["project"])
for proj in projects:
    proj_query = subset.query(f'project == "{proj}"').copy()
    print(len(proj_query), f"samples from {proj}")

subset_response_yes = subset.query('response == "yes"').copy()
subset_response_no = subset.query('response == "no"').copy()
print(len(subset_response_yes), "responders")
print(len(subset_response_no), "non-responders")

subset_response_male = subset.query('sex == "M"').copy()
subset_response_female = subset.query('sex == "F"').copy()
print(len(subset_response_yes), "male subjects")
print(len(subset_response_no), "female subjects")

average_b_cells = list(subset_response_yes.query('sex == "M"').copy()["b_cell"])
print("Average number of B cells for responders at time=0:", sum(average_b_cells) / len(average_b_cells))