# report_utils.py
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import PatternFill
from openpyxl.utils.dataframe import dataframe_to_rows

def generate_excel_report(data, checklist, output_path):
    # Prepare DataFrame
    df = pd.DataFrame.from_dict(data, orient='index')
    df.index.name = 'filename'
    df.reset_index(inplace=True)

    # Create workbook
    wb = Workbook()
    ws = wb.active

    # Write headers
    headers = ['filename'] + list(checklist.keys())
    ws.append(headers)

    # Write data and apply conditional formatting
    # Start writing data from the second row (index 1 in 0-based)
    for r_idx, row_data in enumerate(dataframe_to_rows(df, index=False, header=False), 2):
        ws.append(row_data)

        # Apply conditional formatting for checklist items
        # Loop through checklist items starting from the first one
        for c_idx, doc in enumerate(checklist.keys()):
            # The columns for checklist items start from the second column in the sheet (index 1 in 0-based)
            # c_idx is 0-based for checklist items, so the column index in the sheet is c_idx + 2
            cell = ws.cell(row=r_idx, column=c_idx + 2)
            expected = checklist[doc]
            # The corresponding value in the row_data is at index c_idx + 1 (after filename column)
            actual = row_data[c_idx + 1]

            if actual < expected:
                cell.fill = PatternFill(start_color='FFC7CE', end_color='FFC7CE', fill_type='solid')
            else:
                cell.fill = PatternFill(start_color='C6EFCE', end_color='C6EFCE', fill_type='solid')

    # Save workbook
    wb.save(output_path)