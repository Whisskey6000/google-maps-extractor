import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

def export_to_excel(data: list, filepath: str):
    """Exports a list of dictionaries to a styled Excel file"""
    if not data:
        return False
        
    df = pd.DataFrame(data)
    
    # Create workbook and setup sheet
    wb = Workbook()
    ws = wb.active
    ws.title = "Leads"
    
    # Write English headers for professional portfolio representation
    headers = [
        "Company Name", "Phone", "Website", "Email", 
        "Address", "Rating", "Reviews", "Google Maps URL"
    ]
    ws.append(headers)
    
    # Populate data rows
    for row in data:
        ws.append([
            row.get("name", ""),
            row.get("phone", ""),
            row.get("website", ""),
            row.get("email", ""),
            row.get("address", ""),
            row.get("rating", ""),
            row.get("reviews", ""),
            row.get("maps_url", "")
        ])
        
    # Apply custom styling
    header_fill = PatternFill(start_color="1F497D", end_color="1F497D", fill_type="solid") # Navy Blue
    header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    data_font = Font(name="Calibri", size=11)
    
    thin_border = Border(
        left=Side(style='thin', color='D9D9D9'),
        right=Side(style='thin', color='D9D9D9'),
        top=Side(style='thin', color='D9D9D9'),
        bottom=Side(style='thin', color='D9D9D9')
    )
    
    # Style header row
    for col_num in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=col_num)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = thin_border
    
    # Style data rows and setup alignment
    for row in range(2, ws.max_row + 1):
        for col in range(1, ws.max_column + 1):
            cell = ws.cell(row=row, column=col)
            cell.font = data_font
            cell.border = thin_border
            # Numeric alignment for Rating and Reviews
            if col in [6, 7]:
                cell.alignment = Alignment(horizontal="right")
            else:
                cell.alignment = Alignment(horizontal="left")
                
    # Auto-adjust column widths
    for col in ws.columns:
        max_len = 0
        col_letter = get_column_letter(col[0].column)
        for cell in col:
            val_to_check = str(cell.value or '')
            if cell.row == 1:
                max_len = max(max_len, len(val_to_check) + 5)
            else:
                max_len = max(max_len, len(val_to_check))
        ws.column_dimensions[col_letter].width = min(max(max_len + 3, 10), 50)
        
    # Freeze header row
    ws.freeze_panes = "A2"
    
    # Set header row height
    ws.row_dimensions[1].height = 28
    
    wb.save(filepath)
    return True
