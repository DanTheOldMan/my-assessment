"""
The database loan.db consists of 5 tables:
   1. customers - table containing customer data
   2. loans - table containing loan data pertaining to customers
   3. credit - table containing credit and creditscore data pertaining to customers
   4. repayments - table containing loan repayment data pertaining to customers
   5. months - table containing month name and month ID data

You are required to make use of your knowledge in SQL to query the database object (saved as loan.db) and return the requested information.
Simply fill in the vacant space wrapped in triple quotes per question (each function represents a question)

NOTE:
The database will be reset when grading each section. Any changes made to the database in the previous `SQL` section can be ignored.
Each question in this section is isolated unless it is stated that questions are linked.
Remember to clean your data

"""


def question_1():
    """
    Make use of a JOIN to find the `AverageIncome` per `CustomerClass`
    """

    qry = """
            SELECT DISTINCT cr.CustomerClass, AVG(cu.Income) as AverageIncome 
            FROM customers cu
            INNER JOIN credit cr 
            ON cu.CustomerID = cr.CustomerID 
            WHERE Income IS NOT NULL
            GROUP BY cr.CustomerClass
            ORDER BY cr.CustomerClass;
    """

    # We are trying to identify average income PER customerclass
    # This makes the credit table our main table because we are trying to summarise according to the customer class
    # Therefore, it should be our main table, or be the table of the main query

    # The sub query filters out duplicate customers prior to joining, to make sure the averages are not skewed by duplicate enntries
    # Assumes arbitriarily that duplicate records are identical, and just takes the first one.
    # The outer where is to make sure that customers without income, and technically therefore cannot afford loans, are also excluded.
    qry = """
            SELECT DISTINCT cr.CustomerClass, AVG(cu.Income) as AverageIncome
            FROM credit cr
            INNER JOIN (
                SELECT *
                FROM (
                    SELECT *, ROW_NUMBER() OVER (PARTITION BY CustomerID ORDER BY CustomerID) AS rn
                    FROM customers
                )
                WHERE rn = 1
            ) cu
            ON cu.CustomerID = cr.CustomerID
            WHERE cu.Income IS NOT NULL
            GROUP BY cr.CustomerClass
            ORDER BY cr.CustomerClass;
    """
    return qry


def question_2():
    """
    Make use of a JOIN to return a breakdown of the number of 'RejectedApplications' per 'Province'.
    Ensure consistent use of either the abbreviated or full version of each province, matching the format found in the customer table.
    """

    # This query just returns the table with the region in a standardized format so that the join is easier
    # The Case statement is done for each province in South Africa
    stdCustomers = """
            SELECT *,
            CASE
                WHEN LOWER(TRIM(Region)) IN ('easterncape', 'ec') THEN 'EC'
                WHEN LOWER(TRIM(Region)) IN ('freestate', 'fs') THEN 'FS'
                WHEN LOWER(TRIM(Region)) IN ('gauteng', 'gt') THEN 'GT'
                WHEN LOWER(TRIM(Region)) IN ('kwazulu-natal', 'kzn') THEN 'KZN'
                WHEN LOWER(TRIM(Region)) IN ('limpopo', 'lp') THEN 'LP'
                WHEN LOWER(TRIM(Region)) IN ('mpumalanga', 'mp') THEN 'MP'
                WHEN LOWER(TRIM(Region)) IN ('northerncape', 'nc') THEN 'NC'
                WHEN LOWER(TRIM(Region)) IN ('northwest', 'nw') THEN 'NW'
                WHEN LOWER(TRIM(Region)) IN ('westerncape', 'wc') THEN 'WC'
                ELSE Region
            END AS StandardizedRegion
            FROM customers
    """
    # Use the standardized Table to aggregate the approval data according to province for the rejected applications
    qry = """
        SELECT 
            cu.StandardizedRegion AS Province, 
            COUNT(*) FILTER(WHERE l.ApprovalStatus = 'Rejected') AS RejectedApplications
        FROM ( """ + stdCustomers + """) cu
        INNER JOIN loans l
        ON l.CustomerID = cu.CustomerID
        GROUP BY PROVINCE;
    """

    return qry


