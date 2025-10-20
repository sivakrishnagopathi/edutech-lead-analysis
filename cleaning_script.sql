/* =========================================
MASTER CLEANING SCRIPT
=========================================
This script creates a new, clean table called 'leads_clean'
from the raw 'Mock_Data_Sheet1' table.
*/

CREATE TABLE leads_clean AS
SELECT
    "Lead ID",
    "Lead Status",
    "Contacted Date",
    "Follow-up Date",
    Region,  -- Keeping this, dropping 'Region Code'
    "Sales person",
    "Lead Qualification",
    
    -- Fix anomaly: 'Student' was found in 'Course Type'
    CASE 
        WHEN "Course Type" = 'Student' THEN 'Unknown'
        ELSE "Course Type"
    END AS Course_Type,
    
    "Follow-up Status",
    "Marketing Campaign" AS Lead_Source, -- Renaming for clarity
    "Lead Score",
    
    -- Fix missing values: Fill NULLs in 'Student Type'
    CASE 
        WHEN "Student Type" IS NULL THEN 'Unknown'
        ELSE "Student Type"
    END AS Student_Type,
    
    -- Create a new, ACCURATE conversion column (1 for Converted, 0 for not)
    CASE 
        WHEN "Lead Status" = 'Converted' THEN 1
        ELSE 0
    END AS Converted
    
FROM 
    "Mock_Data_Sheet1"
WHERE
    -- Filter out bad rows
    "Lead ID" IS NOT NULL
    AND "Lead Status" IN ('Contacted', 'Converted', 'Lost');
    