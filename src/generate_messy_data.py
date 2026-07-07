import os
import pandas as pd
import numpy as np

def generate_messy_dataset(output_path):
    np.random.seed(42)
    n_rows = 500
    
    # Generate columns
    ids = np.random.randint(1000, 9999, size=n_rows)
    # Add duplicate IDs
    ids[10:20] = ids[0:10]
    
    # Year of Birth
    year_birth = np.random.randint(1950, 2002, size=n_rows).astype(object)
    # Add extreme outliers and anomalies
    year_birth[5] = 1893
    year_birth[12] = 1900
    year_birth[25] = "nineteen-eighty"
    year_birth[40:45] = np.nan
    
    # Education
    education_choices = ["Graduation", "PhD", "Master", "2n Cycle", "Basic", "GRADUATION", "phd", "master", "Basic "]
    education = np.random.choice(education_choices, size=n_rows)
    education[30:33] = np.nan
    
    # Marital Status
    marital_choices = ["Single", "Married", "Together", "Divorced", "Widow", "single", "married", "YOLO", "Absurd", "Alone"]
    marital_status = np.random.choice(marital_choices, size=n_rows)
    marital_status[60:63] = np.nan
    
    # Income
    income = np.random.normal(55000, 15000, size=n_rows)
    income_str = []
    for idx, inc in enumerate(income):
        if idx % 15 == 0:
            income_str.append(f"${inc:,.2f}")  # formatted string
        elif idx == 50:
            income_str.append(-5000)  # negative
        elif idx == 100:
            income_str.append(600000)  # extreme outlier
        elif idx % 20 == 0:
            income_str.append(np.nan)  # missing
        else:
            income_str.append(round(inc, 1))
            
    # Kidhome & Teenhome
    kidhome = np.random.choice([0, 1, 2, "0", "1", "2", "none", np.nan], size=n_rows)
    teenhome = np.random.choice([0, 1, 2, np.nan], size=n_rows)
    
    # Dt_Customer (messy dates)
    dt_formats = [
        "2012-08-30",
        "30-08-2012",
        "08/30/2012",
        "2012/08/30",
        "invalid-date-string",
        np.nan
    ]
    dt_customer = []
    for i in range(n_rows):
        if i % 25 == 0:
            dt_customer.append(dt_formats[4])
        elif i % 30 == 0:
            dt_customer.append(dt_formats[5])
        else:
            dt_customer.append(np.random.choice(dt_formats[:4]))
            
    # Recency
    recency = np.random.randint(-10, 100, size=n_rows) # some negative
    
    # MntWines & MntFruits & MntMeatProducts
    mnt_wines = np.random.randint(-20, 1000, size=n_rows) # some negative
    mnt_fruits = np.random.randint(0, 200, size=n_rows).astype(float)
    mnt_meat = np.random.randint(0, 1500, size=n_rows).astype(float)
    # Add outliers/nulls
    mnt_fruits[15:18] = -50
    mnt_meat[75:80] = np.nan
    
    # Complain & Response
    complain = np.random.choice([0, 1, np.nan], p=[0.95, 0.03, 0.02], size=n_rows)
    response = np.random.choice([0, 1], p=[0.85, 0.15], size=n_rows)
    
    # Construct DataFrame
    df = pd.DataFrame({
        "ID": ids,
        "Year_Birth": year_birth,
        "Education": education,
        "Marital_Status": marital_status,
        "Income": income_str,
        "Kidhome": kidhome,
        "Teenhome": teenhome,
        "Dt_Customer": dt_customer,
        "Recency": recency,
        "MntWines": mnt_wines,
        "MntFruits": mnt_fruits,
        "MntMeatProducts": mnt_meat,
        "Complain": complain,
        "Response": response
    })
    
    # Save directory creation
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False)
    print(f"Generated messy dataset at: {output_path}")

if __name__ == "__main__":
    generate_messy_dataset("data/raw/customer_data_messy.csv")