# NBNBNBNBNBNNBNB NEED TO FIX, ERROR ON THE DUPLICATES for the primary key;
def question_3():
    """
    Making use of the `INSERT` function, create a new table called `financing` which will include the following columns:
    `CustomerID`,`Income`,`LoanAmount`,`LoanTerm`,`InterestRate`,`ApprovalStatus` and `CreditScore`

    Do not return the new table, just create it.
    """
    # columnname, datatype, constraint

    # The Primary key is giving errors. Likely due to unclean data, or duplicate records or the type of relationship between the different tables 
    qry1 = """
        CREATE TABLE financing(
        CustomerID int PRIMARY KEY,
        Income INT,
        LoanAmount INT,
        LoanTerm INT,
        InterestRate FLOAT,
        ApprovalStatus TEXT,
        CreditScore INT
        ); """

    # This is to remove all duplicates from the table. Assumes that the rows are identical, and just takes the first one to make the rows unique
    cleanCustomers = """ SELECT *
                    FROM (
                        SELECT *, ROW_NUMBER() OVER (PARTITION BY CustomerID ORDER BY CustomerID) AS rn
                        FROM customers
                    )
                    WHERE rn = 1"""
    
    cleanCredit = """ SELECT *
                    FROM (
                        SELECT *, ROW_NUMBER() OVER (PARTITION BY CustomerID ORDER BY CustomerID) AS rn
                        FROM credit
                    )
                    WHERE rn = 1"""
    cleanLoans = """ SELECT *
                    FROM (
                        SELECT *, ROW_NUMBER() OVER (PARTITION BY CustomerID ORDER BY CustomerID) AS rn
                        FROM loans
                    )
                    WHERE rn = 1"""
    
    qry2 = """
            INSERT INTO financing(CustomerID, Income, LoanAmount, LoanTerm, InterestRate, ApprovalStatus, CreditScore)
            SELECT 
            cu.CustomerID, 
            cu.Income,
            l.LoanAmount,
            l.LoanTerm,
            l.InterestRate,
            l.ApprovalStatus,
            cr.CreditScore
            FROM (""" + cleanCustomers + """) cu
            INNER JOIN (""" + cleanLoans + """) l
            ON cu.CustomerID = l.CustomerID
            INNER JOIN (""" + cleanCredit + """) cr
            on cu.CustomerID = cr.CustomerID;
        """
    qry = qry1 + qry2
    
    validateQry = """
        SELECT * 
        FROM financing
        ORDER BY CustomerID ASC;
    """
    return qry


# Question 4 and 5 are linked


def question_4():
    """
    Using a `CROSS JOIN` and the `months` table, create a new table called `timeline` that sumarises Repayments per customer per month.
    Columns should be: `CustomerID`, `MonthName`, `NumberOfRepayments`, `AmountTotal`.
    Repayments should only occur between 6am and 6pm London Time.
    Null values to be filled with 0.

    Hint: there should be 12x CustomerID = 1.
    """

    qry = """
            CREATE TABLE timeline AS

            SELECT 
                cu.CustomerID, 
                m.MonthName, 
                COUNT(r.Amount) AS NumberOfRepayments, 
                COALESCE(SUM(r.Amount)::FLOAT, 0.0) AS AmountTotal 
            
            FROM customers cu
            CROSS JOIN months m
            LEFT JOIN repayments r
                ON cu.CustomerID = r.CustomerID
                AND (EXTRACT(MONTH FROM r.RepaymentDate) = m.MonthID)
                AND ((r.RepaymentDate AT TIME ZONE r.TimeZone AT TIME ZONE 'GMT')::TIME BETWEEN '06:00:00' AND '18:00:00')
            GROUP BY cu.CustomerID, m.MonthName;
            
    """
    qryCheck = """
        SELECT * 
        FROM timeline
        ORDER BY CustomerID;
    """
    return qry


