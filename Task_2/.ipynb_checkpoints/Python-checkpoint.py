import os

import numpy as np
import pandas as pd

"""
To answer the following questions, make use of datasets: 
    'scheduled_loan_repayments.csv'
    'actual_loan_repayments.csv'
These files are located in the 'data' folder. 

'scheduled_loan_repayments.csv' contains the expected monthly payments for each loan. These values are constant regardless of what is actually paid.
'actual_loan_repayments.csv' contains the actual amount paid to each loan for each month.

All loans have a loan term of 2 years with an annual interest rate of 10%. Repayments are scheduled monthly.
A type 1 default occurs on a loan when any scheduled monthly repayment is not met in full.
A type 2 default occurs on a loan when more than 15% of the expected total payments are unpaid for the year.

Note: Do not round any final answers.

"""


def calculate_df_balances(df_scheduled, df_actual):
    """
    This is a utility function that creates a merged dataframe that will be used in the following questions.
    This function will not be graded, do not make changes to it.

    Args:
        df_scheduled (DataFrame): Dataframe created from the 'scheduled_loan_repayments.csv' dataset
        df_actual (DataFrame): Dataframe created from the 'actual_loan_repayments.csv' dataset

    Returns:
        DataFrame: A merged Dataframe with additional calculated columns to help with the following questions.

    """

    df_merged = pd.merge(df_actual, df_scheduled)

    def calculate_balance(group):
        r_monthly = 0.1 / 12
        group = group.sort_values("Month")
        balances = []
        interest_payments = []
        loan_start_balances = []
        for index, row in group.iterrows():
            if balances:
                interest_payment = balances[-1] * r_monthly
                balance_with_interest = balances[-1] + interest_payment
            else:
                interest_payment = row["LoanAmount"] * r_monthly
                balance_with_interest = row["LoanAmount"] + interest_payment
                loan_start_balances.append(row["LoanAmount"])

            new_balance = balance_with_interest - row["ActualRepayment"]
            interest_payments.append(interest_payment)

            new_balance = max(0, new_balance)
            balances.append(new_balance)

        loan_start_balances.extend(balances)
        loan_start_balances.pop()
        group["LoanBalanceStart"] = loan_start_balances
        group["LoanBalanceEnd"] = balances
        group["InterestPayment"] = interest_payments
        return group

    df_balances = (
        df_merged.groupby("LoanID", as_index=False)
        .apply(calculate_balance)
        .reset_index(drop=True)
    )

    df_balances["LoanBalanceEnd"] = df_balances["LoanBalanceEnd"].round(2)
    df_balances["InterestPayment"] = df_balances["InterestPayment"].round(2)
    df_balances["LoanBalanceStart"] = df_balances["LoanBalanceStart"].round(2)

    return df_balances


# Do not edit these directories
root = os.getcwd()

if "Task_2" in root:
    df_scheduled = pd.read_csv("data/scheduled_loan_repayments.csv")
    df_actual = pd.read_csv("data/actual_loan_repayments.csv")
else:
    df_scheduled = pd.read_csv("Task_2/data/scheduled_loan_repayments.csv")
    df_actual = pd.read_csv("Task_2/data/actual_loan_repayments.csv")

df_balances = calculate_df_balances(df_scheduled, df_actual)


def question_1(df_balances):
    """
    Calculate the percent of loans that defaulted as per the type 1 default definition.

    Args:
        df_balances (DataFrame): Dataframe created from the 'calculate_df_balances()' function

    Returns:
        float: The percentage of type 1 defaulted loans (ie 50.0 not 0.5)

    """
    # Need to calculate default rate percentage
    # IE Check whether each of the loans had a payment where the actual payment was less than the scheduled payment
    # Get all records where scheduled repayment is larger than the actual repayment
    filteredRecords = df_balances[ df_balances['ScheduledRepayment'] > df_balances['ActualRepayment']]

    # Get the number of unique loanIDs where the type 1 default condition was met
    totalType1 = filteredRecords['LoanID'].nunique()
    # Get the total no of loans
    totalLoans = df_balances['LoanID'].nunique()

    # Calculate the percentage
    default_rate_percent = ((totalType1)/(totalLoans)) * 100
    return default_rate_percent


