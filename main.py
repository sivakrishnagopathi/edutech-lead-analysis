import pandas as pd
from sqlalchemy import create_engine
from urllib.parse import quote_plus  # <-- Important for passwords with '@'
import matplotlib.pyplot as plt
import seaborn as sns

# --- DATABASE CONNECTION FUNCTION ---

def create_db_connection(user, password, db_name):
    """
    Creates a SQLAlchemy engine for connecting to MySQL.
    Handles special characters in the password.
    """
    try:
        # This handles the '@' in 'Sasi@2059' safely by converting it to '%40'
        safe_password = quote_plus(password) 
        
        connection_string = f"mysql+mysqlconnector://{user}:{safe_password}@localhost:3306/{db_name}"
        engine = create_engine(connection_string)
        return engine
    except Exception as e:
        print(f"Error creating MySQL connection: {e}")
        return None

# --- ETL FUNCTIONS (LOAD & PUSH) ---

def load_and_preclean_data(csv_file_path):
    """
    Loads the raw CSV, performs essential pre-cleaning, 
    and returns a DataFrame.
    """
    
    # 1. Load the data
    try:
        df = pd.read_csv(csv_file_path)
    except FileNotFoundError:
        print(f"Error: The file {csv_file_path} was not found.")
        return None

    print("Original data info:")
    df.info()

    # 2. Handle Corrupted/Irrelevant Columns
    if 'Region Code' in df.columns:
        df = df.drop(columns=['Region Code'])
    if 'Conversion Rate' in df.columns:
        df = df.drop(columns=['Conversion Rate'])
        
    # 3. Handle Bad Rows
    df = df.dropna(subset=['Lead ID', 'Lead Status'])
    
    valid_status = ['Contacted', 'Converted', 'Lost']
    df = df[df['Lead Status'].isin(valid_status)].copy()
    
    # 4. Fix Data Types
    df['Contacted Date'] = pd.to_datetime(df['Contacted Date'], errors='coerce')
    df['Follow-up Date'] = pd.to_datetime(df['Follow-up Date'], errors='coerce')
    
    # 5. Create 'Converted' column for analysis
    # This is a key step your SQL queries rely on
    df['Converted'] = df['Lead Status'].apply(lambda x: 1 if x == 'Converted' else 0)

    print("\nData after pre-cleaning:")
    df.info()
    
    return df

def push_to_mysql(df, table_name, engine):
    """
    Pushes the cleaned DataFrame to a MySQL database using the provided engine.
    """
    try:
        # Push data to MySQL
        df.to_sql(table_name, con=engine, if_exists='replace', index=False)
        
        print(f"\nSuccessfully pushed {len(df)} rows to MySQL table '{table_name}'.")
        return True
        
    except Exception as e:
        print(f"Error pushing data to MySQL: {e}")
        return False

# --- ANALYSIS & VISUALIZATION FUNCTIONS ---

def plot_conversion_by_region(engine):
    """
    Analyzes and plots Conversion Rate by Region.
    """
    print("Creating 'conversion_by_region.png'...")
    query = """
        SELECT
            Region,
            (AVG(Converted) * 100) AS Conversion_Rate_Percent
        FROM leads
        GROUP BY Region
        ORDER BY Conversion_Rate_Percent DESC;
    """
    df = pd.read_sql(query, con=engine)
    
    plt.figure(figsize=(10, 6))
    sns.barplot(data=df, x='Region', y='Conversion_Rate_Percent', palette='viridis')
    plt.title('Conversion Rate (%) by Region', fontsize=16)
    plt.ylabel('Conversion Rate (%)')
    plt.xlabel('Region')
    plt.savefig('conversion_by_region.png')

def plot_sales_performance(engine):
    """
    Analyzes and plots Sales Performance by Salesperson.
    """
    print("Creating 'sales_performance.png'...")
    query = """
        SELECT
            `Sales person`,
            SUM(Converted) AS Total_Conversions
        FROM leads
        GROUP BY `Sales person`
        ORDER BY Total_Conversions DESC;
    """
    df = pd.read_sql(query, con=engine)
    
    plt.figure(figsize=(10, 6))
    sns.barplot(data=df, x='Total_Conversions', y='Sales person', palette='plasma', orient='h')
    plt.title('Total Conversions by Salesperson', fontsize=16)
    plt.xlabel('Total Conversions')
    plt.ylabel('Salesperson')
    plt.tight_layout()
    plt.savefig('sales_performance.png')

def plot_lead_source_conversion(engine):
    """
    Analyzes and plots Conversion Rate by Lead Source.
    """
    print("Creating 'lead_source_conversion.png'...")
    query = """
        SELECT
            `Marketing Campaign` AS Lead_Source,
            (AVG(Converted) * 100) AS Conversion_Rate_Percent
        FROM leads
        GROUP BY `Marketing Campaign`
        ORDER BY Conversion_Rate_Percent DESC;
    """
    df = pd.read_sql(query, con=engine)
    
    plt.figure(figsize=(12, 7))
    sns.barplot(data=df, x='Conversion_Rate_Percent', y='Lead_Source', palette='cubehelix', orient='h')
    plt.title('Conversion Rate (%) by Lead Source', fontsize=16)
    plt.xlabel('Conversion Rate (%)')
    plt.ylabel('Lead Source (Marketing Campaign)')
    plt.tight_layout()
    plt.savefig('lead_source_conversion.png')


# --- MAIN EXECUTION ---
if __name__ == "__main__":
    
    # --- CONFIGURATION ---
    CSV_FILE = 'Mock_Data - Sheet1.csv'
    SCHEMA_NAME = 'edutech_db'
    TABLE_NAME = 'leads'
    MYSQL_USER = 'root'
    MYSQL_PASSWORD = 'Sasi@2059'  # <-- Your actual password
    
    
    # --- STEP 1: CREATE DATABASE CONNECTION ---
    print("Connecting to MySQL...")
    db_engine = create_db_connection(MYSQL_USER, MYSQL_PASSWORD, SCHEMA_NAME)
    
    if db_engine:
        print("Connection successful.")
        
        # --- STEP 2: LOAD, CLEAN, AND PUSH DATA ---
        # (You can comment out this section after it runs once)
        print(f"Loading and pre-cleaning data from {CSV_FILE}...")
        pre_cleaned_df = load_and_preclean_data(CSV_FILE)
        
        if pre_cleaned_df is not None:
            push_to_mysql(pre_cleaned_df, TABLE_NAME, db_engine)
        
        # --- STEP 3: ANALYZE AND VISUALIZE ---
        print("\nStarting analysis and visualization...")
        
        plot_conversion_by_region(db_engine)
        plot_sales_performance(db_engine)
        plot_lead_source_conversion(db_engine)
        
        print("\nAll visualizations have been saved as .png files.")

    else:
        print("Failed to connect to database. Please check credentials and server status.")
        print("Exiting script.")