def question_5():
    """
    Make use of conditional aggregation to pivot the `timeline` table such that the columns are as follows:
    `CustomerID`, `JanuaryRepayments`, `JanuaryTotal`,...,`DecemberRepayments`, `DecemberTotal`,...etc
    MonthRepayments columns (e.g JanuaryRepayments) should be integers

    Hint: there should be 1x CustomerID = 1
    """
    # For each Month the data is aggregated accordingly as number of repayments, and then the repayments
    qry = """
        SELECT CustomerID,
            SUM(CASE WHEN MonthName LIKE 'Jan%' THEN NumberOfRepayments ELSE 0 END)::INT as JanuaryRepayments,
            SUM(CASE WHEN MonthName LIKE 'Jan%' THEN AmountTotal ELSE 0 END)::INT as JanuaryTotal,

            SUM(CASE WHEN MonthName LIKE 'Feb%' THEN NumberOfRepayments ELSE 0 END)::INT as FebruaryRepayments ,
            SUM(CASE WHEN MonthName LIKE 'Feb%' THEN AmountTotal ELSE 0 END)::INT as FebruaryTotal,

            SUM(CASE WHEN MonthName LIKE 'Mar%' THEN NumberOfRepayments ELSE 0 END)::INT as MarchRepayments ,
            SUM(CASE WHEN MonthName LIKE 'Mar%' THEN AmountTotal ELSE 0 END)::INT as MarchTotal,

            SUM(CASE WHEN MonthName LIKE 'Apr%' THEN NumberOfRepayments ELSE 0 END)::INT as AprilRepayments ,
            SUM(CASE WHEN MonthName LIKE 'Apr%' THEN AmountTotal ELSE 0 END)::INT as AprilTotal,

            SUM(CASE WHEN MonthName LIKE 'May%' THEN NumberOfRepayments ELSE 0 END)::INT as MayRepayments ,
            SUM(CASE WHEN MonthName LIKE 'May%' THEN AmountTotal ELSE 0 END)::INT as MayTotal,

            SUM(CASE WHEN MonthName LIKE 'Jun%' THEN NumberOfRepayments ELSE 0 END)::INT as JuneRepayments ,
            SUM(CASE WHEN MonthName LIKE 'Jun%' THEN AmountTotal ELSE 0 END)::INT as JuneTotal,

            SUM(CASE WHEN MonthName LIKE 'Jul%' THEN 1 ELSE 0 END)::INT as JulyRepayments ,
            SUM(CASE WHEN MonthName LIKE 'Jul%' THEN AmountTotal ELSE 0 END)::INT as JulyTotal,

            SUM(CASE WHEN MonthName LIKE 'Aug%' THEN NumberOfRepayments ELSE 0 END)::INT as AugustRepayments ,
            SUM(CASE WHEN MonthName LIKE 'Aug%' THEN AmountTotal ELSE 0 END)::INT as AugustTotal,

            SUM(CASE WHEN MonthName LIKE 'Sep%' THEN NumberOfRepayments ELSE 0 END)::INT as SeptemberRepayments ,
            SUM(CASE WHEN MonthName LIKE 'Sep%' THEN AmountTotal ELSE 0 END)::INT as SeptemberTotal,

            SUM(CASE WHEN MonthName LIKE 'Oct%' THEN NumberOfRepayments ELSE 0 END)::INT as OctoberRepayments ,
            SUM(CASE WHEN MonthName LIKE 'Oct%' THEN AmountTotal ELSE 0 END)::INT as OctoberTotal,

            SUM(CASE WHEN MonthName LIKE 'Nov%' THEN NumberOfRepayments ELSE 0 END)::INT as NovemberRepayments ,
            SUM(CASE WHEN MonthName LIKE 'Nov%' THEN AmountTotal ELSE 0 END)::INT as NovemberTotal,

            SUM(CASE WHEN MonthName LIKE 'Dec%' THEN NumberOfRepayments ELSE 0 END)::INT as DecemberRepayments ,
            SUM(CASE WHEN MonthName LIKE 'Dec%' THEN AmountTotal ELSE 0 END)::INT as DecemberTotal
        
        FROM timeline  
        GROUP BY CustomerID;
    """

    return qry


