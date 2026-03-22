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
Each question in this section is isolated, for example, you do not need to consider how Q5 may affect Q4.
Remember to clean your data. 

"""


def question_1():
    """
    Find the name, surname and customer ids for all the duplicated customer ids in the customers dataset.
    Return the `Name`, `Surname` and `CustomerID`
    """

    # Extract the name, surname, customerid
    # It shows all duplicate rows.
    # Assumes that the customerID is meant to be the primary key, IE unique rows, and duplicate IDs are full duplicate rows.
    qry = """SELECT DISTINCT Name, Surname, CustomerID, COUNT(*) OVER (PARTITION BY CustomerID) as DuplicateID_Count
                    FROM customers
                    WHERE CustomerID IN 
                    (SELECT CustomerID 
                     FROM customers
                     GROUP BY CustomerID
                     HAVING COUNT(*) > 1)
                     ORDER BY CustomerID;
                    """
    
    # qry = """SELECT Name, Surname, CustomerID, COUNT(*)
    #          FROM customers
    #          GROUP BY CustomerID
    #          HAVING COUNT(*) > 1;
    # """

    return qry


def question_2():
    """
    Return the `Name`, `Surname` and `Income` of all female customers in the dataset in descending order of income
    """
    # Select required columns and filter by gender, order by income using desc
    qry = """
            SELECT Name, Surname, Income
            FROM customers
            WHERE Gender = 'Female'
            ORDER BY Income DESC;
    """

    return qry


def question_3():
    """
    Calculate the percentage of approved loans by LoanTerm, with the result displayed as a percentage out of 100.
    ie 50 not 0.5
    There is only 1 loan per customer ID.
    """

    # Putting filters and conditions directly in the aggregates prevents the loss of record information that gets collapsed when using GROUP BY
    qry = """
        SELECT LoanTerm, 
            COUNT(*) FILTER(WHERE ApprovalStatus = 'Approved') AS ApprovalCount,
            COUNT(*) AS TotalApplications,
            ApprovalCount * 100.0/TotalApplications AS PercentageApprovals
        FROM loans
        GROUP BY LoanTerm;
    """

    return qry


def question_4():
    """
    Return a breakdown of the number of customers per CustomerClass in the credit data
    Return columns `CustomerClass` and `Count`
    """
    # Group by customer class, and use the aggregate count function to find the number of customers per customer class
    qry = """ 
            SELECT CustomerClass, COUNT(*) AS Count
            FROM credit
            GROUP BY CustomerClass;
    """

    return qry


def question_5():
    """
    Make use of the UPDATE function to amend/fix the following: Customers with a CreditScore between and including 600 to 650 must be classified as CustomerClass C.
    """

    # Update based on the credit score. Could have uses a between statement instead
    qry = """
        UPDATE credit
        SET CustomerClass = 'C'
        WHERE CreditScore >= 600 AND CreditScore <= 650;
    """

    # Just a query to check if the update actually occurred, used before and after to view pre and post updates.
    # qry = """
    #     SELECT *
    #     FROM credit
    #     WHERE CreditScore BETWEEN 600 AND 650;
    # """


    return qry