def question_2(df_scheduled, df_balances):
    """
    Calculate the percent of loans that defaulted as per the type 2 default definition

    Args:
        df_balances (DataFrame): Dataframe created from the 'calculate_df_balances()' function
        df_scheduled (DataFrame): Dataframe created from the 'scheduled_loan_repayments.csv' dataset

    Returns:
        float: The percentage of type 2 defaulted loans (ie 50.0 not 0.5)

    """
    # A type 2 definition for a loan is where more than 15% of the total payments are unpaid
    # Does this also mean that if something is partially paid, it counts as being unpaid? 

    # Unpaid amount/ total scheduled payments

    # Calculate the unpaid amound
    # Unpaid = Scheduled payments - Actual payments
    scheduledPayments = df_scheduled[['LoanID','ScheduledRepayment']].sort_values(by = 'LoanID')
    actual = df_balances[['LoanID', 'ActualRepayment']].sort_values(by = 'LoanID')

    # Calculate the yearly expected 
    scheduledPayments['ScheduledRepayment'] = scheduledPayments['ScheduledRepayment'] * 12
    
    # print("======================================================")
    # print(scheduledPayments['ScheduledRepayment'])
    # print("======================================================")

    # Calculate the actual payments made over the yearS
    summedPayments = actual.groupby(['LoanID']).sum().reset_index()

    # print("======================================================")
    # print(summedPayments['ActualRepayment'])
    # print("======================================================")
    
    # Calculate the unpaid amounts 
    unpaidAmount = scheduledPayments['ScheduledRepayment']  - summedPayments['ActualRepayment']
    totalScheduled = scheduledPayments['ScheduledRepayment']

    defaults = unpaidAmount * 100 / totalScheduled 
    numDefaults = len(defaults[defaults > 15])
    totalLoans = len(totalScheduled)
    
    # print("Defaults")
    # print(defaults[defaults > 15])
    
    default_rate_percent = numDefaults * 100/totalLoans

    return default_rate_percent


def question_3(df_balances):
    """
    Calculate the anualized portfolio CPR (As a %) from the geometric mean SMM.
    SMM is calculated as: (Unscheduled Principal)/(Start of Month Loan Balance)
    SMM_mean is calculated as (∏(1+SMM))^(1/12) - 1
    CPR is calcualted as: 1 - (1- SMM_mean)^12

    Args:
        df_balances (DataFrame): Dataframe created from the 'calculate_df_balances()' function

    Returns:
        float: The anualized CPR of the loan portfolio as a percent.

    """
    # Calculate the unscheduled principle, IE how much of payment was extra beyond expected principal and interest
    # Assuming the scheduled repayments include the interest

    # The formula is done on a portfolio wide monthly basis, therefore aggregate the data into months
    monthly = df_balances.groupby('Month').agg({
    'LoanBalanceStart': 'sum',
    'LoanBalanceEnd': 'sum',
    'ScheduledRepayment': 'sum',
    'InterestPayment': 'sum'
    }).reset_index()
    
    principlePaid = monthly['LoanBalanceStart'] - monthly['LoanBalanceEnd']
    expectedPrinciplePaid = monthly['ScheduledRepayment'] - monthly['InterestPayment']
    unscheduledPrinciple = (principlePaid - expectedPrinciplePaid).clip(lower = 0)
    
    # print(principlePaid)
    # print("========")
    # print(expectedPrinciplePaid)
    # print("========")
    # print(unscheduledPrinciple)
    # print("========")

    # Calculate the SMM using unscheduled calculation
    SMM = unscheduledPrinciple/monthly['LoanBalanceStart']
    # print(SMM)
    inter = 1 + SMM 
    # print(inter)
    SMM_mean = np.power(inter.product(), 1/12) - 1
    # print(SMM_mean)
    CPR = (1 -np.power((1- SMM_mean), 12))
    #print(CPR)
    cpr_percent = CPR * 100
    return cpr_percent


def question_4(df_balances):
    """
    Calculate the predicted total loss for the second year in the loan term.
    Use the equation: probability_of_default * total_loan_balance * (1 - recovery_rate).
    The probability_of_default value must be taken from either your question_1 or question_2 answer.
    Decide between the two answers based on which default definition you believe to be the more useful metric.
    Assume a recovery rate of 80%

    Args:
        df_balances (DataFrame): Dataframe created from the 'calculate_df_balances()' function

    Returns:
        float: The predicted total loss for the second year in the loan term.

    """
    # Choose type 2 because it is more representative of yearly, and smaller missed payments, even by a few currency points can skew
    probDefault = question_2(df_scheduled, df_balances)/100
    # Get the end of the year balances by extracting the loan balance ends at the 12th month
    totalLoanBalance = df_balances[df_balances['Month'] == 12]['LoanBalanceEnd'].sum()
    # Calculate the predicted total loss using given formula
    total_loss = probDefault * totalLoanBalance * (1 - 0.8)

    return total_loss