# QUESTION 6 and 7 are linked, Do not be concerned with timezones or repayment times for these question.


def question_6():
    """
    The `customers` table was created by merging two separate tables: one containing data for male customers and the other for female customers.
    Due to an error, the data in the age columns were misaligned in both original tables, resulting in a shift of two places upwards in
    relation to the corresponding CustomerID.

    Create a table called `corrected_customers` with columns: `CustomerID`, `Age`, `CorrectedAge`, `Gender`
    Utilize a window function to correct this mistake in the new `CorrectedAge` column.
    Null values can be input manually - i.e. values that overflow should loop to the top of each gender.

    Also return a result set for this table (ie SELECT * FROM corrected_customers)
    """

    # Create the customers table, and then manually update each of the first two records to make sure they are looped around correctly
    qry = """
            -- Crate the table using a select statement
            CREATE TABLE corrected_customers AS
            
            SELECT 
                CustomerID, 
                Age, 
                LAG(Age, 2) OVER (ORDER BY CustomerID) AS CorrectedAge,
                Gender
            FROM customers;

            -- Update the two first columns after performing the shifting
            UPDATE corrected_customers
            SET CorrectedAge = (SELECT Age FROM customers WHERE CustomerID = (SELECT MAX(CustomerID) - 1 FROM customers))
            WHERE CustomerID = 1;
            
            UPDATE corrected_customers
            SET CorrectedAge = (SELECT Age FROM customers WHERE CustomerID = (SELECT MAX(CustomerID) FROM customers))
            WHERE CustomerID = 2;

            SELECT * FROM corrected_customers;
    """

    return qry


def question_7():
    """
    Create a column in corrected_customers called 'AgeCategory' that categorizes customers by age.
    Age categories should be as follows:
        - `Teen`: CorrectedAge < 20
        - `Young Adult`: 20 <= CorrectedAge < 30
        - `Adult`: 30 <= CorrectedAge < 60
        - `Pensioner`: CorrectedAge >= 60

    Make use of a windows function to assign a rank to each customer based on the total number of repayments per age group. Add this into a "Rank" column.
    The ranking should not skip numbers in the sequence, even when there are ties, i.e. 1,2,2,2,3,4 not 1,2,2,2,5,6
    Customers with no repayments should be included as 0 in the result.

    Return columns: `CustomerID`, `Age`, `CorrectedAge`, `Gender`, `AgeCategory`, `Rank`
    """
    # The question is ambiguious? Should the customers get rank 0 if they have no repayments? 
    # Is the ranking within age group or across the age groups? 

    qry = """
            -- Create the column
            ALTER TABLE corrected_customers
            ADD COLUMN AgeCategory TEXT;

            -- Update the column so that the Age category gets set correctly
            UPDATE corrected_customers
            SET AgeCategory = 
                CASE WHEN CorrectedAge < 20 THEN 'Teen'
                     WHEN CorrectedAge >= 20 AND CorrectedAge < 30 THEN 'Young Adult'
                     WHEN CorrectedAge >= 30 AND CorrectedAge < 60 THEN 'Adult'
                     WHEN CorrectedAge >= 60 THEN 'Pensioner'
                     ELSE 'Status Unknown'
                END;

            -- Run the ranking query
            -- Basically Count the number of repayments per customer
            WITH TotalRepayments AS
            (
            SELECT CustomerID, COUNT(*) AS TotalPayments
            FROM loans
            GROUP BY CustomerID)

            --Dense rank makes sure that ties arent skipped
            -- The order by totalpayments within the partition means the ordering is done per age category
            SELECT 
                cc.CustomerID, 
                cc.Age, 
                cc.CorrectedAge, 
                cc.Gender, 
                cc.AgeCategory,
                DENSE_RANK() OVER (PARTITION BY cc.AgeCategory ORDER BY tr.TotalPayments) AS Rank
            FROM corrected_customers cc
            INNER JOIN TotalRepayments tr
                ON cc.CustomerID = tr.CustomerID;
    """

    return qry
